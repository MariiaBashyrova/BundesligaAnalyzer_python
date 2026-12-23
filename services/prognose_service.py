from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from models.tabelle import Tabelle
from models.prognoseeintrag import Prognoseeintrag
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellen_service import TabellenService
from itertools import product
from dataclasses import replace
from models.tabelleneintrag import Tabelleneintrag

class PrognoseService:

    MAX_SIMULATIONSSPIELE = 9

    def __init__(self, wahrscheinlichkeit_service=None):
        self.tabellen_service = TabellenService()
        self.wahrscheinlichkeit_service = (
            wahrscheinlichkeit_service
            if wahrscheinlichkeit_service is not None
            else SpielwahrscheinlichkeitService()
        )

    def berechnen(self, wettbewerb: Wettbewerb, spieltag: int,
                  mannschaften: list[Mannschaft], spiele: list[Spiel]) -> Tabelle:

        tabelle = self.tabellen_service.berechnen(wettbewerb, spieltag, mannschaften, spiele)
        offene_spiele = [s for s in spiele if s.spieltag <= spieltag and not s.abgeschlossen]

        eintraege = self._eintraege_erstellen(tabelle, offene_spiele)

        if not offene_spiele:
            for e in eintraege:
                    e.bester_platz = e.schlechtester_platz = e.platz
        elif len(offene_spiele) <= self.MAX_SIMULATIONSSPIELE:
                self._simulationsprognose(eintraege, offene_spiele, spiele)
        else:
                self._bereichsprognose(eintraege)

        return Tabelle(wettbewerb, spieltag, eintraege)

    def _eintraege_erstellen(self, tabelle: Tabelle,
                            offene_spiele: list[Spiel]) -> list[Prognoseeintrag]:

        anzahl = {e.mannschaft.id: 0 for e in tabelle.eintraege}

        for spiel in offene_spiele:
            anzahl[spiel.heimmannschaft.id] += 1
            anzahl[spiel.gastmannschaft.id] += 1

        return [
            Prognoseeintrag(
                mannschaft=e.mannschaft,
                platz=e.platz,
                siege=e.siege,
                unentschieden=e.unentschieden,
                niederlagen=e.niederlagen,
                tore=e.tore,
                gegentore=e.gegentore,
                offene_spiele=anzahl[e.mannschaft.id]
            )
            for e in tabelle.eintraege
        ]

    def _bereichsprognose(self, eintraege: list[Prognoseeintrag]):

        for e in eintraege:
            andere = [a for a in eintraege if a.mannschaft.id != e.mannschaft.id]

            e.bester_platz = 1 + sum(
                a.min_punkte > e.max_punkte for a in andere
            )

            e.schlechtester_platz = 1 + sum(
                a.max_punkte >= e.min_punkte for a in andere
            )
            
    def _simulationsprognose(self, eintraege: list[Prognoseeintrag],
                        offene_spiele: list[Spiel], spiele: list[Spiel]):

        ergebnisse = ((3, 0), (1, 1), (0, 3))
        basis_punkte = {e.mannschaft.id: e.punkte for e in eintraege}

        # Wahrscheinlichkeiten der einzelnen Spiele
        spielwahrscheinlichkeiten = [
            self.wahrscheinlichkeit_service.berechnen(spiel, spiele)
            for spiel in offene_spiele
        ]

        statistik_verfuegbar = all(p is not None for p in spielwahrscheinlichkeiten)

        for e in eintraege:
            e.bester_platz = len(eintraege)
            e.schlechtester_platz = 1
            e.platzwahrscheinlichkeiten.clear()

        # Alle möglichen Ergebniskombinationen
        for kombination in product(range(3), repeat=len(offene_spiele)):

            punkte = basis_punkte.copy()
            gewicht = 1.0

            for i, ergebnis_index in enumerate(kombination):
                spiel = offene_spiele[i]
                heim, gast = ergebnisse[ergebnis_index]

                punkte[spiel.heimmannschaft.id] += heim
                punkte[spiel.gastmannschaft.id] += gast

                if statistik_verfuegbar:
                    gewicht *= spielwahrscheinlichkeiten[i][ergebnis_index]

            for e in eintraege:
                eigene_punkte = punkte[e.mannschaft.id]

                bester_platz = 1 + sum(p > eigene_punkte for p in punkte.values())
                schlechtester_platz = sum(p >= eigene_punkte for p in punkte.values())

                e.bester_platz = min(e.bester_platz, bester_platz)
                e.schlechtester_platz = max(e.schlechtester_platz, schlechtester_platz)

                if statistik_verfuegbar:
                    anzahl_plaetze = schlechtester_platz - bester_platz + 1
                    anteil = gewicht / anzahl_plaetze

                    for platz in range(bester_platz, schlechtester_platz + 1):
                        e.platzwahrscheinlichkeiten[platz] = (
                            e.platzwahrscheinlichkeiten.get(platz, 0.0) + anteil
                        )    
        if statistik_verfuegbar:self._prognosetabelle_berechnen(eintraege, offene_spiele, spiele)

    def rueckblick_berechnen(self, wettbewerb: Wettbewerb, spieltag: int,
                        mannschaften: list[Mannschaft], spiele: list[Spiel]) -> Tabelle:

        zielspiele = [s for s in spiele if s.spieltag == spieltag]

        if not zielspiele:
            return self.tabellen_service.berechnen(wettbewerb, spieltag, mannschaften, spiele)

        stichtag = min(s.spielbeginn for s in zielspiele)

        vergangene_spiele = [
            s for s in spiele
            if s.abgeschlossen and s.spielbeginn < stichtag
        ]

        basis = self.tabellen_service.berechnen(
            wettbewerb, spieltag - 1, mannschaften, vergangene_spiele
        )

        eintraege = self._eintraege_erstellen(basis, zielspiele)

        if len(zielspiele) <= self.MAX_SIMULATIONSSPIELE:
            self._simulationsprognose(eintraege, zielspiele, vergangene_spiele)

        aktuelle_tabelle = self.tabellen_service.berechnen(
            wettbewerb, spieltag, mannschaften, spiele
        )

        aktuelle_eintraege = self._eintraege_erstellen(aktuelle_tabelle, [])

        prognosen = {e.mannschaft.id: e for e in eintraege}

        for e in aktuelle_eintraege:
            prognose = prognosen[e.mannschaft.id]
            e.platzwahrscheinlichkeiten = prognose.platzwahrscheinlichkeiten
            e.prognostizierter_platz = prognose.prognostizierter_platz
        return Tabelle(wettbewerb, spieltag, aktuelle_eintraege)  
    
    def _prognosetabelle_berechnen(self, eintraege: list[Prognoseeintrag],
                              offene_spiele: list[Spiel], spiele: list[Spiel]):

        prognose = {
            e.mannschaft.id: Tabelleneintrag(
                mannschaft=e.mannschaft,
                siege=e.siege,
                unentschieden=e.unentschieden,
                niederlagen=e.niederlagen,
                tore=e.tore,
                gegentore=e.gegentore
            )
            for e in eintraege
        }

        ergebnisse = ((1, 0), (0, 0), (0, 1))

        for spiel in offene_spiele:
            wahrscheinlichkeiten = self.wahrscheinlichkeit_service.berechnen(spiel, spiele)

            if wahrscheinlichkeiten is None:
                return

            index = max(range(3), key=lambda i: wahrscheinlichkeiten[i])
            heimtore, gasttore = ergebnisse[index]

            prognosespiel = replace(spiel, heimtore=heimtore,
                                    gasttore=gasttore, abgeschlossen=True)

            prognose[spiel.heimmannschaft.id].spiel_beruecksichtigen(prognosespiel)
            prognose[spiel.gastmannschaft.id].spiel_beruecksichtigen(prognosespiel)

        wettbewerb = offene_spiele[0].wettbewerb
        spieltag = max(s.spieltag for s in offene_spiele)

        tabelle = Tabelle(wettbewerb, spieltag, list(prognose.values()))
        tabelle.sortieren()

        for e in tabelle.eintraege:
            prognose[e.mannschaft.id] = e

        for e in eintraege:
            e.prognostizierter_platz = prognose[e.mannschaft.id].platz                  
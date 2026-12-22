from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from models.tabelle import Tabelle
from models.prognoseeintrag import Prognoseeintrag
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellen_service import TabellenService
from itertools import product

class PrognoseService:

    MAX_SIMULATIONSSPIELE = 9

    def __init__(self):
        self.tabellen_service = TabellenService()
        self.wahrscheinlichkeit_service = SpielwahrscheinlichkeitService()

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
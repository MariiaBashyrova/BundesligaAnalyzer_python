from models.spiel import Spiel
from models.liga import Liga
from services.datenbank_service import DatenbankService
from services.tabellen_service import TabellenService


class TabellenplatzwahrscheinlichkeitService:

    BEREICHE = [
        (-17, -12),
        (-11, -8),
        (-7, -4),
        (-3, 3),
        (4, 7),
        (8, 11),
        (12, 17)
    ]

    MIN_SPIELTAG = 11

    def __init__(self):
        self.db = DatenbankService()
        self.tabellen_service = TabellenService()
        self.statistik = {}

    def _bereich_ermitteln(self, differenz: int) -> tuple[int, int]:
        return next(b for b in self.BEREICHE if b[0] <= differenz <= b[1])

    def trainieren(self, liga: Liga, startjahr: int, endjahr: int):

        statistik = {b: [0, 0, 0] for b in self.BEREICHE}

        for wettbewerb in self.db.wettbewerbe_laden(liga.id):

            if not startjahr <= wettbewerb.saison.jahr <= endjahr:
                continue

            mannschaften = self.db.mannschaften_laden(wettbewerb)
            spiele = self.db.spiele_laden(wettbewerb)

            spieltage = sorted({
                s.spieltag for s in spiele
                if s.spieltag >= self.MIN_SPIELTAG
            })

            for spieltag in spieltage:

                zielspiele = [s for s in spiele if s.spieltag == spieltag]
                stichtag = min(s.spielbeginn for s in zielspiele)

                vergangene_spiele = [
                    s for s in spiele
                    if s.abgeschlossen and s.spielbeginn < stichtag
                ]

                tabelle = self.tabellen_service.berechnen(
                    wettbewerb, spieltag - 1, mannschaften, vergangene_spiele
                )

                plaetze = {e.mannschaft.id: e.platz for e in tabelle.eintraege}

                for spiel in zielspiele:

                    if not spiel.abgeschlossen:
                        continue

                    differenz = (plaetze[spiel.gastmannschaft.id]
                                 - plaetze[spiel.heimmannschaft.id])

                    bereich = self._bereich_ermitteln(differenz)

                    if spiel.heimtore > spiel.gasttore:
                        index = 0
                    elif spiel.heimtore == spiel.gasttore:
                        index = 1
                    else:
                        index = 2

                    statistik[bereich][index] += 1

        self.statistik[liga.id] = {
            bereich: tuple(e / sum(ergebnisse) for e in ergebnisse)
            for bereich, ergebnisse in statistik.items()
            if sum(ergebnisse) > 0
        }

    def berechnen(self, spiel: Spiel, spiele: list[Spiel]) -> tuple[float, float, float] | None:

        if spiel.spieltag < self.MIN_SPIELTAG:
            return None

        wettbewerb = spiel.wettbewerb
        liga_statistik = self.statistik.get(wettbewerb.liga.id)

        if not liga_statistik:
            return None

        zielspiele = [
            s for s in spiele
            if s.wettbewerb.id == wettbewerb.id
            and s.spieltag == spiel.spieltag
        ]

        if not zielspiele:
            return None

        stichtag = min(s.spielbeginn for s in zielspiele)

        vergangene_spiele = [
            s for s in spiele
            if s.wettbewerb.id == wettbewerb.id
            and s.abgeschlossen
            and s.spielbeginn < stichtag
        ]

        mannschaften = self.db.mannschaften_laden(wettbewerb)

        tabelle = self.tabellen_service.berechnen(
            wettbewerb, spiel.spieltag - 1, mannschaften, vergangene_spiele
        )

        plaetze = {e.mannschaft.id: e.platz for e in tabelle.eintraege}

        differenz = (plaetze[spiel.gastmannschaft.id]
                     - plaetze[spiel.heimmannschaft.id])

        bereich = self._bereich_ermitteln(differenz)

        return liga_statistik.get(bereich)
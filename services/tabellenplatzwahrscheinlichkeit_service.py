from datetime import datetime
from models.liga import Liga
from models.saison import Saison
from models.spiel import Spiel
from services.datenbank_service import DatenbankService
from services.tabellen_service import TabellenService


class TabellenplatzwahrscheinlichkeitService:

    MIN_SPIELTAG = 11

    BEREICHE = [
        (-19, -12),
        (-11, -8),
        (-7, -4),
        (-3, 3),
        (4, 7),
        (8, 11),
        (12, 19)
    ]

    def __init__(self):
        self.db = DatenbankService()
        self.tabellen_service = TabellenService()
        self.statistik = {}

    def _bereich_ermitteln(self, differenz: int):
        return next(
            (bereich for bereich in self.BEREICHE
             if bereich[0] <= differenz <= bereich[1]),
            None
        )

    def trainieren(self, liga: Liga, startjahr: int, endjahr: int):

        statistik = {
            bereich: [0, 0, 0]
            for bereich in self.BEREICHE
        }

        for jahr in range(startjahr, endjahr + 1):

            wettbewerb = self.db.wettbewerb_laden(liga, Saison(jahr))

            if wettbewerb is None:
                continue

            mannschaften = self.db.mannschaften_laden(wettbewerb)
            spiele = self.db.spiele_laden(wettbewerb)

            spieltage = sorted({
                s.spieltag for s in spiele
                if s.spieltag >= self.MIN_SPIELTAG
            })

            for spieltag in spieltage:

                zielspiele = [
                    s for s in spiele
                    if s.spieltag == spieltag
                ]

                stichtag = min(s.spielbeginn for s in zielspiele)

                vergangene_spiele = [
                    s for s in spiele
                    if s.abgeschlossen and s.spielbeginn < stichtag
                ]

                tabelle = self.tabellen_service.berechnen(
                    wettbewerb, spieltag - 1,
                    mannschaften, vergangene_spiele
                )

                plaetze = {
                    e.mannschaft.id: e.platz
                    for e in tabelle.eintraege
                }

                for spiel in zielspiele:

                    if not spiel.abgeschlossen:
                        continue

                    differenz = (
                        plaetze[spiel.gastmannschaft.id]
                        - plaetze[spiel.heimmannschaft.id]
                    )

                    bereich = self._bereich_ermitteln(differenz)

                    if bereich is None:
                        continue

                    if spiel.heimtore > spiel.gasttore:
                        statistik[bereich][0] += 1
                    elif spiel.heimtore == spiel.gasttore:
                        statistik[bereich][1] += 1
                    else:
                        statistik[bereich][2] += 1

        self.statistik[liga.id] = {
            bereich: tuple(e / sum(ergebnisse) for e in ergebnisse)
            for bereich, ergebnisse in statistik.items()
            if sum(ergebnisse) > 0
        }

    def berechnen(
        self, spiel: Spiel, spiele: list[Spiel],
        stichtag: datetime | None = None
    ) -> tuple[float, float, float] | None:

        liga_id = spiel.wettbewerb.liga.id

        if liga_id not in self.statistik:
            return None

        if stichtag is None:

            zielspiele = [
                s for s in spiele
                if s.wettbewerb.id == spiel.wettbewerb.id
                and s.spieltag == spiel.spieltag
            ]

            stichtag = min(
                (s.spielbeginn for s in zielspiele),
                default=spiel.spielbeginn
            )

        vergangene_spiele = [
            s for s in spiele
            if s.abgeschlossen
            and s.wettbewerb.id == spiel.wettbewerb.id
            and s.spielbeginn < stichtag
            and s.id != spiel.id
        ]

        if not vergangene_spiele:
            return None

        letzter_spieltag = max(
            s.spieltag for s in vergangene_spiele
        )

        if letzter_spieltag < self.MIN_SPIELTAG - 1:
            return None

        mannschaften = self.db.mannschaften_laden(spiel.wettbewerb)

        tabelle = self.tabellen_service.berechnen(
            spiel.wettbewerb, letzter_spieltag,
            mannschaften, vergangene_spiele
        )

        plaetze = {
            e.mannschaft.id: e.platz
            for e in tabelle.eintraege
        }

        differenz = (
            plaetze[spiel.gastmannschaft.id]
            - plaetze[spiel.heimmannschaft.id]
        )

        bereich = self._bereich_ermitteln(differenz)

        return self.statistik[liga_id].get(bereich)
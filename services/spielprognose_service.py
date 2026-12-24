from datetime import datetime
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellenplatzwahrscheinlichkeit_service import TabellenplatzwahrscheinlichkeitService
from services.direktvergleichwahrscheinlichkeit_service import DirektvergleichwahrscheinlichkeitService
from services.kombiniertewahrscheinlichkeit_service import KombiniertewahrscheinlichkeitService
from models.spiel import Spiel


class SpielprognoseService:

    MIN_SPIELTAG = 11
    STARTJAHR = 2021

    GEWICHTE = {
        "bl1": (1, 0, 0),
        "bl2": (1, 0, 0),
        "bl3": (1, 0, 0)
    }

    def __init__(self):
        self.modell_b = SpielwahrscheinlichkeitService()
        self.modell_f1 = TabellenplatzwahrscheinlichkeitService()
        self.modell_f2 = DirektvergleichwahrscheinlichkeitService()

    def berechnen(self, spieltag: int, spiele: list[Spiel]) -> dict[int, tuple[float, float, float]]:

        if spieltag < self.MIN_SPIELTAG:
            return {}

        zielspiele = [s for s in spiele if s.spieltag == spieltag]

        if not zielspiele:
            return {}

        wettbewerb = zielspiele[0].wettbewerb
        liga = wettbewerb.liga
        jahr = wettbewerb.saison.jahr

        gewichte = self.GEWICHTE.get(liga.kuerzel)

        if gewichte is None:
            return {}

        stichtag = min(datetime.now(), min(s.spielbeginn for s in zielspiele))

        if gewichte[1] > 0:
            self.modell_f1.trainieren(liga, self.STARTJAHR, jahr - 1)

        if gewichte[2] > 0:
            self.modell_f2.historische_daten_laden(self.STARTJAHR, jahr)

        modell = KombiniertewahrscheinlichkeitService(
            self.modell_b,
            self.modell_f1,
            self.modell_f2,
            gewichte
        )

        prognosen = {}

        for spiel in zielspiele:
            wahrscheinlichkeiten = modell.berechnen(spiel, spiele, stichtag)

            if wahrscheinlichkeiten is not None:
                prognosen[spiel.id] = wahrscheinlichkeiten

        return prognosen
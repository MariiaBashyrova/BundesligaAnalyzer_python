from datetime import datetime
from models.spiel import Spiel
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellenplatzwahrscheinlichkeit_service import TabellenplatzwahrscheinlichkeitService
from services.direktvergleichwahrscheinlichkeit_service import DirektvergleichwahrscheinlichkeitService


class KombiniertewahrscheinlichkeitService:

    def __init__(
        self,
        modell_b: SpielwahrscheinlichkeitService,
        modell_f1: TabellenplatzwahrscheinlichkeitService,
        modell_f2a: DirektvergleichwahrscheinlichkeitService,
        gewichte: tuple[float, float, float]
    ):
        self.modelle = (modell_b, modell_f1, modell_f2a)
        self.gewichte = gewichte

    def berechnen(
        self, spiel: Spiel, spiele: list[Spiel],
        stichtag: datetime | None = None
    ) -> tuple[float, float, float] | None:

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

        verfuegbar = []

        for modell, gewicht in zip(self.modelle, self.gewichte):

            if gewicht <= 0:
                continue

            p = modell.berechnen(spiel, spiele, stichtag)

            if p is not None:
                verfuegbar.append((p, gewicht))

        gesamtgewicht = sum(g for p, g in verfuegbar)

        if gesamtgewicht == 0:
            return None

        return tuple(
            sum(p[i] * g for p, g in verfuegbar) / gesamtgewicht
            for i in range(3)
        )
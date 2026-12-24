from datetime import datetime
from math import exp, factorial
from models.spiel import Spiel
from services.datenbank_service import DatenbankService


class DirektvergleichwahrscheinlichkeitService:

    MAX_TORE = 15

    def __init__(self, heim_auswaerts: bool = False):
        self.heim_auswaerts = heim_auswaerts
        self.min_spiele = 3 if heim_auswaerts else 5
        self.historische_spiele: list[Spiel] = []

    def historische_daten_laden(self, startjahr: int, endjahr: int):

        db = DatenbankService()
        self.historische_spiele.clear()

        for wettbewerb in db.wettbewerbe_laden():

            if startjahr <= wettbewerb.saison.jahr <= endjahr:

                spiele = db.spiele_laden(wettbewerb)

                self.historische_spiele.extend(
                    s for s in spiele if s.abgeschlossen
                )

    def _direktvergleich_ermitteln(
        self, spiel: Spiel, spiele: list[Spiel],
        stichtag: datetime | None = None
    ) -> list[tuple[int, int]]:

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

        heim_id = spiel.heimmannschaft.id
        gast_id = spiel.gastmannschaft.id

        ergebnisse = []

        for s in self.historische_spiele:

            if s.spielbeginn >= stichtag or s.id == spiel.id:
                continue

            if (s.heimmannschaft.id == heim_id
                    and s.gastmannschaft.id == gast_id):

                ergebnisse.append((s.heimtore, s.gasttore))

            elif not self.heim_auswaerts:

                if (s.heimmannschaft.id == gast_id
                        and s.gastmannschaft.id == heim_id):

                    ergebnisse.append((s.gasttore, s.heimtore))

        return ergebnisse

    @staticmethod
    def _poisson(k: int, lam: float) -> float:
        return exp(-lam) * lam ** k / factorial(k)

    def berechnen(
        self, spiel: Spiel, spiele: list[Spiel],
        stichtag: datetime | None = None
    ) -> tuple[float, float, float] | None:

        ergebnisse = self._direktvergleich_ermitteln(
            spiel, spiele, stichtag
        )

        if len(ergebnisse) < self.min_spiele:
            return None

        lambda_heim = sum(h for h, g in ergebnisse) / len(ergebnisse)
        lambda_gast = sum(g for h, g in ergebnisse) / len(ergebnisse)

        heim_verteilung = [
            self._poisson(k, lambda_heim)
            for k in range(self.MAX_TORE + 1)
        ]

        gast_verteilung = [
            self._poisson(k, lambda_gast)
            for k in range(self.MAX_TORE + 1)
        ]

        heimsieg = unentschieden = auswaertssieg = 0.0

        for h, p_heim in enumerate(heim_verteilung):
            for g, p_gast in enumerate(gast_verteilung):

                p = p_heim * p_gast

                if h > g:
                    heimsieg += p
                elif h == g:
                    unentschieden += p
                else:
                    auswaertssieg += p

        gesamt = heimsieg + unentschieden + auswaertssieg

        return heimsieg / gesamt, unentschieden / gesamt, auswaertssieg / gesamt
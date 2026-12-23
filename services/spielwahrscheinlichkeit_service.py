from datetime import datetime
from math import exp, factorial
from models.spiel import Spiel


class SpielwahrscheinlichkeitService:

    MIN_SPIELE = 5
    MAX_TORE = 15

    def __init__(self, letzte_spiele: int | None = None,
                 gewichtung: float = 1.0, ligafaktor: float = 0.0):

        self.letzte_spiele = letzte_spiele
        self.gewichtung = gewichtung
        self.ligafaktor = ligafaktor

    def _statistik_berechnen(self, mannschaft_id: int,
                             spiele: list[Spiel],
                             heim: bool) -> tuple[float, float] | None:

        if heim:
            auswahl = [s for s in spiele if s.abgeschlossen and s.heimmannschaft.id == mannschaft_id]
        else:
            auswahl = [s for s in spiele if s.abgeschlossen and s.gastmannschaft.id == mannschaft_id]

        if len(auswahl) < self.MIN_SPIELE:
            return None

        auswahl = sorted(auswahl, key=lambda s: s.spielbeginn, reverse=True)

        if self.letzte_spiele is not None:
            auswahl = auswahl[:self.letzte_spiele]

        gewichte = [self.gewichtung ** i for i in range(len(auswahl))]

        tore = sum((s.heimtore if heim else s.gasttore) * g for s, g in zip(auswahl, gewichte))
        gegentore = sum((s.gasttore if heim else s.heimtore) * g for s, g in zip(auswahl, gewichte))

        return tore / sum(gewichte), gegentore / sum(gewichte)

    @staticmethod
    def _poisson(k: int, lam: float) -> float:
        return exp(-lam) * lam ** k / factorial(k)

    def _ligastatistik_berechnen(self, spiele: list[Spiel]) -> tuple[float, float]:

        heimtore = sum(s.heimtore for s in spiele)
        gasttore = sum(s.gasttore for s in spiele)

        return heimtore / len(spiele), gasttore / len(spiele)

    def berechnen(self, spiel: Spiel, spiele: list[Spiel],
                  stichtag: datetime | None = None) -> tuple[float, float, float] | None:

        if stichtag is None:
            stichtag = spiel.spielbeginn

        vergangene_spiele = [
            s for s in spiele
            if s.abgeschlossen
            and s.wettbewerb.id == spiel.wettbewerb.id
            and s.spielbeginn < stichtag
            and s.id != spiel.id
        ]

        heim_id = spiel.heimmannschaft.id
        gast_id = spiel.gastmannschaft.id

        heim = self._statistik_berechnen(heim_id, vergangene_spiele, True)
        heim_auswaerts = self._statistik_berechnen(heim_id, vergangene_spiele, False)
        gast = self._statistik_berechnen(gast_id, vergangene_spiele, False)
        gast_heim = self._statistik_berechnen(gast_id, vergangene_spiele, True)

        if any(s is None for s in (heim, heim_auswaerts, gast, gast_heim)):
            return None

        lambda_heim = (heim[0] + gast[1]) / 2
        lambda_gast = (gast[0] + heim[1]) / 2

        if self.ligafaktor > 0:

            liga_heim, liga_gast = self._ligastatistik_berechnen(vergangene_spiele)

            if liga_heim > 0 and liga_gast > 0:

                relativ_heim = heim[0] * gast[1] / liga_heim
                relativ_gast = gast[0] * heim[1] / liga_gast

                lambda_heim = (1 - self.ligafaktor) * lambda_heim + self.ligafaktor * relativ_heim
                lambda_gast = (1 - self.ligafaktor) * lambda_gast + self.ligafaktor * relativ_gast

        heim_verteilung = [self._poisson(k, lambda_heim) for k in range(self.MAX_TORE + 1)]
        gast_verteilung = [self._poisson(k, lambda_gast) for k in range(self.MAX_TORE + 1)]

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
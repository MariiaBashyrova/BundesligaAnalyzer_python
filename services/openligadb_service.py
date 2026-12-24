import requests
from datetime import datetime

from models.liga import Liga
from models.saison import Saison
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel


class OpenLigaDBService:

    BASIS_URL = "https://api.openligadb.de"

    def _abfragen(self, pfad: str):
        antwort = requests.get(f"{self.BASIS_URL}/{pfad}", timeout=30)
        antwort.raise_for_status()
        return antwort.json()

    def ligen_laden(self) -> list[Liga]:
        return [
        Liga(1, "bl1", "1. Bundesliga"),
        Liga(2, "bl2", "2. Bundesliga"),
        Liga(3, "bl3", "3. Liga")
        ]

    def wettbewerbe_laden(self, liga: Liga) -> list[Wettbewerb]:
        daten = self._abfragen("getavailableleagues")

        wettbewerbe = [
            Wettbewerb(d["leagueId"], liga, Saison(int(d["leagueSeason"])))
            for d in daten
            if d["leagueShortcut"] == liga.kuerzel
            and str(d["leagueSeason"]).isdigit()
        ]

        return sorted(wettbewerbe, key=lambda w: w.saison.jahr, reverse=True)

    def _mannschaft_erstellen(self, daten: dict) -> Mannschaft:
        return Mannschaft(
            daten["teamId"],
            daten["teamName"],
            daten.get("shortName") or daten["teamName"]
        )

    def mannschaften_laden(self, wettbewerb: Wettbewerb) -> list[Mannschaft]:
        daten = self._abfragen(
            f"getavailableteams/{wettbewerb.liga.kuerzel}/{wettbewerb.saison.jahr}"
        )

        return [self._mannschaft_erstellen(d) for d in daten]

    def _endergebnis_ermitteln(self, daten: dict) -> tuple[int | None, int | None]:
        if not daten["matchIsFinished"]:
            return None, None

        for ergebnis in daten["matchResults"]:
            if ergebnis["resultTypeID"] == 2:
                return ergebnis["pointsTeam1"], ergebnis["pointsTeam2"]

        raise ValueError(f"Endergebnis fehlt: Spiel {daten['matchID']}")

    def spiele_laden(self, wettbewerb: Wettbewerb) -> list[Spiel]:
        daten = self._abfragen(
            f"getmatchdata/{wettbewerb.liga.kuerzel}/{wettbewerb.saison.jahr}"
        )

        spiele = []

        for d in daten:
            heimtore, gasttore = self._endergebnis_ermitteln(d)

            spiel = Spiel(
                d["matchID"],
                wettbewerb,
                self._mannschaft_erstellen(d["team1"]),
                self._mannschaft_erstellen(d["team2"]),
                d["group"]["groupOrderID"],
                datetime.fromisoformat(d["matchDateTime"]),
                heimtore,
                gasttore,
                d["matchIsFinished"]
            )

            spiele.append(spiel)

        return spiele
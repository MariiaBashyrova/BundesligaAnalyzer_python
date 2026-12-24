from services.openligadb_service import OpenLigaDBService

api = OpenLigaDBService()

for jahr in (2021, 2022, 2024):

    print(f"\n3. Liga - Saison {jahr}/{jahr + 1}")
    print("-" * 70)

    teams = api._abfragen(f"getavailableteams/bl3/{jahr}")
    spiele = api._abfragen(f"getmatchdata/bl3/{jahr}")

    team_ids = {t["teamId"] for t in teams}

    print(f"Mannschaften: {len(teams)}")
    print(f"Spiele: {len(spiele)}")

    for spiel in spiele:

        heim = spiel["team1"]
        gast = spiel["team2"]

        bezeichnung = (
            f'{spiel["matchID"]}: '
            f'{heim["teamName"]} - {gast["teamName"]}'
        )

        for team in (heim, gast):
            if team["teamId"] not in team_ids:
                print(f"Fehlende Mannschaft: {team}")

        if not spiel["matchIsFinished"]:
            print(f"Nicht abgeschlossen: {bezeichnung}")
            print(spiel["matchResults"])

        elif not any(
            r["resultTypeID"] == 2
            for r in spiel["matchResults"]
        ):
            print(f"Endergebnis fehlt: {bezeichnung}")
            print(spiel["matchResults"])
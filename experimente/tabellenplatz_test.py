from services.datenbank_service import DatenbankService
from services.tabellenplatzwahrscheinlichkeit_service import TabellenplatzwahrscheinlichkeitService
from models.saison import Saison

db = DatenbankService()
service = TabellenplatzwahrscheinlichkeitService()

for liga in db.ligen_laden():

    service.trainieren(liga, 2021, 2024)

    wettbewerb = db.wettbewerb_laden(liga, Saison(2025))
    spiele = db.spiele_laden(wettbewerb)

    print(f"\n{liga.name} - Spieltag 15")
    print("-" * 80)

    for spiel in spiele:

        if spiel.spieltag != 15:
            continue

        wahrscheinlichkeiten = service.berechnen(spiel, spiele)

        if wahrscheinlichkeiten is None:
            continue

        h, u, a = wahrscheinlichkeiten

        print(f"{spiel.heimmannschaft.kurzname:>18} - "
              f"{spiel.gastmannschaft.kurzname:<18} | "
              f"H: {h:6.1%} U: {u:6.1%} A: {a:6.1%} | "
              f"{spiel.heimtore}:{spiel.gasttore}")
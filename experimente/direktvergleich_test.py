from services.datenbank_service import DatenbankService
from services.direktvergleichwahrscheinlichkeit_service import DirektvergleichwahrscheinlichkeitService
from models.saison import Saison

db = DatenbankService()

modell_f2a = DirektvergleichwahrscheinlichkeitService(False)
modell_f2b = DirektvergleichwahrscheinlichkeitService(True)

modell_f2a.historische_daten_laden(2021, 2025)
modell_f2b.historische_daten_laden(2021, 2025)

modelle = {
    "F2a": modell_f2a,
    "F2b": modell_f2b
}

for liga in db.ligen_laden():

    wettbewerb = db.wettbewerb_laden(liga, Saison(2025))
    spiele = db.spiele_laden(wettbewerb)

    print(f"\n{liga.name} - Spieltag 15")
    print("-" * 90)

    for spiel in spiele:

        if spiel.spieltag != 15:
            continue

        print(f"\n{spiel.heimmannschaft.kurzname} - "
              f"{spiel.gastmannschaft.kurzname} | "
              f"Ergebnis: {spiel.heimtore}:{spiel.gasttore}")

        for name, modell in modelle.items():

            ergebnisse = modell._direktvergleich_ermitteln(spiel, spiele)
            p = modell.berechnen(spiel, spiele)

            if p is None:
                print(f"  {name}: {len(ergebnisse)} Spiele | "
                      "Nicht genügend Daten")
                continue

            h, u, a = p

            print(f"  {name}: {len(ergebnisse)} Spiele | "
                  f"H: {h:6.1%} U: {u:6.1%} A: {a:6.1%}")
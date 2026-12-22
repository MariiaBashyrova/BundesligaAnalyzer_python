from services.datenbank_service import DatenbankService
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from models.saison import Saison

db = DatenbankService()

liga = next(l for l in db.ligen_laden() if l.kuerzel == "bl1")
wettbewerb = db.wettbewerb_laden(liga, Saison(2025))
spiele = db.spiele_laden(wettbewerb)

modelle = {
    "A - Immer Heimsieg": None,
    "B - Gesamte Saison": SpielwahrscheinlichkeitService(),
    "C - Letzte 5 Spiele": SpielwahrscheinlichkeitService(letzte_spiele=5),
    "D1 - Gewichtung 0.95": SpielwahrscheinlichkeitService(gewichtung=0.95),
    "D2 - Gewichtung 0.90": SpielwahrscheinlichkeitService(gewichtung=0.90),
    "D3 - Gewichtung 0.80": SpielwahrscheinlichkeitService(gewichtung=0.80),
    "E1 - Relative Staerke": SpielwahrscheinlichkeitService(ligafaktor=1.0),
    "E2 - Kombiniert": SpielwahrscheinlichkeitService(ligafaktor=0.5)
}

statistik = {
    name: {"anzahl": 0, "richtig": 0, "brier": 0.0}
    for name in modelle
}

for spiel in spiele:

    if not spiel.abgeschlossen or spiel.spieltag < 6:
        continue

    prognosen = {
        name: (1.0, 0.0, 0.0) if modell is None
        else modell.berechnen(spiel, spiele)
        for name, modell in modelle.items()
    }

    if any(p is None for p in prognosen.values()):
        continue

    if spiel.heimtore > spiel.gasttore:
        tatsaechlich = 0
    elif spiel.heimtore == spiel.gasttore:
        tatsaechlich = 1
    else:
        tatsaechlich = 2

    for name, prognose in prognosen.items():

        erwartet = prognose.index(max(prognose))

        brier = sum((p - int(i == tatsaechlich)) ** 2
                    for i, p in enumerate(prognose))

        statistik[name]["anzahl"] += 1
        statistik[name]["richtig"] += int(erwartet == tatsaechlich)
        statistik[name]["brier"] += brier

print(f"{'Modell':<25} {'Spiele':>7} {'Richtig':>8} {'Quote':>10} {'Brier Score':>12}")
print("-" * 66)

for name, s in statistik.items():

    n = s["anzahl"]

    if n == 0:
        continue

    print(f"{name:<25} {n:>7} {s['richtig']:>8} {s['richtig']/n:>10.2%} {s['brier']/n:>12.4f}")
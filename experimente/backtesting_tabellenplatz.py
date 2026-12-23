from services.datenbank_service import DatenbankService
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellenplatzwahrscheinlichkeit_service import TabellenplatzwahrscheinlichkeitService
from models.saison import Saison

db = DatenbankService()

modell_b = SpielwahrscheinlichkeitService()
modell_f1 = TabellenplatzwahrscheinlichkeitService()

TESTJAHR = 2025
MIN_SPIELTAG = 11

modelle = {
    "B - Torstatistik": modell_b,
    "F1 - Tabellenplatz": modell_f1
}

for liga in db.ligen_laden():

    modell_f1.trainieren(liga, 2021, 2024)

    wettbewerb = db.wettbewerb_laden(liga, Saison(TESTJAHR))
    spiele = db.spiele_laden(wettbewerb)

    statistik = {
        name: {"anzahl": 0, "richtig": 0, "brier": 0.0}
        for name in modelle
    }

    uebersprungen = 0

    spieltage = sorted({
        s.spieltag for s in spiele
        if s.spieltag >= MIN_SPIELTAG
    })

    for spieltag in spieltage:

        zielspiele = [s for s in spiele if s.spieltag == spieltag]
        stichtag = min(s.spielbeginn for s in zielspiele)

        vergangene_spiele = [
            s for s in spiele
            if s.abgeschlossen and s.spielbeginn < stichtag
        ]

        for spiel in zielspiele:

            if not spiel.abgeschlossen:
                continue

            wahrscheinlichkeiten = {
                "B - Torstatistik":
                    modell_b.berechnen(spiel, vergangene_spiele),
                "F1 - Tabellenplatz":
                    modell_f1.berechnen(spiel, spiele)
            }

            if any(p is None for p in wahrscheinlichkeiten.values()):
                uebersprungen += 1
                continue

            if spiel.heimtore > spiel.gasttore:
                tatsaechlich = 0
            elif spiel.heimtore == spiel.gasttore:
                tatsaechlich = 1
            else:
                tatsaechlich = 2

            for name, p in wahrscheinlichkeiten.items():

                prognose = max(range(3), key=lambda i: p[i])

                statistik[name]["anzahl"] += 1
                statistik[name]["richtig"] += int(prognose == tatsaechlich)

                statistik[name]["brier"] += sum(
                    (p[i] - int(i == tatsaechlich)) ** 2
                    for i in range(3)
                )

    print(f"\n{liga.name} - Saison {TESTJAHR}/{TESTJAHR + 1}")
    print("-" * 75)

    print(f"{'Modell':<25} {'Spiele':>8} {'Richtig':>8} "
          f"{'Trefferquote':>14} {'Brier Score':>14}")

    for name, werte in statistik.items():

        anzahl = werte["anzahl"]

        if anzahl == 0:
            continue

        quote = werte["richtig"] / anzahl
        brier = werte["brier"] / anzahl

        print(f"{name:<25} {anzahl:>8} {werte['richtig']:>8} "
              f"{quote:>14.2%} {brier:>14.4f}")

    print(f"\nÜbersprungene Spiele: {uebersprungen}")
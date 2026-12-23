from services.datenbank_service import DatenbankService
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellenplatzwahrscheinlichkeit_service import TabellenplatzwahrscheinlichkeitService
from services.direktvergleichwahrscheinlichkeit_service import DirektvergleichwahrscheinlichkeitService
from models.saison import Saison

db = DatenbankService()

modell_b = SpielwahrscheinlichkeitService()
modell_f1 = TabellenplatzwahrscheinlichkeitService()
modell_f2a = DirektvergleichwahrscheinlichkeitService(False)

TESTJAHR = 2026
MIN_SPIELTAG = 11

modell_f2a.historische_daten_laden(2021, TESTJAHR)

# Gewichte: B, F1, F2a
MODELLE = {
    "B - Torstatistik":       (1, 0, 0),
    "F1 - Tabellenplatz":     (0, 1, 0),
    "G1 - 50/50/0":           (50, 50, 0),
    "G2 - 70/30/0":           (70, 30, 0),
    "G3 - 30/70/0":           (30, 70, 0),
    "G4 - 45/45/10":          (45, 45, 10),
    "G5 - 40/40/20":          (40, 40, 20),
    "G6 - Gleichgewichtet":   (1, 1, 1)
}


def kombinieren(wahrscheinlichkeiten, gewichte):

    verfuegbar = [
        (p, g)
        for p, g in zip(wahrscheinlichkeiten, gewichte)
        if p is not None and g > 0
    ]

    gesamtgewicht = sum(g for p, g in verfuegbar)

    if gesamtgewicht == 0:
        return None

    return tuple(
        sum(p[i] * g for p, g in verfuegbar) / gesamtgewicht
        for i in range(3)
    )


for liga in db.ligen_laden():

    modell_f1.trainieren(liga, 2021, TESTJAHR - 1)

    wettbewerb = db.wettbewerb_laden(liga, Saison(TESTJAHR))
    spiele = db.spiele_laden(wettbewerb)

    statistik = {
        name: {"anzahl": 0, "richtig": 0, "brier": 0.0}
        for name in MODELLE
    }

    uebersprungen = 0
    direktvergleich_verfuegbar = 0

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

            p_b = modell_b.berechnen(spiel, vergangene_spiele)
            p_f1 = modell_f1.berechnen(spiel, spiele)
            p_f2a = modell_f2a.berechnen(spiel, spiele)

            # Gleiche Datengrundlage für alle Modelle
            if p_b is None or p_f1 is None:
                uebersprungen += 1
                continue

            if p_f2a is not None:
                direktvergleich_verfuegbar += 1

            wahrscheinlichkeiten = (p_b, p_f1, p_f2a)

            if spiel.heimtore > spiel.gasttore:
                tatsaechlich = 0
            elif spiel.heimtore == spiel.gasttore:
                tatsaechlich = 1
            else:
                tatsaechlich = 2

            for name, gewichte in MODELLE.items():

                p = kombinieren(wahrscheinlichkeiten, gewichte)

                if p is None:
                    continue

                prognose = max(range(3), key=lambda i: p[i])

                statistik[name]["anzahl"] += 1
                statistik[name]["richtig"] += int(
                    prognose == tatsaechlich
                )

                statistik[name]["brier"] += sum(
                    (p[i] - int(i == tatsaechlich)) ** 2
                    for i in range(3)
                )

    print(f"\n{liga.name} - Saison {TESTJAHR}/{TESTJAHR + 1}")
    print("-" * 85)

    print(f"{'Modell':<28} {'Spiele':>8} {'Richtig':>8} "
          f"{'Trefferquote':>14} {'Brier Score':>14}")

    for name, werte in sorted(
        statistik.items(),
        key=lambda item: (
            item[1]["brier"] / item[1]["anzahl"]
            if item[1]["anzahl"] else float("inf")
        )
    ):

        anzahl = werte["anzahl"]

        if anzahl == 0:
            continue

        quote = werte["richtig"] / anzahl
        brier = werte["brier"] / anzahl

        print(f"{name:<28} {anzahl:>8} {werte['richtig']:>8} "
              f"{quote:>14.2%} {brier:>14.4f}")

    print(f"\nÜbersprungene Spiele: {uebersprungen}")
    print(f"Direktvergleich verfügbar: {direktvergleich_verfuegbar}")
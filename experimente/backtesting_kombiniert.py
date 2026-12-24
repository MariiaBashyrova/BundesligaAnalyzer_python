from services.datenbank_service import DatenbankService
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellenplatzwahrscheinlichkeit_service import TabellenplatzwahrscheinlichkeitService
from services.direktvergleichwahrscheinlichkeit_service import DirektvergleichwahrscheinlichkeitService
from models.saison import Saison


TESTJAHR = 2025
MIN_SPIELTAG = 11

MODELLE = {
    "B - Torstatistik": (1, 0, 0),
    "F1 - Tabellenplatz": (0, 1, 0),
    "G1 - 50/50/0": (50, 50, 0),
    "G2 - 70/30/0": (70, 30, 0),
    "G3 - 30/70/0": (30, 70, 0),
    "G4 - 45/45/10": (45, 45, 10),
    "G5 - 40/40/20": (40, 40, 20),
    "G6 - Gleichgewichtet": (1, 1, 1)
}

NULLMODELLE = [
    "N1 - Immer Heimsieg",
    "N2 - Gleichverteilung",
    "N3 - Ligastatistik"
]

ERGEBNISNAMEN = ["Heimsieg", "Unentschieden", "Auswaertssieg"]


def ergebnis_ermitteln(spiel):
    if spiel.heimtore > spiel.gasttore:
        return 0
    if spiel.heimtore == spiel.gasttore:
        return 1
    return 2


def kombinieren(wahrscheinlichkeiten, gewichte):
    auswahl = [
        (p, g) for p, g in zip(wahrscheinlichkeiten, gewichte)
        if p is not None and g > 0
    ]

    gesamtgewicht = sum(g for p, g in auswahl)

    if gesamtgewicht == 0:
        return None

    return tuple(
        sum(p[i] * g for p, g in auswahl) / gesamtgewicht
        for i in range(3)
    )


def ligastatistik_berechnen(db, liga, startjahr, endjahr):
    ergebnisse = [0, 0, 0]

    for jahr in range(startjahr, endjahr + 1):
        wettbewerb = db.wettbewerb_laden(liga, Saison(jahr))

        if wettbewerb is None:
            continue

        for spiel in db.spiele_laden(wettbewerb):
            if spiel.abgeschlossen:
                ergebnisse[ergebnis_ermitteln(spiel)] += 1

    gesamt = sum(ergebnisse)

    if gesamt == 0:
        return None

    return tuple(e / gesamt for e in ergebnisse)


def statistik_erstellen():
    return {
        name: {
            "anzahl": 0,
            "richtig": 0.0,
            "brier": 0.0,
            "matrix": [[0.0] * 3 for _ in range(3)],
            "brier_ergebnisse": [0.0] * 3,
            "wahrscheinlichkeitssummen": [0.0] * 3,
            "max_wahrscheinlichkeiten": [0.0] * 3
        }
        for name in list(MODELLE) + NULLMODELLE
    }


def statistik_aktualisieren(statistik, wahrscheinlichkeiten, ergebnis):
    maximum = max(wahrscheinlichkeiten)

    prognosen = [
        i for i, p in enumerate(wahrscheinlichkeiten)
        if abs(p - maximum) < 1e-12
    ]

    statistik["anzahl"] += 1

    for prognose in prognosen:
        statistik["matrix"][ergebnis][prognose] += 1 / len(prognosen)

    if ergebnis in prognosen:
        statistik["richtig"] += 1 / len(prognosen)

    for i, p in enumerate(wahrscheinlichkeiten):
        fehler = (p - int(i == ergebnis)) ** 2

        statistik["brier"] += fehler
        statistik["brier_ergebnisse"][i] += fehler
        statistik["wahrscheinlichkeitssummen"][i] += p
        statistik["max_wahrscheinlichkeiten"][i] = max(
            statistik["max_wahrscheinlichkeiten"][i], p
        )


def statistik_ausgeben(statistik):
    print("-" * 85)

    print(
        f"{'Modell':30}"
        f"{'Spiele':>10}"
        f"{'Richtig':>12}"
        f"{'Trefferquote':>16}"
        f"{'Brier':>12}"
    )

    ergebnisse = sorted(
        statistik.items(),
        key=lambda item: (
            item[1]["brier"] / item[1]["anzahl"]
            if item[1]["anzahl"] else float("inf")
        )
    )

    for name, s in ergebnisse:
        n = s["anzahl"]

        if n == 0:
            print(f"{name:30} Keine Prognosen")
            continue

        print(
            f"{name:30}"
            f"{n:>10}"
            f"{s['richtig']:>12.2f}"
            f"{s['richtig'] / n:>16.2%}"
            f"{s['brier'] / n:>12.4f}"
        )


def konfusionsmatrix_ausgeben(name, statistik):
    matrix = statistik["matrix"]
    n = statistik["anzahl"]

    if n == 0:
        return

    print(f"\n{name}")
    print("-" * 60)

    print(f"{'Ist / Prognose':20}{'1':>12}{'X':>12}{'2':>12}")

    for i, zeile in enumerate(matrix):
        print(
            f"{ERGEBNISNAMEN[i]:20}"
            + "".join(f"{wert:>12.2f}" for wert in zeile)
        )

    print()

    print(
        f"{'Ergebnis':20}"
        f"{'Ist':>10}"
        f"{'Prognose':>10}"
        f"{'Richtig':>10}"
        f"{'Recall':>12}"
        f"{'Precision':>12}"
    )

    for i in range(3):
        tatsaechlich = sum(matrix[i])
        prognostiziert = sum(matrix[j][i] for j in range(3))
        richtig = matrix[i][i]

        recall = f"{richtig / tatsaechlich:.2%}" if tatsaechlich else "-"
        precision = f"{richtig / prognostiziert:.2%}" if prognostiziert else "-"

        print(
            f"{ERGEBNISNAMEN[i]:20}"
            f"{tatsaechlich:>10.2f}"
            f"{prognostiziert:>10.2f}"
            f"{richtig:>10.2f}"
            f"{recall:>12}"
            f"{precision:>12}"
        )


def unentschieden_analyse_ausgeben(statistik):
    print("\nUnentschieden-Analyse")
    print("-" * 105)

    print(
        f"{'Modell':30}"
        f"{'Ist':>8}"
        f"{'Prognose':>10}"
        f"{'Richtig':>10}"
        f"{'Ist-Anteil':>12}"
        f"{'Durchschn. P':>14}"
        f"{'Max. P':>10}"
        f"{'Brier X':>10}"
    )

    for name, s in statistik.items():
        n = s["anzahl"]

        if n == 0:
            continue

        matrix = s["matrix"]

        tatsaechlich = sum(matrix[1])
        prognostiziert = sum(matrix[i][1] for i in range(3))
        richtig = matrix[1][1]

        print(
            f"{name:30}"
            f"{tatsaechlich:>8.0f}"
            f"{prognostiziert:>10.2f}"
            f"{richtig:>10.2f}"
            f"{tatsaechlich / n:>12.2%}"
            f"{s['wahrscheinlichkeitssummen'][1] / n:>14.2%}"
            f"{s['max_wahrscheinlichkeiten'][1]:>10.2%}"
            f"{s['brier_ergebnisse'][1] / n:>10.4f}"
        )


def main():
    db = DatenbankService()

    modell_b = SpielwahrscheinlichkeitService()
    modell_f1 = TabellenplatzwahrscheinlichkeitService()
    modell_f2a = DirektvergleichwahrscheinlichkeitService()

    modell_f2a.historische_daten_laden(2021, TESTJAHR)

    for liga in db.ligen_laden():
        wettbewerb = db.wettbewerb_laden(liga, Saison(TESTJAHR))

        if wettbewerb is None:
            continue

        print(f"\n{liga.name} - Saison {TESTJAHR}/{TESTJAHR + 1}")

        modell_f1.trainieren(liga, 2021, TESTJAHR - 1)

        liga_wahrscheinlichkeiten = ligastatistik_berechnen(
            db, liga, 2021, TESTJAHR - 1
        )

        if liga_wahrscheinlichkeiten is None:
            print("Keine historische Ligastatistik vorhanden.")
            continue

        print(
            f"Ligastatistik: "
            f"Heimsieg {liga_wahrscheinlichkeiten[0]:.2%}, "
            f"Unentschieden {liga_wahrscheinlichkeiten[1]:.2%}, "
            f"Auswaertssieg {liga_wahrscheinlichkeiten[2]:.2%}"
        )

        spiele = db.spiele_laden(wettbewerb)

        stichtage = {
            spieltag: min(
                s.spielbeginn for s in spiele
                if s.spieltag == spieltag
            )
            for spieltag in {s.spieltag for s in spiele}
        }

        statistik = statistik_erstellen()

        uebersprungen = 0
        direktvergleich_verfuegbar = 0

        for spiel in spiele:
            if not spiel.abgeschlossen:
                continue

            if spiel.spieltag < MIN_SPIELTAG:
                continue

            stichtag = stichtage[spiel.spieltag]

            p_b = modell_b.berechnen(spiel, spiele, stichtag)
            p_f1 = modell_f1.berechnen(spiel, spiele, stichtag)
            p_f2a = modell_f2a.berechnen(spiel, spiele, stichtag)

            if p_b is None or p_f1 is None:
                uebersprungen += 1
                continue

            if p_f2a is not None:
                direktvergleich_verfuegbar += 1

            ergebnis = ergebnis_ermitteln(spiel)
            wahrscheinlichkeiten = (p_b, p_f1, p_f2a)

            for name, gewichte in MODELLE.items():
                prognose = kombinieren(wahrscheinlichkeiten, gewichte)

                statistik_aktualisieren(
                    statistik[name], prognose, ergebnis
                )

            nullprognosen = [
                (1.0, 0.0, 0.0),
                (1 / 3, 1 / 3, 1 / 3),
                liga_wahrscheinlichkeiten
            ]

            for name, prognose in zip(NULLMODELLE, nullprognosen):
                statistik_aktualisieren(
                    statistik[name], prognose, ergebnis
                )

        statistik_ausgeben(statistik)

        print(f"\nÜbersprungene Spiele: {uebersprungen}")
        print(f"Direktvergleich verfügbar: {direktvergleich_verfuegbar}")

        for name, s in statistik.items():
            konfusionsmatrix_ausgeben(name, s)

        unentschieden_analyse_ausgeben(statistik)


if __name__ == "__main__":
    main()
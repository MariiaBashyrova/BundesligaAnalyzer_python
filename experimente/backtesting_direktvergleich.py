from services.datenbank_service import DatenbankService
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellenplatzwahrscheinlichkeit_service import TabellenplatzwahrscheinlichkeitService
from services.direktvergleichwahrscheinlichkeit_service import DirektvergleichwahrscheinlichkeitService
from models.saison import Saison

db = DatenbankService()

modell_b = SpielwahrscheinlichkeitService()
modell_f1 = TabellenplatzwahrscheinlichkeitService()
modell_f2a = DirektvergleichwahrscheinlichkeitService(False)
modell_f2b = DirektvergleichwahrscheinlichkeitService(True)

TESTJAHR = 2025
MIN_SPIELTAG = 11

modell_f2a.historische_daten_laden(2021, TESTJAHR)
modell_f2b.historische_daten_laden(2021, TESTJAHR)

modelle = {
    "B - Torstatistik": modell_b,
    "F1 - Tabellenplatz": modell_f1,
    "F2a - Direktvergleich": modell_f2a,
    "F2b - Heim/Auswaerts": modell_f2b
}


def statistik_erstellen():
    return {
        name: {"anzahl": 0, "richtig": 0, "brier": 0.0}
        for name in modelle
    }


def statistik_aktualisieren(statistik, name, p, tatsaechlich):

    prognose = max(range(3), key=lambda i: p[i])

    statistik[name]["anzahl"] += 1
    statistik[name]["richtig"] += int(prognose == tatsaechlich)

    statistik[name]["brier"] += sum(
        (p[i] - int(i == tatsaechlich)) ** 2
        for i in range(3)
    )


def statistik_ausgeben(titel, statistik, gesamtspiele):

    print(f"\n{titel}")
    print("-" * 100)

    print(f"{'Modell':<25} {'Spiele':>8} {'Richtig':>8} "
          f"{'Trefferquote':>14} {'Brier Score':>14} "
          f"{'Abdeckung':>12}")

    for name, werte in statistik.items():

        anzahl = werte["anzahl"]

        if anzahl == 0:
            print(f"{name:<25} Keine Prognosen")
            continue

        quote = werte["richtig"] / anzahl
        brier = werte["brier"] / anzahl
        abdeckung = anzahl / gesamtspiele

        print(f"{name:<25} {anzahl:>8} {werte['richtig']:>8} "
              f"{quote:>14.2%} {brier:>14.4f} "
              f"{abdeckung:>12.2%}")


for liga in db.ligen_laden():

    modell_f1.trainieren(liga, 2021, TESTJAHR - 1)

    wettbewerb = db.wettbewerb_laden(liga, Saison(TESTJAHR))
    spiele = db.spiele_laden(wettbewerb)

    einzelstatistik = statistik_erstellen()
    vergleichsstatistik = statistik_erstellen()

    gesamtspiele = 0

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

            gesamtspiele += 1

            wahrscheinlichkeiten = {
                "B - Torstatistik":
                    modell_b.berechnen(spiel, vergangene_spiele),

                "F1 - Tabellenplatz":
                    modell_f1.berechnen(spiel, spiele),

                "F2a - Direktvergleich":
                    modell_f2a.berechnen(spiel, spiele),

                "F2b - Heim/Auswaerts":
                    modell_f2b.berechnen(spiel, spiele)
            }

            if spiel.heimtore > spiel.gasttore:
                tatsaechlich = 0
            elif spiel.heimtore == spiel.gasttore:
                tatsaechlich = 1
            else:
                tatsaechlich = 2

            # Einzelbewertung
            for name, p in wahrscheinlichkeiten.items():

                if p is not None:
                    statistik_aktualisieren(
                        einzelstatistik, name, p, tatsaechlich
                    )

            # Vergleich auf identischer Datengrundlage
            if all(p is not None for p in wahrscheinlichkeiten.values()):

                for name, p in wahrscheinlichkeiten.items():

                    statistik_aktualisieren(
                        vergleichsstatistik, name, p, tatsaechlich
                    )

    print(f"\n{'=' * 100}")
    print(f"{liga.name} - Saison {TESTJAHR}/{TESTJAHR + 1}")
    print(f"Spiele insgesamt: {gesamtspiele}")

    statistik_ausgeben(
        "Einzelbewertung",
        einzelstatistik,
        gesamtspiele
    )

    statistik_ausgeben(
        "Direkter Modellvergleich",
        vergleichsstatistik,
        gesamtspiele
    )
from services.datenbank_service import DatenbankService
from services.tabellen_service import TabellenService

db = DatenbankService()
tabellen_service = TabellenService()

STARTJAHR = 2021
ENDJAHR = 2024
MIN_SPIELTAG = 11

BEREICHE = [
    (-17, -12),
    (-11, -8),
    (-7, -4),
    (-3, 3),
    (4, 7),
    (8, 11),
    (12, 17)
]

for liga in db.ligen_laden():

    statistik = {d: [0, 0, 0] for d in range(-17, 18)}

    # Historische Daten analysieren
    for wettbewerb in db.wettbewerbe_laden(liga.id):

        if not STARTJAHR <= wettbewerb.saison.jahr <= ENDJAHR:
            continue

        mannschaften = db.mannschaften_laden(wettbewerb)
        spiele = db.spiele_laden(wettbewerb)

        spieltage = sorted({s.spieltag for s in spiele if s.spieltag >= MIN_SPIELTAG})

        for spieltag in spieltage:

            zielspiele = [s for s in spiele if s.spieltag == spieltag]
            stichtag = min(s.spielbeginn for s in zielspiele)

            vergangene_spiele = [
                s for s in spiele
                if s.abgeschlossen and s.spielbeginn < stichtag
            ]

            tabelle = tabellen_service.berechnen(
                wettbewerb, spieltag - 1, mannschaften, vergangene_spiele
            )

            plaetze = {e.mannschaft.id: e.platz for e in tabelle.eintraege}

            for spiel in zielspiele:

                if not spiel.abgeschlossen:
                    continue

                differenz = (plaetze[spiel.gastmannschaft.id]
                             - plaetze[spiel.heimmannschaft.id])

                if spiel.heimtore > spiel.gasttore:
                    index = 0
                elif spiel.heimtore == spiel.gasttore:
                    index = 1
                else:
                    index = 2

                statistik[differenz][index] += 1

    # Detaillierte Statistik ausgeben
    print(f"\n{liga.name}")
    print("-" * 70)
    print(f"{'Differenz':>10} {'Spiele':>8} {'Heimsieg':>12} "
          f"{'Remis':>12} {'Auswärtssieg':>14}")

    for differenz, ergebnisse in sorted(statistik.items()):

        anzahl = sum(ergebnisse)

        if anzahl == 0:
            continue

        h, u, a = [e / anzahl for e in ergebnisse]

        print(f"{differenz:>+10} {anzahl:>8} {h:>12.2%} "
              f"{u:>12.2%} {a:>14.2%}")

    print(f"\nSpiele insgesamt: {sum(sum(e) for e in statistik.values())}")

    # Gruppierte Statistik ausgeben
    print("\nGruppierte Statistik")
    print("-" * 70)

    for von, bis in BEREICHE:

        ergebnisse = [
            sum(statistik[d][i] for d in range(von, bis + 1))
            for i in range(3)
        ]

        anzahl = sum(ergebnisse)

        if anzahl == 0:
            continue

        h, u, a = [e / anzahl for e in ergebnisse]

        print(f"{von:>+3} bis {bis:>+3}: "
              f"{anzahl:>4} Spiele | "
              f"H: {h:>7.2%} | "
              f"U: {u:>7.2%} | "
              f"A: {a:>7.2%}")
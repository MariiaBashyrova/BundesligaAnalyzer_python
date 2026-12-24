from services.datenbank_service import DatenbankService
from services.prognose_service import PrognoseService
from services.tabellen_service import TabellenService
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from services.tabellenplatzwahrscheinlichkeit_service import TabellenplatzwahrscheinlichkeitService
from services.direktvergleichwahrscheinlichkeit_service import DirektvergleichwahrscheinlichkeitService
from services.kombiniertewahrscheinlichkeit_service import KombiniertewahrscheinlichkeitService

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
    "N1 - Unveraenderte Tabelle",
    "N2 - Gleichverteilung"
]


class GleichverteilungService:

    def berechnen(self, spiel, spiele, stichtag=None):
        return 1 / 3, 1 / 3, 1 / 3


def statistik_erstellen():
    return {
        name: {
            "spieltage": 0,
            "anzahl": 0,
            "richtig": 0,
            "abweichung_1": 0,
            "abweichung_2": 0,
            "fehler": 0,
            "brier": 0.0
        }
        for name in list(MODELLE) + NULLMODELLE
    }


def gleichwertige_plaetze(eintrag, eintraege):

    return [
        e.platz for e in eintraege
        if e.punkte == eintrag.punkte
        and e.tordifferenz == eintrag.tordifferenz
        and e.tore == eintrag.tore
    ]


def statistik_aktualisieren(statistik, tabelle):

    statistik["spieltage"] += 1
    anzahl_mannschaften = len(tabelle.eintraege)

    for e in tabelle.eintraege:

        prognose = e.prognostizierter_platz
        plaetze = gleichwertige_plaetze(e, tabelle.eintraege)

        abweichung = min(abs(prognose - platz) for platz in plaetze)

        statistik["anzahl"] += 1
        statistik["richtig"] += int(abweichung == 0)
        statistik["abweichung_1"] += int(abweichung <= 1)
        statistik["abweichung_2"] += int(abweichung <= 2)
        statistik["fehler"] += abweichung

        brier = sum(
            (
                e.platzwahrscheinlichkeiten.get(platz, 0.0)
                - (1 / len(plaetze) if platz in plaetze else 0.0)
            ) ** 2
            for platz in range(1, anzahl_mannschaften + 1)
        )

        statistik["brier"] += brier


def nullmodell_n1(wettbewerb, spieltag, mannschaften, spiele):

    service = PrognoseService()
    tabellen_service = TabellenService()

    stichtag = min(
        s.spielbeginn for s in spiele
        if s.spieltag == spieltag
    )

    vergangene_spiele = [
        s for s in spiele
        if s.abgeschlossen and s.spielbeginn < stichtag
    ]

    alte_tabelle = tabellen_service.berechnen(
        wettbewerb, spieltag, mannschaften, vergangene_spiele
    )

    aktuelle_tabelle = tabellen_service.berechnen(
        wettbewerb, spieltag, mannschaften, spiele
    )

    eintraege = service._eintraege_erstellen(aktuelle_tabelle, [])

    for e in eintraege:
        alter_eintrag = alte_tabelle.eintrag_finden(e.mannschaft.id)

        e.prognostizierter_platz = alter_eintrag.platz
        e.platzwahrscheinlichkeiten = {alter_eintrag.platz: 1.0}

    aktuelle_tabelle.eintraege = eintraege

    return aktuelle_tabelle


def nullmodell_n2(wettbewerb, spieltag, mannschaften, spiele):

    service = PrognoseService(GleichverteilungService())

    tabelle = service.rueckblick_berechnen(
        wettbewerb, spieltag, mannschaften, spiele
    )

    # Bei gleichen Wahrscheinlichkeiten wird die Position
    # anhand der erwarteten Platzierung bestimmt.

    sortierte_eintraege = sorted(
        tabelle.eintraege,
        key=lambda e: (
            sum(
                platz * wahrscheinlichkeit
                for platz, wahrscheinlichkeit
                in e.platzwahrscheinlichkeiten.items()
            ),
            e.mannschaft.id
        )
    )

    for platz, e in enumerate(sortierte_eintraege, start=1):
        e.prognostizierter_platz = platz

    return tabelle


def statistik_ausgeben(statistik):

    print("-" * 115)

    print(
        f"{'Modell':28}"
        f"{'Spieltage':>10}"
        f"{'Prognosen':>10}"
        f"{'Richtig':>10}"
        f"{'Trefferquote':>14}"
        f"{'Abw. <= 1':>12}"
        f"{'Abw. <= 2':>12}"
        f"{'MAE':>9}"
        f"{'Brier':>10}"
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
            print(f"{name:28} Keine Prognosen")
            continue

        print(
            f"{name:28}"
            f"{s['spieltage']:>10}"
            f"{n:>10}"
            f"{s['richtig']:>10}"
            f"{s['richtig'] / n:>14.2%}"
            f"{s['abweichung_1'] / n:>12.2%}"
            f"{s['abweichung_2'] / n:>12.2%}"
            f"{s['fehler'] / n:>9.3f}"
            f"{s['brier'] / n:>10.4f}"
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

        mannschaften = db.mannschaften_laden(wettbewerb)
        spiele = db.spiele_laden(wettbewerb)

        services = {
            name: PrognoseService(
                KombiniertewahrscheinlichkeitService(
                    modell_b, modell_f1, modell_f2a, gewichte
                )
            )
            for name, gewichte in MODELLE.items()
        }

        statistik = statistik_erstellen()
        uebersprungen = 0

        spieltage = sorted({
            s.spieltag for s in spiele
            if s.spieltag >= MIN_SPIELTAG
        })

        for spieltag in spieltage:

            relevante_spiele = [
                s for s in spiele
                if s.spieltag <= spieltag
            ]

            if not all(s.abgeschlossen for s in relevante_spiele):
                continue

            print(f"Spieltag {spieltag} wird berechnet ...", flush=True)

            prognosen = {}

            for name, service in services.items():

                tabelle = service.rueckblick_berechnen(
                    wettbewerb, spieltag, mannschaften, spiele
                )

                if all(
                    e.prognostizierter_platz is not None
                    and e.platzwahrscheinlichkeiten
                    for e in tabelle.eintraege
                ):
                    prognosen[name] = tabelle
                else:
                    break

            if len(prognosen) != len(MODELLE):
                uebersprungen += 1
                continue

            prognosen[NULLMODELLE[0]] = nullmodell_n1(
                wettbewerb, spieltag, mannschaften, spiele
            )

            prognosen[NULLMODELLE[1]] = nullmodell_n2(
                wettbewerb, spieltag, mannschaften, spiele
            )

            for name, tabelle in prognosen.items():
                statistik_aktualisieren(statistik[name], tabelle)

        statistik_ausgeben(statistik)

        print(f"\nÜbersprungene Spieltage: {uebersprungen}")


if __name__ == "__main__":
    main()
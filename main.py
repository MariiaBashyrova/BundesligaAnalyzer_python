from services.datenbank_service import DatenbankService
from services.prognose_service import PrognoseService
from models.saison import Saison
from time import perf_counter

db = DatenbankService()
service = PrognoseService()

liga = next(l for l in db.ligen_laden() if l.kuerzel == "bl1")
wettbewerb = db.wettbewerb_laden(liga, Saison(2026))

mannschaften = db.mannschaften_laden(wettbewerb)
spiele = db.spiele_laden(wettbewerb)

spieltag = int(input("Prognose bis Spieltag: "))

offene_spiele = [s for s in spiele if s.spieltag <= spieltag and not s.abgeschlossen]

start = perf_counter()
tabelle = service.berechnen(wettbewerb, spieltag, mannschaften, spiele)
dauer = perf_counter() - start

print(f"\nSpieltag: {spieltag}")
print(f"Offene Spiele: {len(offene_spiele)}")
print(f"Berechnungsdauer: {dauer:.3f} Sekunden\n")

print(f"{'Platz':>5} {'Mannschaft':<25} {'Pkt':>4} {'Min':>4} {'Max':>4} {'Moegl. Plaetze':>15} {'Prognose':>10} {'Wahrsch.':>10} {'Summe':>10}")
print("-" * 100)

for e in tabelle.eintraege:
    bereich = f"{e.bester_platz}-{e.schlechtester_platz}"
    prognose = str(e.wahrscheinlichster_platz) if e.wahrscheinlichster_platz is not None else "-"
    wahrscheinlichkeit = f"{e.wahrscheinlichkeit:.2%}" if e.wahrscheinlichkeit is not None else "-"
    summe = f"{sum(e.platzwahrscheinlichkeiten.values()):.2%}" if e.platzwahrscheinlichkeiten else "-"

    print(f"{e.platz:>5} {e.mannschaft.name:<25} {e.punkte:>4} {e.min_punkte:>4} {e.max_punkte:>4} {bereich:>15} {prognose:>10} {wahrscheinlichkeit:>10} {summe:>10}")
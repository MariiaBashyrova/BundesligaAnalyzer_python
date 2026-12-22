from services.datenbank_service import DatenbankService
from services.tabellen_service import TabellenService

db = DatenbankService()
service = TabellenService()

wettbewerb = next(w for w in db.wettbewerbe_laden()
                  if w.liga.kuerzel == "bl1" and w.saison.jahr == 2025)

mannschaften = db.mannschaften_laden(wettbewerb)
spiele = db.spiele_laden(wettbewerb)

tabelle = service.berechnen(wettbewerb, 34, mannschaften, spiele)

print(f"{'Platz':>5} {'Mannschaft':<30} {'Sp':>3} {'S':>3} {'U':>3} {'N':>3} {'TD':>4} {'Pkt':>4}")

for e in tabelle.eintraege:
    print(f"{e.platz:>5} {e.mannschaft.name:<30} {e.anzahl_spiele:>3} {e.siege:>3} {e.unentschieden:>3} {e.niederlagen:>3} {e.tordifferenz:>4} {e.punkte:>4}")
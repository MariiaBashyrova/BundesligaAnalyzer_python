from services.datenbank_service import DatenbankService
from services.tabellen_service import TabellenService
from services.vergleich_service import VergleichService
from models.saison import Saison

db = DatenbankService()
tabellen_service = TabellenService()
vergleich_service = VergleichService()

liga = next(l for l in db.ligen_laden() if l.kuerzel == "bl1")
wettbewerb = db.wettbewerb_laden(liga, Saison(2026))

mannschaften = db.mannschaften_laden(wettbewerb)
spiele = db.spiele_laden(wettbewerb)

spieltag_alt = int(input("Alter Spieltag: "))
spieltag_neu = int(input("Neuer Spieltag: "))

tabelle_alt = tabellen_service.berechnen(wettbewerb, spieltag_alt, mannschaften, spiele)
tabelle_neu = tabellen_service.berechnen(wettbewerb, spieltag_neu, mannschaften, spiele)

vergleich = vergleich_service.vergleichen(tabelle_alt, tabelle_neu)

print(f"\nVergleich: Spieltag {spieltag_alt} - Spieltag {spieltag_neu}\n")

print(f"{'Mannschaft':<25} {'Platz alt':>10} {'Platz neu':>10} {'Diff.':>6} {'Pkt alt':>8} {'Pkt neu':>8} {'Diff.':>6}")
print("-" * 80)

for e in vergleich:
    print(f"{e.mannschaft.name:<25} {e.platz_alt:>10} {e.platz_neu:>10} {e.platzveraenderung:>+6} {e.punkte_alt:>8} {e.punkte_neu:>8} {e.punkteveraenderung:>+6}")
from services.openligadb_service import OpenLigaDBService
from services.datenbank_service import DatenbankService

api = OpenLigaDBService()
db = DatenbankService()

liga = api.ligen_laden()[0]
wettbewerb = next(w for w in api.wettbewerbe_laden(liga) if w.saison.jahr == 2025)

mannschaften = api.mannschaften_laden(wettbewerb)
spiele = api.spiele_laden(wettbewerb)

db.wettbewerbsdaten_speichern(wettbewerb, mannschaften, spiele)

print("Daten erfolgreich gespeichert.")

print("Mannschaften:", len(db.mannschaften_laden(wettbewerb)))
print("Spiele:", len(db.spiele_laden(wettbewerb)))
print("Spieltage:", len(db.spieltage_laden(wettbewerb)))
print("Abgeschlossene Spiele:", sum(s.abgeschlossen for s in db.spiele_laden(wettbewerb)))
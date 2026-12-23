from services.datenbank_service import DatenbankService
from services.openligadb_service import OpenLigaDBService

db = DatenbankService()
api = OpenLigaDBService()

STARTJAHR = 2021
ENDJAHR = 2026

for liga in api.ligen_laden():
    print(f"\n{liga.name}")
    print("-" * 60)

    wettbewerbe = api.wettbewerbe_laden(liga)

    for wettbewerb in sorted(wettbewerbe, key=lambda w: w.saison.jahr):

        if not STARTJAHR <= wettbewerb.saison.jahr <= ENDJAHR:
            continue

        print(f"Saison {wettbewerb.saison.bezeichnung}: ", end="", flush=True)

        try:
            if db.wettbewerbsdaten_vorhanden(wettbewerb):
                print("Bereits vorhanden")
                continue

            mannschaften = api.mannschaften_laden(wettbewerb)
            spiele = api.spiele_laden(wettbewerb)

            db.wettbewerbsdaten_speichern(wettbewerb, mannschaften, spiele)

            abgeschlossen = sum(s.abgeschlossen for s in spiele)

            print(f"{len(mannschaften)} Mannschaften, "
                  f"{len(spiele)} Spiele, "
                  f"{abgeschlossen} abgeschlossen")

        except Exception as ex:
            print(f"Fehler: {ex}")

print("\nDatenimport beendet.")
from services.datenbank_service import DatenbankService
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService
from models.liga import Liga
from models.saison import Saison

db = DatenbankService()
service = SpielwahrscheinlichkeitService()

wettbewerb = db.wettbewerb_laden(Liga(2, "bl2", "2. Bundesliga"), Saison(2026))
spiele = db.spiele_laden(wettbewerb)

spiel = next(s for s in spiele if s.spieltag == 16
             and "Dresden" in s.gastmannschaft.name)

stichtag = min(s.spielbeginn for s in spiele if s.spieltag == 16)
vergangene_spiele = [s for s in spiele if s.abgeschlossen and s.spielbeginn < stichtag]

heim = service._statistik_berechnen(spiel.heimmannschaft.id, vergangene_spiele, True)
gast = service._statistik_berechnen(spiel.gastmannschaft.id, vergangene_spiele, False)

print(f"{spiel.heimmannschaft.name} - {spiel.gastmannschaft.name}")
print(f"Tatsächliches Ergebnis: {spiel.heimtore}:{spiel.gasttore}")

print(f"Heimstatistik: {heim}")
print(f"Auswärtsstatistik: {gast}")

if heim is not None and gast is not None:
    print(f"Erwartete Heimtore: {(heim[0] + gast[1]) / 2:.3f}")
    print(f"Erwartete Auswärtstore: {(gast[0] + heim[1]) / 2:.3f}")

wahrscheinlichkeiten = service.berechnen(spiel, vergangene_spiele)

if wahrscheinlichkeiten is not None:
    for name, p in zip(("Heimsieg", "Unentschieden", "Auswärtssieg"), wahrscheinlichkeiten):
        print(f"{name}: {p:.2%}")
else:
    print("Nicht genügend statistische Daten")
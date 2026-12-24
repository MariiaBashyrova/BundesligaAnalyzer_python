from services.datenbank_service import DatenbankService

db = DatenbankService()

db._ausfuehren("""
    UPDATE spiele
    SET abgeschlossen = 1,
        heimtore = 0,
        gasttore = 2
    WHERE id = 72996
""")

print("Spiel 72996 wurde korrigiert.")
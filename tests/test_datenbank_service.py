import unittest
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import datetime

from services.datenbank_service import DatenbankService
from models.liga import Liga
from models.saison import Saison
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel


class TestDatenbankService(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.db = DatenbankService(str(Path(self.temp.name) / "test.db"))

        self.liga = Liga(1, "bl1", "1. Bundesliga")
        self.saison = Saison(2025)
        self.wettbewerb = Wettbewerb(1, self.liga, self.saison)

        self.bayern = Mannschaft(1, "FC Bayern München", "Bayern")
        self.dortmund = Mannschaft(2, "Borussia Dortmund", "BVB")

        self.mannschaften = [self.bayern, self.dortmund]

        self.spiel = Spiel(
            1, self.wettbewerb, self.bayern, self.dortmund,
            1, datetime(2025, 8, 23, 15, 30), 2, 1, True
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_initialisierung(self):
        self.assertEqual(self.db.ligen_laden(), [])
        self.assertEqual(self.db.saisons_laden(), [])

    def test_speichern_und_laden(self):
        self.db.wettbewerbsdaten_speichern(
            self.wettbewerb, self.mannschaften, [self.spiel]
        )

        self.assertEqual(self.db.ligen_laden(), [self.liga])
        self.assertEqual(self.db.saisons_laden(), [self.saison])
        self.assertEqual(self.db.wettbewerbe_laden(), [self.wettbewerb])
        self.assertEqual(self.db.wettbewerb_laden(self.liga, self.saison), self.wettbewerb)
        self.assertEqual(len(self.db.mannschaften_laden(self.wettbewerb)), 2)
        self.assertEqual(self.db.spiele_laden(self.wettbewerb), [self.spiel])
        self.assertEqual(self.db.spieltage_laden(self.wettbewerb), [1])
        self.assertTrue(self.db.wettbewerbsdaten_vorhanden(self.wettbewerb))

    def test_aktualisierung(self):
        self.db.wettbewerbsdaten_speichern(
            self.wettbewerb, self.mannschaften, [self.spiel]
        )

        self.spiel.heimtore = 3

        self.db.spiel_speichern(self.spiel)

        spiele = self.db.spiele_laden(self.wettbewerb)

        self.assertEqual(len(spiele), 1)
        self.assertEqual(spiele[0].heimtore, 3)

    def test_spieltag_filter(self):
        self.db.wettbewerbsdaten_speichern(
            self.wettbewerb, self.mannschaften, [self.spiel]
        )

        self.assertEqual(len(self.db.spiele_laden(self.wettbewerb, 1)), 1)
        self.assertEqual(len(self.db.spiele_laden(self.wettbewerb, 2)), 0)

    def test_keine_duplikate(self):
        for _ in range(2):
            self.db.wettbewerbsdaten_speichern(
                self.wettbewerb, self.mannschaften, [self.spiel]
            )

        self.assertEqual(len(self.db.spiele_laden(self.wettbewerb)), 1)
        self.assertEqual(len(self.db.mannschaften_laden(self.wettbewerb)), 2)

    def test_rollback(self):
        unbekannte_mannschaft = Mannschaft(99, "Test", "Test")
        self.spiel.gastmannschaft = unbekannte_mannschaft

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.wettbewerbsdaten_speichern(
                self.wettbewerb, self.mannschaften, [self.spiel]
            )

        self.assertEqual(self.db.ligen_laden(), [])
        self.assertEqual(self.db.saisons_laden(), [])
        self.assertEqual(self.db.wettbewerbe_laden(), [])
        self.assertFalse(self.db.wettbewerbsdaten_vorhanden(self.wettbewerb))


if __name__ == "__main__":
    unittest.main()
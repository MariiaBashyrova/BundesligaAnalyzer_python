import unittest
from datetime import datetime

from models.liga import Liga
from models.saison import Saison
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from services.tabellen_service import TabellenService


class TestTabellenService(unittest.TestCase):

    def setUp(self):
        self.service = TabellenService()
        self.wettbewerb = Wettbewerb(1, Liga(1, "bl1", "Bundesliga"), Saison(2025))

        self.a = Mannschaft(1, "Mannschaft A", "A")
        self.b = Mannschaft(2, "Mannschaft B", "B")
        self.c = Mannschaft(3, "Mannschaft C", "C")

        self.mannschaften = [self.a, self.b, self.c]

        self.spiele = [
            Spiel(1, self.wettbewerb, self.a, self.b, 1, datetime(2025, 8, 23), 2, 1, True),
            Spiel(2, self.wettbewerb, self.b, self.c, 2, datetime(2025, 8, 30), 1, 1, True),
            Spiel(3, self.wettbewerb, self.c, self.a, 3, datetime(2025, 9, 6), None, None, False)
        ]

    def _berechnen(self, spieltag):
        return self.service.berechnen(self.wettbewerb, spieltag, self.mannschaften, self.spiele)

    def test_alle_mannschaften(self):
        self.assertEqual(len(self._berechnen(1).eintraege), 3)

    def test_sieg_und_niederlage(self):
        tabelle = self._berechnen(1)
        a = tabelle.eintrag_finden(1)
        b = tabelle.eintrag_finden(2)

        self.assertEqual(a.siege, 1)
        self.assertEqual(a.punkte, 3)
        self.assertEqual(b.niederlagen, 1)
        self.assertEqual(b.punkte, 0)

    def test_unentschieden(self):
        tabelle = self._berechnen(2)
        self.assertEqual(tabelle.eintrag_finden(2).punkte, 1)
        self.assertEqual(tabelle.eintrag_finden(3).punkte, 1)

    def test_tordifferenz(self):
        tabelle = self._berechnen(2)
        self.assertEqual(tabelle.eintrag_finden(1).tordifferenz, 1)
        self.assertEqual(tabelle.eintrag_finden(2).tordifferenz, -1)

    def test_spieltag_filter(self):
        tabelle = self._berechnen(1)
        self.assertEqual(tabelle.eintrag_finden(3).anzahl_spiele, 0)

    def test_offene_spiele(self):
        tabelle = self._berechnen(3)
        self.assertEqual(tabelle.eintrag_finden(1).anzahl_spiele, 1)
        self.assertEqual(tabelle.eintrag_finden(3).anzahl_spiele, 1)

    def test_sortierung(self):
        tabelle = self._berechnen(2)
        self.assertEqual([e.mannschaft.id for e in tabelle.eintraege], [1, 3, 2])
        self.assertEqual([e.platz for e in tabelle.eintraege], [1, 2, 3])

    def test_tabelle_vor_saisonbeginn(self):
        tabelle = self._berechnen(0)
        self.assertTrue(all(e.punkte == 0 and e.anzahl_spiele == 0 for e in tabelle.eintraege))


if __name__ == "__main__":
    unittest.main()
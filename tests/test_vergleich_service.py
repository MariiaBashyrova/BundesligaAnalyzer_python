import unittest

from models.liga import Liga
from models.saison import Saison
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.tabelle import Tabelle
from models.tabelleneintrag import Tabelleneintrag
from services.vergleich_service import VergleichService


class TestVergleichService(unittest.TestCase):

    def setUp(self):
        self.service = VergleichService()
        self.wettbewerb = Wettbewerb(1, Liga(1, "bl1", "Bundesliga"), Saison(2025))

        self.a = Mannschaft(1, "Mannschaft A", "A")
        self.b = Mannschaft(2, "Mannschaft B", "B")
        self.c = Mannschaft(3, "Mannschaft C", "C")

        self.alt = Tabelle(self.wettbewerb, 10, [
            Tabelleneintrag(self.a, platz=1, siege=5),
            Tabelleneintrag(self.b, platz=2, siege=4),
            Tabelleneintrag(self.c, platz=3, siege=3)
        ])

        self.neu = Tabelle(self.wettbewerb, 14, [
            Tabelleneintrag(self.b, platz=1, siege=8),
            Tabelleneintrag(self.a, platz=2, siege=6),
            Tabelleneintrag(self.c, platz=3, siege=5)
        ])

    def test_anzahl_mannschaften(self):
        vergleich = self.service.vergleichen(self.alt, self.neu)
        self.assertEqual(len(vergleich), 3)

    def test_sortierung(self):
        vergleich = self.service.vergleichen(self.alt, self.neu)
        self.assertEqual([e.mannschaft.id for e in vergleich], [2, 1, 3])

    def test_platzverbesserung(self):
        vergleich = self.service.vergleichen(self.alt, self.neu)
        b = next(e for e in vergleich if e.mannschaft.id == 2)

        self.assertEqual(b.platz_alt, 2)
        self.assertEqual(b.platz_neu, 1)
        self.assertEqual(b.platzveraenderung, 1)

    def test_platzverschlechterung(self):
        vergleich = self.service.vergleichen(self.alt, self.neu)
        a = next(e for e in vergleich if e.mannschaft.id == 1)

        self.assertEqual(a.platzveraenderung, -1)

    def test_unveraenderter_platz(self):
        vergleich = self.service.vergleichen(self.alt, self.neu)
        c = next(e for e in vergleich if e.mannschaft.id == 3)

        self.assertEqual(c.platzveraenderung, 0)

    def test_punkteveraenderung(self):
        vergleich = self.service.vergleichen(self.alt, self.neu)
        b = next(e for e in vergleich if e.mannschaft.id == 2)

        self.assertEqual(b.punkte_alt, 12)
        self.assertEqual(b.punkte_neu, 24)
        self.assertEqual(b.punkteveraenderung, 12)

    def test_umgekehrter_vergleich(self):
        vergleich = self.service.vergleichen(self.neu, self.alt)
        b = next(e for e in vergleich if e.mannschaft.id == 2)

        self.assertEqual(b.platzveraenderung, -1)
        self.assertEqual(b.punkteveraenderung, -12)

    def test_identische_tabellen(self):
        vergleich = self.service.vergleichen(self.alt, self.alt)

        for e in vergleich:
            self.assertEqual(e.platzveraenderung, 0)
            self.assertEqual(e.punkteveraenderung, 0)

    def test_unterschiedliche_wettbewerbe(self):
        anderer_wettbewerb = Wettbewerb(2, self.wettbewerb.liga, Saison(2026))
        andere_tabelle = Tabelle(anderer_wettbewerb, 14, self.neu.eintraege)

        with self.assertRaises(ValueError):
            self.service.vergleichen(self.alt, andere_tabelle)

    def test_unterschiedliche_mannschaften(self):
        self.alt.eintraege.pop()

        with self.assertRaises(ValueError):
            self.service.vergleichen(self.alt, self.neu)


if __name__ == "__main__":
    unittest.main()
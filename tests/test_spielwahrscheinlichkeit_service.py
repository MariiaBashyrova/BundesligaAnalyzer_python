import unittest
from datetime import datetime, timedelta

from models.liga import Liga
from models.saison import Saison
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from services.spielwahrscheinlichkeit_service import SpielwahrscheinlichkeitService


class TestSpielwahrscheinlichkeitService(unittest.TestCase):

    def setUp(self):
        self.service = SpielwahrscheinlichkeitService()
        self.wettbewerb = Wettbewerb(1, Liga(1, "bl1", "Bundesliga"), Saison(2025))

        self.heim = Mannschaft(1, "Mannschaft A", "A")
        self.gast = Mannschaft(2, "Mannschaft B", "B")

        self.spiele = []
        datum = datetime(2025, 8, 1)

        for i in range(5):
            self.spiele.append(Spiel(
                i * 2 + 1, self.wettbewerb, self.heim, self.gast,
                i * 2 + 1, datum + timedelta(days=i * 14), 3, 0, True
            ))

            self.spiele.append(Spiel(
                i * 2 + 2, self.wettbewerb, self.gast, self.heim,
                i * 2 + 2, datum + timedelta(days=i * 14 + 7), 1, 2, True
            ))

        self.zielspiel = Spiel(
            11, self.wettbewerb, self.heim, self.gast,
            11, datum + timedelta(days=70)
        )

    def test_poisson(self):
        self.assertAlmostEqual(self.service._poisson(0, 0), 1.0)
        self.assertAlmostEqual(self.service._poisson(1, 0), 0.0)

    def test_heimstatistik(self):
        statistik = self.service._statistik_berechnen(1, self.spiele, True)
        self.assertEqual(statistik, (3.0, 0.0))

    def test_auswaertsstatistik(self):
        statistik = self.service._statistik_berechnen(1, self.spiele, False)
        self.assertEqual(statistik, (2.0, 1.0))

    def test_nicht_genug_spiele(self):
        self.assertIsNone(self.service.berechnen(self.zielspiel, self.spiele[:6]))

    def test_keine_spiele(self):
        self.assertIsNone(self.service.berechnen(self.zielspiel, []))

    def test_wahrscheinlichkeitssumme(self):
        prognose = self.service.berechnen(self.zielspiel, self.spiele)
        self.assertAlmostEqual(sum(prognose), 1.0)

    def test_wahrscheinlichkeitsgrenzen(self):
        prognose = self.service.berechnen(self.zielspiel, self.spiele)
        self.assertTrue(all(0 <= p <= 1 for p in prognose))

    def test_favorit(self):
        heim, remis, gast = self.service.berechnen(self.zielspiel, self.spiele)
        self.assertGreater(heim, remis)
        self.assertGreater(heim, gast)

    def test_zukuenftige_spiele_ignorieren(self):
        vorher = self.service.berechnen(self.zielspiel, self.spiele)

        self.spiele.append(Spiel(
            12, self.wettbewerb, self.heim, self.gast,
            12, self.zielspiel.spielbeginn + timedelta(days=7), 0, 10, True
        ))

        nachher = self.service.berechnen(self.zielspiel, self.spiele)

        self.assertEqual(vorher, nachher)

    def test_offene_spiele_ignorieren(self):
        vorher = self.service.berechnen(self.zielspiel, self.spiele)

        self.spiele.append(Spiel(
            13, self.wettbewerb, self.heim, self.gast,
            10, self.zielspiel.spielbeginn - timedelta(days=1)
        ))

        nachher = self.service.berechnen(self.zielspiel, self.spiele)

        self.assertEqual(vorher, nachher)


if __name__ == "__main__":
    unittest.main()
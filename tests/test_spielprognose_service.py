import unittest
from unittest.mock import patch
from datetime import datetime, timedelta

from models.liga import Liga
from models.saison import Saison
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from services.spielprognose_service import SpielprognoseService


class TestSpielprognoseService(unittest.TestCase):

    def setUp(self):
        self.liga = Liga(1, "bl1", "1. Bundesliga")
        self.saison = Saison(2025)
        self.wettbewerb = Wettbewerb(1, self.liga, self.saison)

        self.mannschaft_a = Mannschaft(1, "Mannschaft A", "A")
        self.mannschaft_b = Mannschaft(2, "Mannschaft B", "B")

        self.spiel = Spiel(
            id=1,
            wettbewerb=self.wettbewerb,
            heimmannschaft=self.mannschaft_a,
            gastmannschaft=self.mannschaft_b,
            spieltag=12,
            spielbeginn=datetime(2025, 11, 22, 15, 30)
        )

        self.service = SpielprognoseService()

    def test_spieltag_unter_minimum(self):
        self.spiel.spieltag = 10

        ergebnis = self.service.berechnen(10, [self.spiel])

        self.assertEqual(ergebnis, {})

    def test_keine_spiele(self):
        ergebnis = self.service.berechnen(12, [])

        self.assertEqual(ergebnis, {})

    def test_spieltag_nicht_vorhanden(self):
        ergebnis = self.service.berechnen(15, [self.spiel])

        self.assertEqual(ergebnis, {})

    def test_unbekannte_liga(self):
        self.liga.kuerzel = "unbekannt"

        ergebnis = self.service.berechnen(12, [self.spiel])

        self.assertEqual(ergebnis, {})

    def test_prognose_verfuegbar(self):
        with patch.object(self.service.modell_b, "berechnen",
                          return_value=(0.5, 0.3, 0.2)):

            ergebnis = self.service.berechnen(12, [self.spiel])

        self.assertEqual(ergebnis, {1: (0.5, 0.3, 0.2)})

    def test_prognose_nicht_verfuegbar(self):
        with patch.object(self.service.modell_b, "berechnen",
                          return_value=None):

            ergebnis = self.service.berechnen(12, [self.spiel])

        self.assertEqual(ergebnis, {})

    def test_summe_der_wahrscheinlichkeiten(self):
        with patch.object(self.service.modell_b, "berechnen",
                          return_value=(0.45, 0.25, 0.30)):

            ergebnis = self.service.berechnen(12, [self.spiel])

        self.assertAlmostEqual(sum(ergebnis[1]), 1.0)

    def test_historischer_stichtag(self):
        with patch.object(self.service.modell_b, "berechnen",
                          return_value=(0.5, 0.3, 0.2)) as mock:

            self.service.berechnen(12, [self.spiel])

            mock.assert_called_once_with(
                self.spiel, [self.spiel], self.spiel.spielbeginn
            )

    def test_zukuenftiger_stichtag(self):
        jetzt = datetime(2025, 11, 20, 12, 0)
        self.spiel.spielbeginn = jetzt + timedelta(days=2)

        with patch("services.spielprognose_service.datetime") as mock_datetime:
            mock_datetime.now.return_value = jetzt

            with patch.object(self.service.modell_b, "berechnen",
                              return_value=(0.5, 0.3, 0.2)) as mock:

                self.service.berechnen(12, [self.spiel])

                mock.assert_called_once_with(
                    self.spiel, [self.spiel], jetzt
                )

    def test_einheitliches_prognosemodell(self):
        for kuerzel in ("bl1", "bl2", "bl3"):
            with self.subTest(liga=kuerzel):
                self.liga.kuerzel = kuerzel

                with patch.object(self.service.modell_b, "berechnen",
                                  return_value=(0.5, 0.3, 0.2)) as mock_b, \
                     patch.object(self.service.modell_f1, "trainieren") as mock_training, \
                     patch.object(self.service.modell_f2, "historische_daten_laden") as mock_historie, \
                     patch.object(self.service.modell_f1, "berechnen") as mock_f1, \
                     patch.object(self.service.modell_f2, "berechnen") as mock_f2:

                    ergebnis = self.service.berechnen(12, [self.spiel])

                    self.assertEqual(ergebnis, {1: (0.5, 0.3, 0.2)})

                    mock_b.assert_called_once()
                    mock_training.assert_not_called()
                    mock_historie.assert_not_called()
                    mock_f1.assert_not_called()
                    mock_f2.assert_not_called()


if __name__ == "__main__":
    unittest.main()
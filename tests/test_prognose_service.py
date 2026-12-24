import unittest
from datetime import datetime
from unittest.mock import Mock

from models.liga import Liga
from models.saison import Saison
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from services.prognose_service import PrognoseService


class TestPrognoseService(unittest.TestCase):

    def setUp(self):
        self.service = PrognoseService()
        self.wettbewerb = Wettbewerb(1, Liga(1, "bl1", "Bundesliga"), Saison(2025))
        self.stichtag = datetime(2025, 8, 14)

        self.a = Mannschaft(1, "Mannschaft A", "A")
        self.b = Mannschaft(2, "Mannschaft B", "B")
        self.c = Mannschaft(3, "Mannschaft C", "C")

        self.mannschaften = [self.a, self.b, self.c]

        self.spiele = [
            Spiel(1, self.wettbewerb, self.a, self.b, 1,
                  datetime(2025, 8, 1), 2, 0, True),
            Spiel(2, self.wettbewerb, self.b, self.c, 2,
                  datetime(2025, 8, 8), 1, 1, True),
            Spiel(3, self.wettbewerb, self.c, self.a, 3,
                  datetime(2025, 8, 15))
        ]

    def _berechnen(self, spieltag=3):
        return self.service.berechnen(
            self.wettbewerb, spieltag, self.mannschaften,
            self.spiele, self.stichtag
        )

    def _statistik_mocken(self):
        self.service._statistik_verfuegbar = Mock(return_value=True)
        self.service.wahrscheinlichkeit_service.berechnen = Mock(
            return_value=(0.2, 0.3, 0.5)
        )

    def _statistikspiele_erstellen(self, anzahl=5):
        spiele = []

        for i in range(anzahl):
            for heim, gast in (
                (self.a, self.b),
                (self.b, self.c),
                (self.c, self.a)
            ):
                spiele.append(
                    Spiel(
                        len(spiele) + 100,
                        self.wettbewerb, heim, gast, i + 1,
                        datetime(2025, 8, i + 1),
                        1, 0, True
                    )
                )

        return spiele

    def test_abgeschlossener_spieltag(self):
        tabelle = self._berechnen(2)

        for e in tabelle.eintraege:
            self.assertEqual(e.min_punkte, e.punkte)
            self.assertEqual(e.max_punkte, e.punkte)
            self.assertEqual(e.bester_platz, e.platz)
            self.assertEqual(e.schlechtester_platz, e.platz)
            self.assertEqual(e.platzwahrscheinlichkeiten, {})

    def test_offene_spiele(self):
        tabelle = self._berechnen()

        self.assertEqual(tabelle.eintrag_finden(1).offene_spiele, 1)
        self.assertEqual(tabelle.eintrag_finden(2).offene_spiele, 0)
        self.assertEqual(tabelle.eintrag_finden(3).offene_spiele, 1)

    def test_punktebereich(self):
        tabelle = self._berechnen()
        a = tabelle.eintrag_finden(1)

        self.assertEqual(a.min_punkte, 3)
        self.assertEqual(a.max_punkte, 6)

    def test_simulationsprognose(self):
        tabelle = self._berechnen()
        a = tabelle.eintrag_finden(1)

        self.assertEqual(a.bester_platz, 1)
        self.assertEqual(a.schlechtester_platz, 2)

    def test_bereichsprognose(self):
        self.service.MAX_SIMULATIONSSPIELE = 0
        tabelle = self._berechnen()
        a = tabelle.eintrag_finden(1)

        self.assertEqual(a.bester_platz, 1)
        self.assertEqual(a.schlechtester_platz, 2)

        for e in tabelle.eintraege:
            self.assertEqual(e.platzwahrscheinlichkeiten, {})

    def test_nicht_genug_statistik(self):
        self.service.wahrscheinlichkeit_service.berechnen = Mock(
            return_value=(0.2, 0.3, 0.5)
        )

        tabelle = self._berechnen()

        for e in tabelle.eintraege:
            self.assertIsNone(e.wahrscheinlichster_platz)
            self.assertIsNone(e.wahrscheinlichkeit)
            self.assertEqual(e.platzwahrscheinlichkeiten, {})

        self.service.wahrscheinlichkeit_service.berechnen.assert_not_called()

    def test_wahrscheinlichkeitssumme(self):
        self._statistik_mocken()
        tabelle = self._berechnen()

        for e in tabelle.eintraege:
            self.assertAlmostEqual(
                sum(e.platzwahrscheinlichkeiten.values()), 1.0
            )

    def test_wahrscheinlichster_platz(self):
        self._statistik_mocken()
        tabelle = self._berechnen()
        a = tabelle.eintrag_finden(1)

        self.assertEqual(a.wahrscheinlichster_platz, 1)
        self.assertAlmostEqual(a.wahrscheinlichkeit, 0.8)

    def test_wahrscheinlichkeiten_im_platzbereich(self):
        self._statistik_mocken()
        tabelle = self._berechnen()

        for e in tabelle.eintraege:
            self.assertTrue(e.platzwahrscheinlichkeiten)

            for platz in e.platzwahrscheinlichkeiten:
                self.assertTrue(
                    e.bester_platz <= platz <= e.schlechtester_platz
                )

    def test_simulation_genauer_als_bereich(self):
        simulation = self._berechnen()

        self.service.MAX_SIMULATIONSSPIELE = 0
        bereich = self._berechnen()

        for e in simulation.eintraege:
            vergleich = bereich.eintrag_finden(e.mannschaft.id)

            self.assertGreaterEqual(e.bester_platz, vergleich.bester_platz)
            self.assertLessEqual(e.schlechtester_platz, vergleich.schlechtester_platz)

    def test_statistik_verfuegbar(self):
        spiele = self._statistikspiele_erstellen(5)
        eintraege = self._berechnen().eintraege

        self.assertTrue(
            self.service._statistik_verfuegbar(
                eintraege, spiele, self.stichtag
            )
        )

    def test_statistik_zu_wenig_spiele(self):
        spiele = self._statistikspiele_erstellen(4)
        eintraege = self._berechnen().eintraege

        self.assertFalse(
            self.service._statistik_verfuegbar(
                eintraege, spiele, self.stichtag
            )
        )

    def test_statistik_unvollstaendige_heim_auswaerts_spiele(self):
        spiele = self._statistikspiele_erstellen(5)
        spiele.pop()

        eintraege = self._berechnen().eintraege

        self.assertFalse(
            self.service._statistik_verfuegbar(
                eintraege, spiele, self.stichtag
            )
        )

    def test_statistik_stichtag(self):
        spiele = self._statistikspiele_erstellen(5)
        eintraege = self._berechnen().eintraege

        self.assertFalse(
            self.service._statistik_verfuegbar(
                eintraege, spiele, datetime(2025, 8, 5)
            )
        )

    def test_stichtag_weitergabe(self):
        self._statistik_mocken()
        self._berechnen()

        self.service.wahrscheinlichkeit_service.berechnen.assert_called_once_with(
            self.spiele[2], self.spiele, self.stichtag
        )

    def test_spiele_nach_stichtag(self):
        self.stichtag = datetime(2025, 8, 5)
        tabelle = self._berechnen(2)

        b = tabelle.eintrag_finden(2)

        self.assertEqual(b.punkte, 0)
        self.assertEqual(b.offene_spiele, 1)

    def test_prognostizierte_plaetze_eindeutig(self):
        self._statistik_mocken()
        tabelle = self._berechnen()

        plaetze = [e.prognostizierter_platz for e in tabelle.eintraege]

        self.assertEqual(sorted(plaetze), [1, 2, 3])

    def test_simulationsgrenze(self):
        self.assertEqual(self.service.MAX_SIMULATIONSSPIELE, 10)

        self.service._simulationsprognose = Mock()
        self.service._bereichsprognose = Mock()

        for anzahl in (10, 11):
            with self.subTest(anzahl=anzahl):

                self.service._simulationsprognose.reset_mock()
                self.service._bereichsprognose.reset_mock()

                self.spiele = [
                    Spiel(
                        i + 100, self.wettbewerb, self.a, self.b,
                        i + 1, datetime(2025, 9, 1)
                    )
                    for i in range(anzahl)
                ]

                self._berechnen(anzahl)

                if anzahl == 10:
                    self.service._simulationsprognose.assert_called_once()
                    self.service._bereichsprognose.assert_not_called()
                else:
                    self.service._simulationsprognose.assert_not_called()
                    self.service._bereichsprognose.assert_called_once()

    def test_rueckblick_stichtag(self):
        self._statistik_mocken()

        self.spiele[2].heimtore = 1
        self.spiele[2].gasttore = 0
        self.spiele[2].abgeschlossen = True

        tabelle = self.service.rueckblick_berechnen(
            self.wettbewerb, 3, self.mannschaften, self.spiele
        )

        self.service.wahrscheinlichkeit_service.berechnen.assert_called_once_with(
            self.spiele[2], self.spiele, datetime(2025, 8, 15)
        )

        self.assertEqual(tabelle.eintrag_finden(3).punkte, 4)
        self.assertEqual(tabelle.eintrag_finden(1).punkte, 3)


if __name__ == "__main__":
    unittest.main()
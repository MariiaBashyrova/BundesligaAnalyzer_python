from models.tabelle import Tabelle
from models.vergleichseintrag import Vergleichseintrag


class VergleichService:

    def vergleichen(self, tabelle_alt: Tabelle, tabelle_neu: Tabelle) -> list[Vergleichseintrag]:

        if tabelle_alt.wettbewerb.id != tabelle_neu.wettbewerb.id:
            raise ValueError("Die Tabellen gehören zu unterschiedlichen Wettbewerben.")

        alte_eintraege = {e.mannschaft.id: e for e in tabelle_alt.eintraege}
        vergleich = []

        for neu in tabelle_neu.eintraege:
            alt = alte_eintraege.get(neu.mannschaft.id)

            if alt is None:
                raise ValueError("Die Mannschaften der Tabellen stimmen nicht überein.")

            vergleich.append(Vergleichseintrag(
                mannschaft=neu.mannschaft,
                platz_alt=alt.platz,
                platz_neu=neu.platz,
                punkte_alt=alt.punkte,
                punkte_neu=neu.punkte
            ))

        return sorted(vergleich, key=lambda e: e.platz_neu)
from models.wettbewerb import Wettbewerb
from models.mannschaft import Mannschaft
from models.spiel import Spiel
from models.tabelle import Tabelle
from models.tabelleneintrag import Tabelleneintrag


class TabellenService:

    def berechnen(self, wettbewerb: Wettbewerb, spieltag: int,
                  mannschaften: list[Mannschaft], spiele: list[Spiel]) -> Tabelle:

        eintraege = {m.id: Tabelleneintrag(m) for m in mannschaften}

        for spiel in spiele:
            if spiel.spieltag <= spieltag and spiel.abgeschlossen:
                eintraege[spiel.heimmannschaft.id].spiel_beruecksichtigen(spiel)
                eintraege[spiel.gastmannschaft.id].spiel_beruecksichtigen(spiel)

        tabelle = Tabelle(wettbewerb, spieltag, list(eintraege.values()))
        tabelle.sortieren()

        return tabelle
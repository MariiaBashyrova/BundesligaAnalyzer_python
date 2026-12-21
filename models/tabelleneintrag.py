from dataclasses import dataclass
from .mannschaft import Mannschaft
from .spiel import Spiel

@dataclass
class Tabelleneintrag:
    mannschaft: Mannschaft
    platz: int = 0
    siege: int = 0
    unentschieden: int = 0
    niederlagen: int = 0
    tore: int = 0
    gegentore: int = 0

    @property
    def anzahl_spiele(self) -> int:
        return self.siege + self.unentschieden + self.niederlagen

    @property
    def tordifferenz(self) -> int:
        return self.tore - self.gegentore

    @property
    def punkte(self) -> int:
        return self.siege * 3 + self.unentschieden

    def spiel_beruecksichtigen(self, spiel: Spiel) -> None:
        if not spiel.abgeschlossen or spiel.heimtore is None or spiel.gasttore is None:
            return
        if self.mannschaft.id == spiel.heimmannschaft.id:
            tore, gegentore = spiel.heimtore, spiel.gasttore
        elif self.mannschaft.id == spiel.gastmannschaft.id:
            tore, gegentore = spiel.gasttore, spiel.heimtore
        else:
            return
        self.tore += tore
        self.gegentore += gegentore
        if tore > gegentore:
            self.siege += 1
        elif tore == gegentore:
            self.unentschieden += 1
        else:
            self.niederlagen += 1

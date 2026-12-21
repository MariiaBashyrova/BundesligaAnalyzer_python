from dataclasses import dataclass
from .tabelleneintrag import Tabelleneintrag

@dataclass
class Prognoseeintrag(Tabelleneintrag):
    offene_spiele: int = 0
    bester_platz: int | None = None
    schlechtester_platz: int | None = None

    @property
    def min_punkte(self) -> int:
        return self.punkte

    @property
    def max_punkte(self) -> int:
        return self.punkte + self.offene_spiele * 3

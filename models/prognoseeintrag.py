from dataclasses import dataclass, field
from .tabelleneintrag import Tabelleneintrag

@dataclass
class Prognoseeintrag(Tabelleneintrag):
    offene_spiele: int = 0
    bester_platz: int | None = None
    schlechtester_platz: int | None = None
    platzwahrscheinlichkeiten: dict[int, float] = field(default_factory=dict)
    prognostizierter_platz: int | None = None

    @property
    def min_punkte(self) -> int:
        return self.punkte

    @property
    def max_punkte(self) -> int:
        return self.punkte + self.offene_spiele * 3

    @property
    def wahrscheinlichster_platz(self) -> int | None:
        if not self.platzwahrscheinlichkeiten:
            return None

        return max(self.platzwahrscheinlichkeiten,
                key=self.platzwahrscheinlichkeiten.get)

    @property
    def wahrscheinlichkeit(self) -> float | None:
        if not self.platzwahrscheinlichkeiten:
            return None

        return max(self.platzwahrscheinlichkeiten.values())
    @property
    def prognosewahrscheinlichkeit(self) -> float | None:
        return self.platzwahrscheinlichkeiten.get(self.prognostizierter_platz)
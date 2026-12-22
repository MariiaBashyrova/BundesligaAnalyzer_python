from dataclasses import dataclass
from models.mannschaft import Mannschaft


@dataclass
class Vergleichseintrag:
    mannschaft: Mannschaft
    platz_alt: int
    platz_neu: int
    punkte_alt: int
    punkte_neu: int

    @property
    def platzveraenderung(self) -> int:
        return self.platz_alt - self.platz_neu

    @property
    def punkteveraenderung(self) -> int:
        return self.punkte_neu - self.punkte_alt
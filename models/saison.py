from dataclasses import dataclass

@dataclass
class Saison:
    jahr: int

    @property
    def bezeichnung(self) -> str:
        return f"{self.jahr}/{self.jahr + 1}"

from dataclasses import dataclass, field
from .wettbewerb import Wettbewerb
from .tabelleneintrag import Tabelleneintrag

@dataclass
class Tabelle:
    wettbewerb: Wettbewerb
    spieltag: int
    eintraege: list[Tabelleneintrag] = field(default_factory=list)

    def sortieren(self) -> None:
        self.eintraege.sort(key=lambda e: (-e.punkte, -e.tordifferenz, -e.tore, e.mannschaft.id))
        for platz, eintrag in enumerate(self.eintraege, start=1):
            eintrag.platz = platz

    def eintrag_finden(self, mannschaft_id: int) -> Tabelleneintrag | None:
        return next((e for e in self.eintraege if e.mannschaft.id == mannschaft_id), None)

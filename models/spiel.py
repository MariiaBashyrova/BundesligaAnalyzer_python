from dataclasses import dataclass
from datetime import datetime
from .wettbewerb import Wettbewerb
from .mannschaft import Mannschaft

@dataclass
class Spiel:
    id: int
    wettbewerb: Wettbewerb
    heimmannschaft: Mannschaft
    gastmannschaft: Mannschaft
    spieltag: int
    spielbeginn: datetime
    heimtore: int | None = None
    gasttore: int | None = None
    abgeschlossen: bool = False

    def ist_unentschieden(self) -> bool:
        return self.abgeschlossen and self.heimtore is not None and self.gasttore is not None and self.heimtore == self.gasttore

    def ermittle_sieger(self) -> Mannschaft | None:
        if not self.abgeschlossen or self.heimtore is None or self.gasttore is None or self.ist_unentschieden():
            return None
        return self.heimmannschaft if self.heimtore > self.gasttore else self.gastmannschaft

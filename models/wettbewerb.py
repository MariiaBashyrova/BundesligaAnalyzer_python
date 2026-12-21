from dataclasses import dataclass
from .liga import Liga
from .saison import Saison

@dataclass
class Wettbewerb:
    id: int
    liga: Liga
    saison: Saison

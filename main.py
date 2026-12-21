from models.liga import Liga
from models.saison import Saison

liga = Liga(1, "bl1", "1. Bundesliga")
saison = Saison(2025)

print(liga)
print(saison.bezeichnung)

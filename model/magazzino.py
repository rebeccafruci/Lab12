from dataclasses import dataclass
@dataclass
class Magazzino:
    id: int
    nome: str
    citta: str
    superficie: float
    capienza: int
    attivo: bool

    def __eq__(self, other):
        return isinstance(other, Magazzino) and self.id == other.id

    def __hash__(self):
        return hash(self.id)

    def __str__(self):
        return f"{self.nome} ({self.citta})"

    def __repr__(self):
        return f"{self.nome} ({self.citta})"
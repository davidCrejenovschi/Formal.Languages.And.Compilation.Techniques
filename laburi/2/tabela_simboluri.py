FARA_POZITIE = 0
RADACINA = 1


class Nod:
    def __init__(self, simbol):
        self.simbol = simbol
        self.stanga = FARA_POZITIE
        self.dreapta = FARA_POZITIE


class ArboreBinarCautare:
    def __init__(self):
        self.noduri = []

    def nod(self, pozitie):
        return self.noduri[pozitie - 1]

    def simbol(self, pozitie):
        return self.nod(pozitie).simbol

    def creeaza_nod(self, simbol):
        self.noduri.append(Nod(simbol))
        return len(self.noduri)

    def adauga(self, simbol):
        if not self.noduri:
            return self.creeaza_nod(simbol)
        pozitie = RADACINA
        while True:
            nod = self.nod(pozitie)
            if simbol == nod.simbol:
                return pozitie
            if simbol < nod.simbol and nod.stanga == FARA_POZITIE:
                nod.stanga = self.creeaza_nod(simbol)
            elif simbol > nod.simbol and nod.dreapta == FARA_POZITIE:
                nod.dreapta = self.creeaza_nod(simbol)
            pozitie = nod.stanga if simbol < nod.simbol else nod.dreapta

    def in_ordine(self, pozitie=RADACINA):
        if not self.noduri or pozitie == FARA_POZITIE:
            return []
        nod = self.nod(pozitie)
        return [*self.in_ordine(nod.stanga), nod.simbol, *self.in_ordine(nod.dreapta)]

    def linii(self):
        return [f"{n.simbol:<10} {n.stanga:>3} {n.dreapta:>3}" for n in self.noduri]

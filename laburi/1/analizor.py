import sys
from pathlib import Path

from lexer import CODURI, TOTI_ATOMII, AnalizorLexical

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


class AnalizorComplet(AnalizorLexical):
    def __init__(self, text):
        super().__init__(text)
        self.ts_id = ArboreBinarCautare()
        self.ts_const = ArboreBinarCautare()
        self.fip = []

    def adauga_atom(self, atom, tip, cod):
        if cod == CODURI["ID"]:
            pozitie = self.ts_id.adauga(atom)
        elif cod == CODURI["CONST"]:
            pozitie = self.ts_const.adauga(atom)
        else:
            pozitie = FARA_POZITIE
        self.fip.append((cod, pozitie))
        super().adauga_atom(atom, tip, cod)

    def atom_din_fip(self, cod, pozitie):
        if cod == CODURI["ID"]:
            return self.ts_id.simbol(pozitie)
        if cod == CODURI["CONST"]:
            return self.ts_const.simbol(pozitie)
        return TOTI_ATOMII[cod]


def linii_fip(fip):
    return [f"{cod:>3} {pozitie:>3}" for cod, pozitie in fip]


def scrie_linii(cale, linii):
    Path(cale).write_text("".join(f"{linie}\n" for linie in linii), encoding="utf-8")


def sectiune_ts(titlu, ts):
    linii = [titlu, f"{'Linie':>5}  {'Simbol':<10} {'St':>3} {'Dr':>3}"]
    linii += [f"{nr:>5}  {linie}" for nr, linie in enumerate(ts.linii(), start=1)]
    linii.append(f"In ordine lexicografica: {', '.join(ts.in_ordine())}")
    return linii


def raport(analizor, erori):
    linii = ["FIP", f"{'Linie':>5}  {'Cod':>3} {'Poz':>3}  Atom"]
    for nr, (cod, pozitie) in enumerate(analizor.fip, start=1):
        atom = analizor.atom_din_fip(cod, pozitie)
        linii.append(f"{nr:>5}  {cod:>3} {pozitie:>3}  {atom}")
    linii.append("")
    linii += sectiune_ts("TS identificatori", analizor.ts_id)
    linii.append("")
    linii += sectiune_ts("TS constante", analizor.ts_const)
    linii.append("")
    if erori:
        linii.append(f"Erori lexicale: {len(erori)}")
        linii += [
            f"  Eroare lexicala la linia {linie}, coloana {col}: {mesaj}"
            for linie, col, mesaj in erori
        ]
    else:
        linii.append("Programul este corect din punct de vedere lexical.")
    return "\n".join(linii)


def main():
    if len(sys.argv) != 2:
        print("Utilizare: python analizor.py program.cpp")
        sys.exit(1)

    sursa = Path(sys.argv[1])
    analizor = AnalizorComplet(sursa.read_text(encoding="utf-8"))
    _, erori = analizor.analizeaza()

    fisier_fip = sursa.with_name(sursa.stem + "_fip.txt")
    fisier_ts_id = sursa.with_name(sursa.stem + "_ts_id.txt")
    fisier_ts_const = sursa.with_name(sursa.stem + "_ts_const.txt")
    scrie_linii(fisier_fip, linii_fip(analizor.fip))
    scrie_linii(fisier_ts_id, analizor.ts_id.linii())
    scrie_linii(fisier_ts_const, analizor.ts_const.linii())

    print(raport(analizor, erori))
    print(f"\nFisiere scrise: {fisier_fip}, {fisier_ts_id}, {fisier_ts_const}")


if __name__ == "__main__":
    main()

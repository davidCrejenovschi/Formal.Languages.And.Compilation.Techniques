import sys
from pathlib import Path

from automat_finit import AutomatFinit, EroareAutomat
from tabela_simboluri import FARA_POZITIE, ArboreBinarCautare

DIRECTOR_AUTOMATE = Path(__file__).parent / "automate"

CUVINTE_REZERVATE = ("include", "iostream", "using", "namespace", "std", "int", "double","struct", "main", "return", "if", "else", "while", "cin", "cout", "endl",)
OPERATORI = ("+", "-", "*", "/", "%", "=", "==", "!=", "<", "<=", ">", ">=", "<<", ">>", ".")
SEPARATORI = ("(", ")", "{", "}", ";", ",", "#")
SIMBOLURI = (*OPERATORI, *SEPARATORI)
SPATII = (" ", "\t", "\r", "\n")
LUNGIME_MAX_ID = 8

TOTI_ATOMII = ("ID", "CONST", *CUVINTE_REZERVATE, *SIMBOLURI)
CODURI = {atom: cod for cod, atom in enumerate(TOTI_ATOMII)}

def este_continuare_constanta(c):
    return "a" <= c <= "z" or "A" <= c <= "Z" or "0" <= c <= "9" or c in "_.'"

class AnalizorLexical:

    def __init__(self, text, af_identificator, af_intreg, af_real):
        self.text = text
        self.af_identificator = af_identificator
        self.af_intreg = af_intreg
        self.af_real = af_real
        self.i = 0
        self.linie = 1
        self.inceput_linie = 0
        self.fip = []
        self.ts_id = ArboreBinarCautare()
        self.ts_const = ArboreBinarCautare()
        self.erori = []

    def analizeaza(self):
        while self.i < len(self.text):
            c = self.text[self.i]
            if c in SPATII:
                self.sari_spatiu(c)
            elif not (self.citeste_identificator() or self.citeste_constanta() or self.citeste_simbol()):
                self.adauga_eroare(f"caracter invalid: '{c}'", 1)
        return self.erori

    def lungime_acceptata(self, automat):
        return automat.lungime_prefix_acceptat(self.text, self.i) or 0

    def sari_spatiu(self, c):
        self.i += 1
        if c == "\n":
            self.linie += 1
            self.inceput_linie = self.i

    def citeste_identificator(self):
        lungime = self.lungime_acceptata(self.af_identificator)
        if not lungime:
            return False
        cuvant = self.text[self.i:self.i + lungime]
        if cuvant in CUVINTE_REZERVATE:
            self.adauga_atom(cuvant, CODURI[cuvant])
        elif lungime > LUNGIME_MAX_ID:
            detalii = f"{lungime} > {LUNGIME_MAX_ID} caractere"
            self.adauga_eroare(f"identificator prea lung ({detalii}): '{cuvant}'", lungime)
        else:
            self.adauga_atom(cuvant, CODURI["ID"])
        return True

    def citeste_constanta(self):
        lungime_intreg = self.lungime_acceptata(self.af_intreg)
        lungime_real = self.lungime_acceptata(self.af_real)
        lungime = max(lungime_intreg, lungime_real)
        if not lungime:
            return False

        sfarsit = self.i + lungime
        urmator = self.text[sfarsit:sfarsit + 1]
        if not urmator or not este_continuare_constanta(urmator):
            self.adauga_atom(self.text[self.i:sfarsit], CODURI["CONST"])
            return True

        capat = sfarsit
        while capat < len(self.text) and este_continuare_constanta(self.text[capat]):
            capat += 1
        gresit = self.text[self.i:capat]
        este_intreaga = lungime_intreg > lungime_real
        tip = "constanta reala invalida" if urmator == "." and este_intreaga else "constanta invalida"
        self.adauga_eroare(f"{tip}: '{gresit}'", len(gresit))
        return True

    def citeste_simbol(self):
        for lungime in (2, 1):
            simbol = self.text[self.i:self.i + lungime]
            if len(simbol) == lungime and simbol in SIMBOLURI:
                self.adauga_atom(simbol, CODURI[simbol])
                return True
        return False

    def adauga_atom(self, atom, cod):
        if cod == CODURI["ID"]:
            pozitie = self.ts_id.adauga(atom)
        elif cod == CODURI["CONST"]:
            pozitie = self.ts_const.adauga(atom)
        else:
            pozitie = FARA_POZITIE
        self.fip.append((cod, pozitie))
        self.i += len(atom)

    def adauga_eroare(self, mesaj, lungime):
        coloana = self.i - self.inceput_linie + 1
        self.erori.append((self.linie, coloana, mesaj))
        self.i += lungime

    def atom_din_fip(self, cod, pozitie):
        if cod == CODURI["ID"]:
            return self.ts_id.simbol(pozitie)
        if cod == CODURI["CONST"]:
            return self.ts_const.simbol(pozitie)
        return TOTI_ATOMII[cod]

def incarca_automate():
    return (
        AutomatFinit.din_fisier(DIRECTOR_AUTOMATE / "identificatori.af"),
        AutomatFinit.din_fisier(DIRECTOR_AUTOMATE / "constante_intregi.af"),
        AutomatFinit.din_fisier(DIRECTOR_AUTOMATE / "constante_reale.af"),
    )


def linii_fip(fip):
    return [f"{cod:>3} {pozitie:>3}" for cod, pozitie in fip]

def scrie_linii(cale, linii):
    Path(cale).write_text("".join(f"{linie}\n" for linie in linii), encoding="utf-8")

def sectiune_ts(titlu, ts):
    linii = [titlu, f"{'Linie':>5}  {'Simbol':<10} {'St':>3} {'Dr':>3}"]
    linii += [f"{nr:>5}  {linie}" for nr, linie in enumerate(ts.linii(), start=1)]
    linii.append(f"In ordine lexicografica: {', '.join(ts.in_ordine())}")
    return linii

def raport(analizor):
    linii = ["FIP", f"{'Linie':>5}  {'Cod':>3} {'Poz':>3}  Atom"]
    for nr, (cod, pozitie) in enumerate(analizor.fip, start=1):
        linii.append(f"{nr:>5}  {cod:>3} {pozitie:>3}  {analizor.atom_din_fip(cod, pozitie)}")
    linii.append("")
    linii += sectiune_ts("TS identificatori", analizor.ts_id)
    linii.append("")
    linii += sectiune_ts("TS constante", analizor.ts_const)
    linii.append("")
    if analizor.erori:
        linii.append(f"Erori lexicale: {len(analizor.erori)}")
        linii += [
            f"  Eroare lexicala la linia {linie}, coloana {col}: {mesaj}"
            for linie, col, mesaj in analizor.erori
        ]
    else:
        linii.append("Programul este corect din punct de vedere lexical.")
    return "\n".join(linii)

def main():
    if len(sys.argv) != 2:
        print("Utilizare: python analizor.py program.cpp")
        sys.exit(1)

    try:
        automate = incarca_automate()
    except EroareAutomat as eroare:
        print(f"Eroare la citirea automatelor: {eroare}")
        sys.exit(1)

    sursa = Path(sys.argv[1])
    analizor = AnalizorLexical(sursa.read_text(encoding="utf-8"), *automate)
    analizor.analizeaza()

    fisier_fip = sursa.with_name(sursa.stem + "_fip.txt")
    fisier_ts_id = sursa.with_name(sursa.stem + "_ts_id.txt")
    fisier_ts_const = sursa.with_name(sursa.stem + "_ts_const.txt")
    scrie_linii(fisier_fip, linii_fip(analizor.fip))
    scrie_linii(fisier_ts_id, analizor.ts_id.linii())
    scrie_linii(fisier_ts_const, analizor.ts_const.linii())

    print(raport(analizor))
    print(f"\nFisiere scrise: {fisier_fip}, {fisier_ts_id}, {fisier_ts_const}")

if __name__ == "__main__":
    main()

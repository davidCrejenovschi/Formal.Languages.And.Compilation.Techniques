import sys
from pathlib import Path

CUVINTE_REZERVATE = ("include", "iostream", "using", "namespace", "std", "int", "double", "struct", "main", "return", "if", "else", "while", "cin", "cout", "endl",)
OPERATORI = ("+", "-", "*", "/", "%", "=", "==", "!=","<", "<=", ">", ">=", "<<", ">>", ".",)
SEPARATORI = ("(", ")", "{", "}", ";", ",", "#")
SPATII = (" ", "\t", "\r", "\n")
LUNGIME_MAX_ID = 8
TOTI_ATOMII = ("ID", "CONST", *CUVINTE_REZERVATE, *OPERATORI, *SEPARATORI)
CODURI = {atom: cod for cod, atom in enumerate(TOTI_ATOMII)}


def este_litera(c):
    return "a" <= c <= "z" or "A" <= c <= "Z" or c == "_"


def este_cifra(c):
    return "0" <= c <= "9"


def este_alfanumeric(c):
    return este_litera(c) or este_cifra(c)


def avanseaza(text, i, conditie):
    while i < len(text) and conditie(text[i]):
        i += 1
    return i


def recunoaste_identificator(text, i):
    if i >= len(text) or not este_litera(text[i]):
        return i
    return avanseaza(text, i + 1, este_alfanumeric)


def recunoaste_constanta(text, i):
    if i >= len(text) or not este_cifra(text[i]):
        return i
    j = i + 1 if text[i] == "0" else avanseaza(text, i, este_cifra)
    if j + 1 < len(text) and text[j] == "." and este_cifra(text[j + 1]):
        j = avanseaza(text, j + 1, este_cifra)
    return j


class AnalizorLexical:
    def __init__(self, text):
        self.text = text
        self.i = 0
        self.linie = 1
        self.inceput_linie = 0
        self.coloana = 1
        self.atomi = []
        self.erori = []

    def caracterul_de_la(self, poz):
        return self.text[poz] if poz < len(self.text) else ""

    def adauga_atom(self, atom, tip, cod):
        self.atomi.append((self.linie, self.coloana, atom, tip, cod))
        self.i += len(atom)

    def adauga_eroare(self, mesaj, lungime):
        self.erori.append((self.linie, self.coloana, mesaj))
        self.i += lungime

    def analizeaza(self):
        while self.i < len(self.text):
            self.coloana = self.i - self.inceput_linie + 1
            c = self.text[self.i]
            if c in SPATII:
                self.sari_spatiu(c)
            elif este_litera(c):
                self.citeste_cuvant()
            elif este_cifra(c):
                self.citeste_constanta()
            else:
                self.citeste_simbol(c)
        return self.atomi, self.erori

    def sari_spatiu(self, c):
        self.i += 1
        if c == "\n":
            self.linie += 1
            self.inceput_linie = self.i

    def citeste_cuvant(self):
        sfarsit = recunoaste_identificator(self.text, self.i)
        cuvant = self.text[self.i:sfarsit]
        if cuvant in CUVINTE_REZERVATE:
            self.adauga_atom(cuvant, "cuvant rezervat", CODURI[cuvant])
        elif len(cuvant) > LUNGIME_MAX_ID:
            detalii = f"{len(cuvant)} > {LUNGIME_MAX_ID} caractere"
            mesaj = f"identificator prea lung ({detalii}): '{cuvant}'"
            self.adauga_eroare(mesaj, len(cuvant))
        else:
            self.adauga_atom(cuvant, "identificator", CODURI["ID"])

    def citeste_constanta(self):
        sfarsit = recunoaste_constanta(self.text, self.i)
        constanta = self.text[self.i:sfarsit]
        urmator = self.caracterul_de_la(sfarsit)
        if este_alfanumeric(urmator):
            capat = avanseaza(self.text, sfarsit, este_alfanumeric)
            gresit = self.text[self.i:capat]
            self.adauga_eroare(f"constanta invalida: '{gresit}'", len(gresit))
        elif urmator == "." and constanta.isdigit():
            gresit = constanta + "."
            self.adauga_eroare(f"constanta reala invalida: '{gresit}'", len(gresit))
        else:
            self.adauga_atom(constanta, "constanta", CODURI["CONST"])

    def citeste_simbol(self, c):
        doua = self.text[self.i:self.i + 2]
        if len(doua) == 2 and doua in OPERATORI:
            self.adauga_atom(doua, "operator", CODURI[doua])
        elif c in OPERATORI:
            self.adauga_atom(c, "operator", CODURI[c])
        elif c in SEPARATORI:
            self.adauga_atom(c, "separator", CODURI[c])
        else:
            self.adauga_eroare(f"caracter invalid: '{c}'", 1)


def formateaza(atomi, erori):
    linii = [
        f"{'Linie':>5} {'Col':>4}  {'Atom':<12} {'Tip':<16} {'Cod':>3}",
        "-" * 46,
    ]
    linii += [
        f"{linie:>5} {col:>4}  {atom:<12} {tip:<16} {cod:>3}"
        for linie, col, atom, tip, cod in atomi
    ]
    linii.append("")
    if erori:
        linii.append(f"Erori lexicale: {len(erori)}")
        linii += [
            f"  Eroare lexicala la linia {linie}, coloana {col}: {mesaj}"
            for linie, col, mesaj in erori
        ]
    else:
        linii.append("Programul este corect din punct de vedere lexical.")
    return "\n".join(linii) + "\n"


def scrie_tabela_coduri(cale="coduri_atomi.txt"):
    linii = [f"{'Atom':<10} Cod\n"]
    linii += [f"{atom:<10} {cod}\n" for atom, cod in CODURI.items()]
    Path(cale).write_text("".join(linii), encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        print("Utilizare: python lexer.py program.cpp [fisier_iesire.txt]")
        sys.exit(1)

    sursa = Path(sys.argv[1])
    if len(sys.argv) > 2:
        iesire = Path(sys.argv[2])
    else:
        iesire = sursa.with_name(sursa.stem + "_atomi.txt")

    text = sursa.read_text(encoding="utf-8")
    atomi, erori = AnalizorLexical(text).analizeaza()
    rezultat = formateaza(atomi, erori)
    print(rezultat, end="")
    iesire.write_text(rezultat, encoding="utf-8")
    scrie_tabela_coduri()
    print(f"\nAtomii au fost scrisi in {iesire}.")


if __name__ == "__main__":
    main()

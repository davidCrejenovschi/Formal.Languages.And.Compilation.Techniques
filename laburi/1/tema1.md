C++ ca limbaj de bază pentru MLP, iar analizorul lexical Python.

## Tipuri de date

| Tip | Categorie | Explicație | Exemplu |
| --- | --- | --- | --- |
| `int` | simplu | numere întregi | `int a, b;` |
| `double` | simplu | numere reale | `double pi;` |
| `Cerc` | definit de utilizator | `struct` cu un câmp `raza` de tip `double`; câmpul se accesează cu `.` | `struct Cerc { double raza; };` `Cerc c;` `c.raza = 2.5;` |

## Instrucțiuni

| Instrucțiune | Explicație | Exemplu |
| --- | --- | --- |
| Atribuire | dă unei variabile valoarea unei expresii: o constantă, o variabilă sau o operație între ele | `a = 5;` `a = b;` `a = b + 1;` |
| Intrare | citește valori de la tastatură | `cin >> a >> b;` |
| Ieșire | afișează valori pe ecran | `cout << a << endl;` |
| Selecție | execută un bloc dacă o condiție e adevărată, altfel opțional blocul de la `else` | `if (a > b) { m = a; } else { m = b; }` |
| Ciclare | repetă un bloc cât timp condiția e adevărată | `while (b != 0) { r = a % b; a = b; b = r; }` |

## Reguli lexicale

| Categorie | Atomi |
| --- | --- |
| Cuvinte rezervate | `include iostream using namespace std int double struct main return if else while cin cout endl` |
| Identificatori | nume de variabile și de tipuri (ex. `a`, `raza`, `Cerc`) |
| Constante | numere întregi și reale (ex. `0`, `7`, `3.14`) |
| Operatori | `+ - * / % = == != < <= > >= << >> .` |
| Separatori | `( ) { } ; , #`, spațiu, tab, linie nouă |

**Identificator:** o literă sau `_`, urmată de litere, cifre sau `_`, cu maximum 8 caractere. Un cuvânt rezervat nu poate fi identificator.

| Valid | Invalid |
| --- | --- |
| `a`, `raza`, `_s1`, `Cerc` | `2ab` (începe cu cifră), `a@b` (caracter interzis), `suma_totala` (peste 8 caractere) |

**Constantă întreagă:** `0`, sau o cifră nenulă urmată de cifre.

| Valid | Invalid |
| --- | --- |
| `0`, `7`, `120` | `01` (începe cu `0`), `0x0A` (hexa) |

**Constantă reală:** o constantă întreagă, apoi `.`, apoi cel puțin o cifră.

| Valid | Invalid |
| --- | --- |
| `3.14`, `0.5`, `10.0` | `.5` (fără parte întreagă), `5.` (fără cifre după punct), `1e3` (exponent) |

Operatorii de 2 caractere (`<<`, `>>`, `<=`, `>=`, `==`, `!=`) se recunosc înaintea celor de 1 caracter. Spațiile nu sunt obligatorii între atomi: `a=b+1;` este corect.

## Sintaxa (EBNF)

```ebnf
program      = antet { decl_struct }
               "int" "main" "(" ")" "{" { declaratie } { instr } "return" CONST ";" "}" .
antet        = "#" "include" "<" "iostream" ">" "using" "namespace" "std" ";" .

decl_struct  = "struct" ID "{" camp { camp } "}" ";" .
camp         = tip_simplu lista_id ";" .

declaratie   = tip lista_id ";" .
tip          = tip_simplu | ID .            
tip_simplu   = "int" | "double" .
lista_id     = ID { "," ID } .

instr        = atribuire | citire | scriere | instr_if | instr_while .
atribuire    = variabila "=" expresie ";" .
variabila    = ID [ "." ID ] .
citire       = "cin" ">>" variabila { ">>" variabila } ";" .
scriere      = "cout" "<<" element { "<<" element } ";" .
element      = expresie | "endl" .
instr_if     = "if" "(" conditie ")" bloc [ "else" bloc ] .
instr_while  = "while" "(" conditie ")" bloc .
bloc         = "{" { instr } "}" .

conditie     = expresie op_rel expresie .
op_rel       = "<" | "<=" | ">" | ">=" | "==" | "!=" .
expresie     = termen { ( "+" | "-" ) termen } .
termen       = factor { ( "*" | "/" | "%" ) factor } .
factor       = variabila | CONST | "(" expresie ")" .

```

## Mini-programe

**Perimetrul și aria cercului** (`cerc.cpp`)

```cpp
#include <iostream>
using namespace std;

struct Cerc {
    double raza;
};

int main() {
    Cerc c;
    double pi, p, a;
    pi = 3.14159;
    cin >> c.raza;
    p = 2 * pi * c.raza;
    a = pi * c.raza * c.raza;
    cout << p << endl;
    cout << a << endl;
    return 0;
}
```

**Cmmdc a 2 numere naturale** (`cmmdc.cpp`)

```cpp
#include <iostream>
using namespace std;

int main() {
    int a, b, r;
    cin >> a >> b;
    while (b != 0) {
        r = a % b;
        a = b;
        b = r;
    }
    cout << a << endl;
    return 0;
}
```

**Suma a n numere citite** (`suma.cpp`)

```cpp
#include <iostream>
using namespace std;

int main() {
    int n, i;
    double x, s;
    cin >> n;
    s = 0;
    i = 0;
    while (i < n) {
        cin >> x;
        s = s + x;
        i = i + 1;
    }
    cout << s << endl;
    return 0;
}
```

## Programe cu erori

```cpp
#include <iostream>
using namespace std;

int main() {
    int 2ab, b;
    cin >> b;
    b = b @ 2;
    cout << b << endl;
    return 0;
}
```

| Linia | Eroare | Explicație |
| --- | --- | --- |
| 5 | `2ab` | un identificator nu poate începe cu o cifră |
| 7 | `@` | caracterul nu face parte din limbaj |


```cpp
#include <iostream>
using namespace std;

int main() {
    int s, i;
    s = 0;
    i = 01;
    while (i <= 0x0A) {
        s = s + i;
        i = i + 1;
    }
    cout << s << endl;
    return 0;
}
```

| Linia | Eroare | De ce e eroare în MLP | De ce nu e eroare în C++ |
| --- | --- | --- | --- |
| 7 | `01` | o constantă nenulă nu poate începe cu `0` | constantă octală, valoarea 1 |
| 8 | `0x0A` | MLP nu are constante hexazecimale | constantă hexazecimală, valoarea 10 |

## Identificarea atomilor lexicali

```python
import sys
from pathlib import Path

CUVINTE_REZERVATE = (
    "include", "iostream", "using", "namespace", "std", "int", "double",
    "struct", "main", "return", "if", "else", "while", "cin", "cout", "endl",
)
OPERATORI = (
    "+", "-", "*", "/", "%", "=", "==", "!=",
    "<", "<=", ">", ">=", "<<", ">>", ".",
)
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
```

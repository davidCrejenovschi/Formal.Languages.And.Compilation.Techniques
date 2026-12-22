# Tema 6 — activitatea (punctele 1–3)

Cerința activității (`activitate_tema6.png`): punctele 1–3 din `tema6_lab.pdf`, cu mini-limbajul limitat la declarații, instrucțiuni și expresii cerute la punctul 1, specificații BISON fără conflicte și fără `%left` / `%right`. 

## 1. Limbajul minimal

Un subset al MLP-ului din tema 1 (deci tot C++): orice program corect se compilează și cu `g++`, ceea ce va permite la punctul 5 compararea rezultatelor cu ale codului ASM generat.

| Cerința | În limbaj | Exemplu |
| --- | --- | --- |
| a) declarații de variabile întregi | `int` urmat de o listă de identificatori | `int a, b, c;` |
| b) citire | se citește un întreg într-o variabilă | `cin >> a;` |
| c) scriere | se afișează valoarea unei variabile, pe o linie | `cout << a << endl;` |
| d) expresii aritmetice | numere, variabile, `+` `-` `*` (de oricâte ori), paranteze | `(a + b) * 2 - c` |
| e) atribuire | `variabila <- expresie` se scrie ca în C++ | `e = a * b - 3;` |

Nu mai există `double`, `struct`, `if`, `while`, `/`, `%`, operatori relaționali.

### Reguli lexicale

| Categorie | Atomi |
| --- | --- |
| Cuvinte rezervate | `include iostream using namespace std int main return cin cout endl` |
| Identificatori | o literă sau `_`, urmată de litere, cifre sau `_`, maximum 8 caractere |
| Numere | `0` sau o cifră nenulă urmată de cifre, cel mult 2147483647 (încape în `int`) |
| Operatori | `+ - * = << >>` |
| Separatori | `( ) { } ; , # < >`, spațiu, tab, linie nouă |

### Sintaxa (EBNF)

```ebnf
program     = antet "int" "main" "(" ")" "{" { declaratie } { instr } "return" NUMAR ";" "}" .
antet       = "#" "include" "<" "iostream" ">" "using" "namespace" "std" ";" .

declaratie  = "int" ID { "," ID } ";" .

instr       = atribuire | citire | scriere .
atribuire   = ID "=" expresie ";" .
citire      = "cin" ">>" ID ";" .
scriere     = "cout" "<<" ID "<<" "endl" ";" .

expresie    = termen { ( "+" | "-" ) termen } .
termen      = factor { "*" factor } .
factor      = ID | NUMAR | "(" expresie ")" .
```

## 2. Specificațiile FLEX și BISON

- `analizor.l` — analizorul lexical din tema 4, redus la atomii de mai sus; în plus verifică dacă numărul încape în `int`
- `gramatica.y` — regulile de producție și mesajele de eroare sintactică (copiate din tema 4)
- `lexic.h`, `main.c` — copiate din tema 4
- `gramatica.c`, `gramatica.h`, `analizor_lex.c` — generate de BISON și FLEX

Nu se generează FIP și TS: programul spune doar dacă sursa e corectă lexical și sintactic.

```bash
wsl bison -d -o gramatica.c gramatica.y
wsl flex -o analizor_lex.c analizor.l
gcc main.c gramatica.c analizor_lex.c -o analizor
./analizor programe/expresie.cpp
```

### De ce nu sunt conflicte, fără `%left` / `%right`

BISON raportează 0 conflicte. Prioritatea și asociativitatea operatorilor sunt scrise în gramatică:

- **prioritatea**: trei niveluri, `expresie` (`+`, `-`), `termen` (`*`), `factor` (operanzi și paranteze). Un `*` e mereu mai jos în arbore decât un `+`, deci se calculează primul: `2 + 3 * 4` = 14
- **asociativitatea la stânga**: regulile sunt recursive la stânga (`expresie: expresie '-' termen`), deci `20 - 5 - 3` se grupează ca `(20 - 5) - 3` = 12. Cu recursivitate la dreapta ar fi ieșit `20 - (5 - 3)` = 18, greșit
- **listele** (`declaratii`, `instructiuni`, `lista_id`) sunt tot recursive la stânga. În tema 4, `instructiuni` trebuia recursivă la dreapta, pentru că și declarațiile, și instrucțiunile puteau începe cu un identificator (`Cerc c;` față de `c = 1;`). Aici o declarație începe mereu cu `int`, deci conflictul nu mai apare

### Pregătită pentru atribute (punctul 4)

- fiecare operator are producția lui (`expresie '+' termen`, `expresie '-' termen`, `termen '*' factor`), deci fiecare primește direct acțiunea care generează instrucțiunea ASM potrivită (`add`, `sub`, `imul`)
- citirea și scrierea au câte o singură variabilă, deci fiecare instrucțiune devine un singur apel de citire / afișare în ASM
- declarațiile sunt toate înaintea instrucțiunilor, deci toate variabilele sunt cunoscute înainte de codul care le folosește

## 3. Programele de intrare

Programele corecte au fost compilate și rulate cu `g++`:

| Program | Ce calculează | Intrare | Ieșire |
| --- | --- | --- | --- |
| `expresie.cpp` | `(a + b) * (a - b) - 2 * c` | `7 3 5` | `30` |
| `polinom.cpp` | `3 * x * x - 5 * x + 7` | `4` / `-2` | `35` / `29` |
| `prioritati.cpp` | `20 - 5 - 3`, `2 + 3 * 4`, `(2 + 3) * 4`, `a * b - c` | — | `12 14 20 148` |

Programele cu erori:

| Program | Rezultat |
| --- | --- |
| `err_lexical.cpp` | lexical: `@` (linia 5) și `/` (linia 7, nu e în limbaj); sintactic: `2` neașteptat (linia 7) |
| `err_numar.cpp` | lexical: `3000000000` nu încape în `int`; sintactic: `;` neașteptat (linia 6) |
| `err_scriere.cpp` | `cout << a + b`: se afișează doar o variabilă (linia 8) |
| `err_operator.cpp` | `a + * b`: lipsește un operand (linia 8) |
| `err_declaratie.cpp` | `int b;` după o instrucțiune (linia 7) |
| `err_while.cpp` | `while` nu e în limbaj, deci e un identificator; după el se aștepta `=` (linia 7) |
| `err_punct_virgula.cpp` | `b = a * 2` fără `;` (raportat pe linia 8, la `cout`) |

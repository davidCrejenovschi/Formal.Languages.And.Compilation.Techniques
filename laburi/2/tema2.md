# Tema 2: Automate finite

Python 3.13, fără biblioteci externe și fără expresii regulare. MLP-ul este cel din tema 1 (subset C++, compilat cu g++ 15.2).

## Fișiere

| Fișier | Conținut |
| --- | --- |
| `automat_finit.py` | Partea 1: clasa `AutomatFinit`, citirea din fișier / de la tastatură, meniul |
| `analizor.py` | Partea 2: analizorul lexical din tema 1, rescris cu automate finite (FIP, TS, erori) |
| `tabela_simboluri.py` | Tabela de simboluri (arbore binar de căutare), aceeași ca în tema 1 |
| `automate/constante_intregi.af` | AFD pentru constantele întregi din C++ (data de test cerută) |
| `automate/identificatori.af` | AFD pentru identificatori |
| `automate/constante_reale.af` | AFD pentru constantele reale |
| `automate/nedeterminist.af` | Un AFN mic, pentru test |
| `programe/` | Programele de test și rezultatele analizei (`*_fip.txt`, `*_ts_id.txt`, `*_ts_const.txt`) |

## Rulare

```bash
python automat_finit.py automate/constante_intregi.af
```

Fără argument, programul întreabă dacă automatul se citește din fișier sau de la tastatură.

```bash
python analizor.py programe/cerc.cpp
```

## Partea 1: automatul finit

### Formatul fișierului (EBNF)

```ebnf
fisier_af  = { ignorat } "stari"     ":" stare { stare } NL
             { ignorat } "alfabet"   ":" simbol { simbol } NL
             { ignorat } "initiala"  ":" stare NL
             { ignorat } "finale"    ":" { stare } NL
             { ignorat } "tranzitii" ":" NL
             { ignorat | tranzitie NL } .
tranzitie  = stare simbol { simbol } stare .
stare      = caracter { caracter } .
simbol     = caracter .
caracter   = orice caracter vizibil, diferit de spațiu .
ignorat    = linie_goala | "#" { orice caracter } NL .
```

- Secțiunile apar în ordinea de mai sus. Liniile goale și cele care încep cu `#` sunt ignorate.
- Stările se separă prin spații. Un simbol este un singur caracter. Simbolurile pot fi scrise lipite (`0123`) sau separate prin spații (`0 1 2 3`).
- Într-o tranziție, primul cuvânt este starea sursă, ultimul este starea destinație, iar fiecare caracter dintre ele este un simbol. Astfel `q0 0123 q1` înseamnă 4 tranziții: δ(q0, 0) = … = δ(q0, 3) = q1.
- Dacă pentru o pereche (stare, simbol) există mai multe destinații, automatul este nedeterminist. Citirea îl acceptă, dar opțiunile 5 și 6 din meniu cer un AFD.

Exemplu (`automate/constante_reale.af`):

```
stari: start zero intreg punct fractie
alfabet: 0123456789 .
initiala: start
finale: fractie

tranzitii:
start 0 zero
start 123456789 intreg
intreg 0123456789 intreg
zero . punct
intreg . punct
punct 0123456789 fractie
fractie 0123456789 fractie
```

De la tastatură se cer pe rând: stările, alfabetul, starea inițială, stările finale și tranzițiile (câte una pe linie, în aceeași formă ca în fișier). O linie goală încheie lista de tranziții.

### Meniul

| Opțiune | Ce face |
| --- | --- |
| 1 | mulțimea stărilor (și starea inițială) |
| 2 | alfabetul |
| 3 | tranzițiile, grupate: `zecimal --[0123456789]--> zecimal` |
| 4 | mulțimea stărilor finale |
| 5 | verifică dacă o secvență este acceptată (AFD) |
| 6 | cel mai lung prefix acceptat al unei secvențe (AFD) |

Cel mai lung prefix se află parcurgând secvența prin AFD și reținând ultima poziție în care automatul a fost într-o stare finală. Parcurgerea se oprește când nu mai există tranziție. Dacă starea inițială este finală, prefixul vid este acceptat.

### AFD pentru constantele întregi din C++

**Surse:** standardul C++, secțiunea [lex.icon] (https://eel.is/c++draft/lex.icon), și https://en.cppreference.com/w/cpp/language/integer_literal. Am păstrat doar ce acceptă compilatorul folosit (g++ 15.2, MinGW-w64, standard implicit C++17). Am verificat compilând fiecare caz.

| Element | Exemple acceptate | Exemple respinse de g++ și de AFD |
| --- | --- | --- |
| zecimal | `0`, `7`, `120` | |
| octal (`0` + cifre 0–7) | `01`, `0777` | `08`, `019` |
| hexazecimal (`0x` / `0X`) | `0x0A`, `0XfF` | `0x`, `0xg` |
| binar (`0b` / `0B`, C++14) | `0b101`, `0B1` | `0b2`, `0B` |
| separator `'` (C++14), doar între cifre | `1'000`, `0x1'F`, `07'7` | `1'`, `1''0`, `0x'1`, `0b'1` |
| sufixe `u`, `l`, `ll` și combinații | `10u`, `10L`, `10LL`, `10ul`, `10LLu`, `10uLL` | `10lL`, `10uu`, `10lll`, `10ulu` |
| sufix `z` (C++23, g++ îl acceptă cu un avertisment) | `10z`, `10uz`, `10Zu` | `10zz`, `10lz` |

Nu am inclus sufixele `i` / `j`. g++ le acceptă, dar ele formează constante imaginare (o extensie GNU), nu constante întregi.

Stări (finale: `zero`, `zecimal`, `octal`, `hexa`, `binar` și toate stările `suf_*`):

| Stare | Semnificație |
| --- | --- |
| `start` | nimic citit |
| `zero` | s-a citit `0` |
| `zecimal`, `octal`, `hexa`, `binar` | număr complet în baza respectivă |
| `*_sep` | după un `'`; urmează obligatoriu o cifră din aceeași bază |
| `prefix_hexa`, `prefix_binar` | după `0x` / `0b`; urmează obligatoriu o cifră |
| `suf_u`, `suf_l`, `suf_L`, `suf_z` | primul sufix |
| `suf_ul`, `suf_uL`, `suf_ll` | al doilea caracter de sufix (`ll` doar cu aceeași literă: `ll` sau `LL`) |
| `suf_gata` | sufix complet (`ull`, `llu`, `uz`, `zu`, …); nu mai urmează nimic |

Automatul a fost verificat pe 64 de literali. Pentru toți, rezultatul coincide cu cel al lui g++.

## Partea 2: analizorul lexical cu automate finite

Analizorul din tema 1 a fost rescris astfel încât atomii să fie recunoscuți de trei AFD-uri, citite din fișierele `.af` cu clasa din partea 1:

| Atom | Automat |
| --- | --- |
| identificator | `automate/identificatori.af` |
| constantă întreagă | `automate/constante_intregi.af` (literalii C++ de mai sus) |
| constantă reală | `automate/constante_reale.af` |

La fiecare poziție, analizorul procedează astfel:

1. Spațiile, tab-urile și liniile noi sunt sărite (dar nu sunt necesare între atomi).
2. Se cere AFD-ului de identificatori cel mai lung prefix acceptat. Dacă există, prefixul este cuvânt rezervat, identificator sau eroare (mai lung de 8 caractere).
3. Altfel, se cere cel mai lung prefix acceptat de AFD-ul pentru întregi și de cel pentru reali și se păstrează cel mai lung. Dacă după constantă urmează o literă, o cifră, `_`, `.` sau `'`, constanta este invalidă (ex. `2ab`, `08`, `5.`).
4. Altfel, se caută un operator sau separator (întâi cei de 2 caractere, apoi cei de 1).
5. Altfel, caracterul este invalid.

Rezultatele au același format ca în tema 1: FIP, TS pentru identificatori, TS pentru constante (arbori binari de căutare) și lista erorilor. Codurile atomilor sunt aceleași.

### Teste

| Program | Ce verifică | Rezultat |
| --- | --- | --- |
| `cerc.cpp`, `cmmdc.cpp`, `suma.cpp`, `err1.cpp` | programele din tema 1 | FIP, TS și erori identice cu cele produse de analizorul din tema 1 |
| `compact.cpp` | atomi fără spații între ei (`while(b!=0){r=a%b;`) | corect lexical |
| `literali.cpp` | `1'000'000`, `0x1F`, `0b1010`, `017u`, `42LL` | corect lexical (compilează cu g++ și afișează 1000098) |
| `err_literali.cpp` | literali respinși de g++ | 6 erori, în tabelul de mai jos |

| Linia | Eroare raportată |
| --- | --- |
| 6 | constanta invalida: `08` |
| 7 | constanta invalida: `0x` |
| 7 | constanta invalida: `1''0` |
| 8 | constanta invalida: `10lL` |
| 9 | constanta invalida: `0b2` |
| 10 | constanta reala invalida: `5.` |

**Diferență față de tema 1:** constantele întregi urmează acum descrierea din C++. De aceea `01` și `0x0A` din `err2.cpp` (tema 1) sunt acum constante corecte.

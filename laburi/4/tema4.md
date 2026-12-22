# Tema 4: Utilizare YACC/BISON

Analizor sintactic pentru MLP-ul din tema 1: regulile de producție sunt scrise într-o specificație BISON (`gramatica.y`), iar atomii vin de la analizorul lexical FLEX din tema 3. Programul spune dacă fișierul e corect sintactic, iar dacă nu, raportează linia și coloana erorii.

## Ce conține folderul

- `gramatica.y` — specificația BISON: atomii, regulile de producție și mesajele de eroare sintactică
- `analizor.l` — specificația FLEX din tema 3, cu aceleași expresii regulare; acum fiecare regulă întoarce atomul către parser, în loc să-l pună în FIP
- `lexic.h` — ce folosește parserul din analizorul lexical (`yylex`, linia, coloana, numărul de erori lexicale)
- `main.c` — deschide fișierul, pornește analiza și afișează verdictul
- `gramatica.c`, `gramatica.h`, `analizor_lex.c` — cod C generat de BISON și FLEX
- `programe/` — programele de test

## Cum se generează, se compilează și se rulează

```bash
bison -d -o gramatica.c gramatica.y
flex -o analizor_lex.c analizor.l
gcc main.c gramatica.c analizor_lex.c -o analizor
./analizor programe/cerc.cpp
```

Ca la tema 3, `bison` și `flex` rulează din WSL (`wsl bison ...`, `wsl flex ...`), iar compilarea se face cu gcc din MinGW.

## Gramatica

Regulile din `gramatica.y` sunt EBNF-ul din tema 1, scris în forma acceptată de BISON:

- `{ x }` devine o listă recursivă: `structuri`, `declaratii`, `instructiuni`, `campuri`, `lista_id`, `lista_citire`, `lista_scriere`
- `[ x ]` devine două alternative: `variabila` (`ID` sau `ID.ID`) și `instr_if` (cu sau fără `else`)
- expresiile păstrează cele trei niveluri `expresie` / `termen` / `factor`, deci prioritatea lui `*` față de `+` iese din gramatică, fără declarații `%left`

Atomii au nume simbolic și un alias, de exemplu `%token CIN "cin"` sau `%token INSERARE "<<"`. În reguli se folosește aliasul, astfel încât regula arată ca în EBNF: `citire: "cin" lista_citire ';'`. Operatorii și separatorii de un caracter sunt chiar caracterul (`'+'`, `';'`), iar analizorul lexical îi întoarce cu `return yytext[0]`.

## De ce nu există conflicte

BISON nu raportează niciun conflict shift/reduce sau reduce/reduce. Singurul loc delicat e corpul lui `main`, unde declarațiile sunt urmate de instrucțiuni și ambele pot începe cu un identificator (`Cerc c;` față de `c = 1;`):

- dacă `instructiuni` ar fi recursivă la stânga (`instructiuni instr`), după ultima declarație parserul ar trebui să decidă, văzând doar `ID`, dacă reduce lista vidă de instrucțiuni sau continuă o declarație, iar asta e un conflict shift/reduce
- cu `instructiuni: instr instructiuni` (recursivă la dreapta), parserul mută `ID` fără să reducă nimic, iar decizia se ia la atomul următor: alt `ID` înseamnă declarație (`Cerc c`), `=` sau `.` înseamnă atribuire

Nici `else` nu creează conflict, pentru că blocurile au mereu acolade.

## Erori

**Lexicale:** aceleași reguli-capcană ca în tema 3. Eroarea se afișează imediat, cu linia și coloana, iar atomul greșit e sărit și analiza continuă.

**Sintactice:** analiza se oprește la prima eroare. Mesajul spune ce atom nu era așteptat și, dacă sunt puține variante, ce se aștepta în locul lui. Pentru asta am folosit `%define parse.error custom` (mesajele sunt scrise în `yyreport_syntax_error`, în română) și `%define parse.lac full`, care face lista de atomi așteptați exactă.

Linia raportată e cea a atomului la care parserul și-a dat seama că ceva e greșit. De aceea un `;` lipsă de la sfârșitul liniei 9 e raportat pe linia 10, unde începe instrucțiunea următoare.

## Cum a fost testat

| Program | Rezultat |
| --- | --- |
| `cerc.cpp`, `cmmdc.cpp`, `suma.cpp`, `compact.cpp`, `literali.cpp` | corecte |
| `err1.cpp` | lexical: `9ab` (linia 5); sintactic: `,` neașteptat, se aștepta identificator (linia 5) |
| `err_literali.cpp` | lexical: `08` (linia 6); sintactic: `;` neașteptat (linia 6) |
| `err_conditie.cpp` | `while (b)`: lipsește operatorul relațional (linia 7) |
| `err_incrementare.cpp` | `i ++;`: MLP nu are `++` (linia 13) |
| `err_punct_virgula.cpp` | `a = b` fără `;` (raportat pe linia 10) |
| `err_acolada.cpp` | lipsește `}` de la `while` (raportat la `return`, linia 15) |
| `err_declaratie.cpp` | declarație după o instrucțiune (linia 9) |

`err_conditie.cpp` și `err_incrementare.cpp` sunt `cmmdc.cpp` și `suma.cpp` din temele 1–3. Sunt corecte în C++, dar nu și în MLP, a cărui gramatică cere `expresie op_relational expresie` în condiție și nu are `++`. În `programe/`, `cmmdc.cpp` și `suma.cpp` sunt variantele din descrierea MLP din tema 1 (`while (b != 0)`, `i = i + 1;`).

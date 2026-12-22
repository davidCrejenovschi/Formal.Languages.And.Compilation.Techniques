# Tema 3: Utilizare LEX/FLEX

Același analizor lexical ca în temele 1 și 2, dar de data asta nu l-am mai scris de mână: am scris o specificație FLEX (`analizor.l`) cu expresiile regulare ale atomilor, iar FLEX a generat din ea codul C al analizorului. Limbajul este MLP-ul din tema 1, cu constantele întregi extinse la literalii C++ din tema 2. Codurile atomilor, FIP-ul și tabelele de simboluri au rămas exact aceleași.

## Ce conține folderul

- `analizor.l` — specificația FLEX: expresiile regulare, acțiunile pentru fiecare atom, construirea FIP-ului și afișarea raportului
- `atomi.c` și `atomi.h` — lista atomilor și codurile lor (aceleași ca în temele 1 și 2)
- `tabela_simboluri.c` și `tabela_simboluri.h` — tabela de simboluri ca arbore binar de căutare, aceeași structură ca în Python, doar rescrisă în C
- `analizor_lex.c` — codul C generat de FLEX din `analizor.l`; apare după comanda `flex` de mai jos
- `programe/` — programele de test din tema 2; rezultatele (`*_fip.txt`, `*_ts_id.txt`, `*_ts_const.txt`) se scriu lângă fiecare program când rulezi analizorul

## Cum se generează, se compilează și se rulează

```bash
flex -o analizor_lex.c analizor.l
gcc analizor_lex.c atomi.c tabela_simboluri.c -o analizor
./analizor programe/cerc.cpp
```

Pe Windows nu există FLEX nativ, așa că el rulează din WSL (`wsl flex -o analizor_lex.c analizor.l`), iar compilarea se face normal, cu gcc din MinGW.

Programul afișează FIP-ul, cele două tabele de simboluri și lista erorilor, apoi scrie aceleași trei fișiere text ca în temele precedente, lângă programul analizat.

## Cum funcționează

FLEX primește o listă de reguli, fiecare formată dintr-o expresie regulară și o acțiune (o bucată de cod C). Analizorul generat citește textul și, la fiecare pas, alege regula care se potrivește pe bucata cea mai lungă; dacă două reguli se potrivesc pe aceeași lungime, câștigă cea scrisă prima în fișier. Tot comportamentul analizorului se bazează pe aceste două principii.

Expresiile regulare principale:

- identificator: o literă sau `_`, urmată de litere, cifre sau `_`
- constantă întreagă: zecimală (`1'000`), octală (`017`), hexazecimală (`0x1F`) sau binară (`0b101`), cu separatorul `'` permis doar între cifre, plus sufixele valide (`u`, `l`, `ll`, `z` și combinațiile lor) — exact limbajul acceptat de automatul finit din tema 2
- constantă reală: parte întreagă, punct, cel puțin o cifră (`3.14`)
- operatorii de două caractere (`==`, `!=`, `<=`, `>=`, `<<`, `>>`) au regula lor înaintea celor de un caracter

Cuvintele rezervate nu au reguli separate: regula de identificator prinde orice cuvânt, iar acțiunea ei îl caută în lista din `atomi.c`. Dacă e acolo, primește codul lui de cuvânt rezervat; dacă nu, e identificator obișnuit (sau eroare, dacă are peste 8 caractere).

## Cum se detectează erorile

Aici ajută regula „cea mai lungă potrivire câștigă". Pe lângă regulile pentru atomii corecți, există două reguli-capcană:

- o cifră urmată de orice amestec de litere, cifre, puncte și apostroafe — prinde constantele stricate
- o constantă întreagă urmată de punct fără cifre după el — prinde reali neterminați ca `5.`

De exemplu, la `10lL` regula de constantă corectă se potrivește doar pe `10l` (3 caractere), dar capcana se potrivește pe tot `10lL` (4 caractere), deci câștigă și se raportează eroare. La `42LL` ambele se potrivesc pe 4 caractere, iar atunci câștigă regula de constantă corectă, pentru că e scrisă prima. Un caracter care nu se potrivește cu nimic (de exemplu `@`) cade pe ultima regulă, `.`, și e raportat ca invalid.

Fiecare eroare se raportează cu linia și coloana ei. Linia vine gratis de la FLEX (opțiunea `yylineno`), iar coloana e ținută de mână: macro-ul `YY_USER_ACTION` rulează înainte de fiecare acțiune și adună lungimile atomilor de la începutul liniei.

## Cum a fost testat

Pe aceeași intrare ca în tema 2: `cerc.cpp`, `cmmdc.cpp`, `suma.cpp`, `err1.cpp`, `compact.cpp`, `literali.cpp` și `err_literali.cpp`. Pentru fiecare program am rulat în paralel analizorul de aici și pe cel cu automate finite din tema 2 și am comparat tot: cele 21 de fișiere rezultate sunt identice octet cu octet, iar rapoartele de la consolă (FIP, tabele, erori cu linie și coloană) coincid și ele.

Primele cinci programe sunt corecte lexical. `err1.cpp` dă două erori (constanta invalidă `9ab` pe linia 5 și caracterul `@` pe linia 7), iar `err_literali.cpp` dă cele șase erori cunoscute din tema 2, pe liniile 6–10, inclusiv `constanta reala invalida: '5.'`.

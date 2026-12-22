# Clasa Gramatica

Cerința (`cerinta.png`): o clasă pentru gramatici în care simbolurile sunt caractere; gramatica se citește din fișier, se afișează terminalele, apoi neterminalele, și se spune dacă are simboluri neutilizabile.

## Fișiere

- `gramatica.py` — clasa `Gramatica`: citirea din fișier și calculul simbolurilor neutilizabile (refolosibilă la tema 5)
- `main.py` — programul: citește gramatica și afișează rezultatele
- `gramatici/` — exemple

```bash
python main.py gramatici/neutilizabile.txt
```

## Formatul fișierului

```text
S -> aS | AB | c
A -> a
B -> bB
C -> Cc | d
```

- o regulă pe linie: un neterminal, `->` (sau `→`), apoi alternativele separate prin `|`
- neterminalele sunt literele mari; orice alt caracter (în afară de spațiu, `|` și `ε`) este terminal
- `ε` sau o alternativă goală înseamnă secvența vidă
- simbolul de start este cel din stânga primei reguli

## Simboluri neutilizabile

Un simbol e **neutilizabil** dacă nu apare în nicio derivare `S ⇒* αXβ ⇒* w` cu `w` format doar din terminale. Se calculează în doi pași, iterativ (fără recursivitate):

1. **neproductive**: neterminalele din care nu se poate deriva o secvență de terminale. Se pornește de la mulțimea vidă și, la fiecare pas, se adaugă neterminalele care au o producție cu partea dreaptă formată doar din terminale și neterminale deja găsite productive, până nu se mai adaugă nimic.
2. **inaccesibile**: după ce se elimină producțiile care conțin simboluri neproductive, simbolurile la care nu se poate ajunge din `S`. Se pornește de la `{S}` și se adaugă simbolurile din părțile drepte ale neterminalelor deja accesibile.

Ordinea contează. În exemplul de mai sus, `A` e accesibil prin `S -> AB`, dar `B` e neproductiv, deci producția dispare și `A` devine inaccesibil.

| Gramatica | Rezultat |
| --- | --- |
| `expresii.txt` | nu are simboluri neutilizabile |
| `anbn.txt` | nu are simboluri neutilizabile (folosește `→` și `ε`) |
| `neutilizabile.txt` | neproductive `{B}`, inaccesibile `{A, C, b, d}` |
| `limbaj_vid.txt` | `S` e neproductiv, deci limbajul e vid și toate simbolurile sunt neutilizabile |

## StateMachine (clasa `AF`)

```
StateMachine
    stari:          set<string>                               /** Multimea starilor Q, identificate prin nume; set nu permite dubluri */
    alfabet:        set<char>                                 /** Alfabetul de intrare Sigma; fiecare simbol este un caracter */
    tranzitii:      map<pair<string, char>, vector<string>>   /** Functia de tranzitie delta: (stare, simbol) -> starile urmatoare; mai multe stari = AFN */
    stareInitiala:  string                                    /** Starea initiala q0, data prin nume; trebuie sa apartina lui stari */
    stariFinale:    set<string>                               /** Multimea starilor finale F, submultime a lui stari */
```

## State

O stare nu are o clasă proprie în program. Este reprezentată prin numele ei (`string`), iar celelalte informații despre ea se obțin din `AF`:

```
State
    nume:           string                       /** Numele starii; este elementul din AF::stari */
    esteFinala:     bool                         /** Daca starea este finala; in cod: stariFinale.count(nume) > 0 */
    tranzitii:      map<char, vector<string>>    /** Tranzitiile care pleaca din stare; in cod: intrarile din AF::tranzitii cu cheia (nume, c) */
```

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "tabela_simboluri.h"

static int creeaza_nod(TabelaSimboluri *ts, const char *simbol) {
    if (ts->numar == MAX_NODURI) {
        fprintf(stderr, "Tabela de simboluri este plina\n");
        exit(1);
    }
    Nod *nod = &ts->noduri[ts->numar];
    strncpy(nod->simbol, simbol, LUNGIME_MAX_SIMBOL);
    nod->simbol[LUNGIME_MAX_SIMBOL] = '\0';
    nod->stanga = FARA_POZITIE;
    nod->dreapta = FARA_POZITIE;
    return ++ts->numar;
}

int ts_adauga(TabelaSimboluri *ts, const char *simbol) {
    if (ts->numar == 0)
        return creeaza_nod(ts, simbol);
    int pozitie = RADACINA;
    while (1) {
        Nod *nod = &ts->noduri[pozitie - 1];
        int semn = strcmp(simbol, nod->simbol);
        if (semn == 0)
            return pozitie;
        if (semn < 0 && nod->stanga == FARA_POZITIE)
            nod->stanga = creeaza_nod(ts, simbol);
        else if (semn > 0 && nod->dreapta == FARA_POZITIE)
            nod->dreapta = creeaza_nod(ts, simbol);
        pozitie = semn < 0 ? nod->stanga : nod->dreapta;
    }
}

const char *ts_simbol(const TabelaSimboluri *ts, int pozitie) {
    return ts->noduri[pozitie - 1].simbol;
}

static int colecteaza(const TabelaSimboluri *ts, int pozitie, const char *simboluri[], int numar) {
    if (pozitie == FARA_POZITIE)
        return numar;
    const Nod *nod = &ts->noduri[pozitie - 1];
    numar = colecteaza(ts, nod->stanga, simboluri, numar);
    simboluri[numar++] = nod->simbol;
    return colecteaza(ts, nod->dreapta, simboluri, numar);
}

int ts_in_ordine(const TabelaSimboluri *ts, const char *simboluri[]) {
    if (ts->numar == 0)
        return 0;
    return colecteaza(ts, RADACINA, simboluri, 0);
}

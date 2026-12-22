#ifndef TABELA_SIMBOLURI_H
#define TABELA_SIMBOLURI_H

#define FARA_POZITIE 0
#define RADACINA 1
#define MAX_NODURI 256
#define LUNGIME_MAX_SIMBOL 31

typedef struct {
    char simbol[LUNGIME_MAX_SIMBOL + 1];
    int stanga;
    int dreapta;
} Nod;

typedef struct {
    Nod noduri[MAX_NODURI];
    int numar;
} TabelaSimboluri;

int ts_adauga(TabelaSimboluri *ts, const char *simbol);
const char *ts_simbol(const TabelaSimboluri *ts, int pozitie);
int ts_in_ordine(const TabelaSimboluri *ts, const char *simboluri[]);

#endif

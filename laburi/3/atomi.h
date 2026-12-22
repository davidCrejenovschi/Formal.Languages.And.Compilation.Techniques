#ifndef ATOMI_H
#define ATOMI_H

#define COD_ID 0
#define COD_CONST 1
#define COD_INEXISTENT -1
#define LUNGIME_MAX_ID 8

extern const char *TOTI_ATOMII[];
extern const int NUMAR_ATOMI;

int cod_atom(const char *atom);
int este_cuvant_rezervat(const char *atom);

#endif

#include <string.h>

#include "atomi.h"

const char *TOTI_ATOMII[] = {
    "ID", "CONST",
    "include", "iostream", "using", "namespace", "std", "int", "double",
    "struct", "main", "return", "if", "else", "while", "cin", "cout", "endl",
    "repeta", "panacand", "sfrepeta",
    "+", "-", "*", "/", "%", "=", "==", "!=",
    "<", "<=", ">", ">=", "<<", ">>", ".",
    "(", ")", "{", "}", ";", ",", "#",
};
const int NUMAR_ATOMI = sizeof(TOTI_ATOMII) / sizeof(TOTI_ATOMII[0]);

static const int PRIMUL_CUVANT = 2;
static const int ULTIMUL_CUVANT = 20;

int cod_atom(const char *atom) {
    for (int cod = 0; cod < NUMAR_ATOMI; cod++)
        if (strcmp(TOTI_ATOMII[cod], atom) == 0)
            return cod;
    return COD_INEXISTENT;
}

int este_cuvant_rezervat(const char *atom) {
    int cod = cod_atom(atom);
    return PRIMUL_CUVANT <= cod && cod <= ULTIMUL_CUVANT;
}

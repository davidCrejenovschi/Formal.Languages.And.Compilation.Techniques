#include <stdio.h>

#include "gramatica.h"
#include "lexic.h"

int main(int numar_argumente, char *argumente[]) {
    if (numar_argumente != 2) {
        printf("Utilizare: analizor program.cpp\n");
        return 1;
    }

    yyin = fopen(argumente[1], "r");
    if (yyin == NULL) {
        printf("Nu se poate deschide fisierul %s\n", argumente[1]);
        return 1;
    }
    int rezultat = yyparse();
    fclose(yyin);

    if (rezultat == 0 && numar_erori_lexicale == 0) {
        printf("Programul este corect din punct de vedere lexical si sintactic.\n");
        return 0;
    }
    printf("Programul nu este corect.\n");
    return 1;
}

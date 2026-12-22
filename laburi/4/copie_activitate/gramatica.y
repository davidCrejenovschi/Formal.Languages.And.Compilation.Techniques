%{
#include <stdio.h>
extern FILE *yyin;
int yylex(void);
static void yyerror(const char *mesaj);
%}

%glr-parser
%expect 52

%%

propozitie
    : palindrom
    ;

palindrom
    : mijloc
    | 'a' palindrom 'a'
    | 'b' palindrom 'b'
    | 'c' palindrom 'c'
    | 'd' palindrom 'd'
    | 'e' palindrom 'e'
    | 'f' palindrom 'f'
    | 'g' palindrom 'g'
    | 'h' palindrom 'h'
    | 'i' palindrom 'i'
    | 'j' palindrom 'j'
    | 'k' palindrom 'k'
    | 'l' palindrom 'l'
    | 'm' palindrom 'm'
    | 'n' palindrom 'n'
    | 'o' palindrom 'o'
    | 'p' palindrom 'p'
    | 'q' palindrom 'q'
    | 'r' palindrom 'r'
    | 's' palindrom 's'
    | 't' palindrom 't'
    | 'u' palindrom 'u'
    | 'v' palindrom 'v'
    | 'w' palindrom 'w'
    | 'x' palindrom 'x'
    | 'y' palindrom 'y'
    | 'z' palindrom 'z'
    ;

mijloc
    : '#'
    | litera '#'
    | '#' litera
    ;

litera
    : 'a' | 'b' | 'c' | 'd' | 'e' | 'f' | 'g' | 'h' | 'i' | 'j' | 'k' | 'l' | 'm'
    | 'n' | 'o' | 'p' | 'q' | 'r' | 's' | 't' | 'u' | 'v' | 'w' | 'x' | 'y' | 'z'
    ;

%%

static void yyerror(const char *mesaj) {
    (void) mesaj;
}

int main(int numar_argumente, char *argumente[]) {
    if (numar_argumente != 2) {
        printf("Utilizare: analizor propozitie.txt\n");
        return 1;
    }

    yyin = fopen(argumente[1], "r");
    if (yyin == NULL) {
        printf("Nu se poate deschide fisierul %s\n", argumente[1]);
        return 1;
    }
    int rezultat = yyparse();
    fclose(yyin);

    printf(rezultat == 0 ? "Propozitia este palindrom.\n" : "Propozitia nu este palindrom.\n");
    return rezultat;
}

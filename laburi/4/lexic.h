#ifndef LEXIC_H
#define LEXIC_H

#include <stdio.h>

extern FILE *yyin;
extern char *yytext;
extern int yylineno;
extern int coloana_atom;
extern int numar_erori_lexicale;

int yylex(void);

#endif

%option noyywrap yylineno nounput noinput nounistd never-interactive

%{
#include <limits.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>

#include "gramatica.h"
#include "lexic.h"

#define LUNGIME_MAX_ID 8
#define LUNGIME_MAX_NUMAR 10

int coloana_atom = 1;
int numar_erori_lexicale = 0;
static int coloana = 1;

static void actualizeaza_coloana(void) {
    coloana_atom = coloana;
    for (int i = 0; i < yyleng; i++)
        coloana = yytext[i] == '\n' ? 1 : coloana + 1;
}
#define YY_USER_ACTION actualizeaza_coloana();

static void eroare_lexicala(const char *format, ...) {
    numar_erori_lexicale++;
    printf("Eroare lexicala la linia %d, coloana %d: ", yylineno, coloana_atom);
    va_list argumente;
    va_start(argumente, format);
    vprintf(format, argumente);
    va_end(argumente);
    printf("\n");
}

static int identificator_valid(void) {
    if (yyleng <= LUNGIME_MAX_ID)
        return 1;
    eroare_lexicala("identificator prea lung (%d > %d caractere): '%s'", yyleng, LUNGIME_MAX_ID, yytext);
    return 0;
}

static int numar_valid(void) {
    if (yyleng <= LUNGIME_MAX_NUMAR && strtoll(yytext, NULL, 10) <= INT_MAX)
        return 1;
    eroare_lexicala("numar prea mare pentru int (maxim %d): '%s'", INT_MAX, yytext);
    return 0;
}
%}

LITERA          [a-zA-Z_]
CIFRA           [0-9]
ZECIMAL         0|[1-9]{CIFRA}*
NUMAR_INVALID   {CIFRA}({LITERA}|{CIFRA}|['.])*
IDENTIFICATOR   {LITERA}({LITERA}|{CIFRA})*

%%

[ \t\r\n]+                      ;
{ZECIMAL}                       { if (numar_valid()) return NUMAR; }
{NUMAR_INVALID}                 { eroare_lexicala("numar invalid: '%s'", yytext); }

"include"                       { return INCLUDE; }
"iostream"                      { return IOSTREAM; }
"using"                         { return USING; }
"namespace"                     { return NAMESPACE; }
"std"                           { return STD; }
"int"                           { return INT; }
"main"                          { return MAIN; }
"return"                        { return RETURN; }
"cin"                           { return CIN; }
"cout"                          { return COUT; }
"endl"                          { return ENDL; }

{IDENTIFICATOR}                 { if (identificator_valid()) return ID; }

"<<"                            { return INSERARE; }
">>"                            { return EXTRAGERE; }
[-+*=<>(){};,#]                 { return yytext[0]; }
.                               { eroare_lexicala("caracter invalid: '%s'", yytext); }
<<EOF>>                         { coloana_atom = coloana; return SFARSIT; }

%%

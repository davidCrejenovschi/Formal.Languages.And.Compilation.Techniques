%option noyywrap yylineno nounput noinput nounistd never-interactive

%{
#include <stdarg.h>
#include <stdio.h>

#include "gramatica.h"
#include "lexic.h"

#define LUNGIME_MAX_ID 8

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
%}

LITERA          [a-zA-Z_]
CIFRA           [0-9]
ZECIMAL         [1-9]({CIFRA}|'{CIFRA})*
OCTAL           0([0-7]|'[0-7])+
HEXA            0[xX][0-9a-fA-F]([0-9a-fA-F]|'[0-9a-fA-F])*
BINAR           0[bB][01]([01]|'[01])*
SUFIX           [uU](ll?|LL?|[zZ])?|ll?[uU]?|LL?[uU]?|[zZ][uU]?
INTREG          ({ZECIMAL}|{OCTAL}|{HEXA}|{BINAR}|0){SUFIX}?
REAL            (0|[1-9]{CIFRA}*)\.{CIFRA}+
REALA_INVALIDA  (0|[1-9]{CIFRA}*)\.
CONST_INVALIDA  {CIFRA}({LITERA}|{CIFRA}|['.])*
IDENTIFICATOR   {LITERA}({LITERA}|{CIFRA})*

%%

[ \t\r]+                        ;
\n                              ;
{REAL}|{INTREG}                 { return CONST; }
{REALA_INVALIDA}                { eroare_lexicala("constanta reala invalida: '%s'", yytext); }
{CONST_INVALIDA}                { eroare_lexicala("constanta invalida: '%s'", yytext); }

"include"                       { return INCLUDE; }
"iostream"                      { return IOSTREAM; }
"using"                         { return USING; }
"namespace"                     { return NAMESPACE; }
"std"                           { return STD; }
"int"                           { return INT; }
"double"                        { return DOUBLE; }
"struct"                        { return STRUCT; }
"main"                          { return MAIN; }
"return"                        { return RETURN; }
"if"                            { return IF; }
"else"                          { return ELSE; }
"while"                         { return WHILE; }
"cin"                           { return CIN; }
"cout"                          { return COUT; }
"endl"                          { return ENDL; }

{IDENTIFICATOR}                 { if (identificator_valid()) return ID; }

"=="                            { return EGAL; }
"!="                            { return DIFERIT; }
"<="                            { return MAI_MIC_EGAL; }
">="                            { return MAI_MARE_EGAL; }
"<<"                            { return INSERARE; }
">>"                            { return EXTRAGERE; }
[-+*/%=<>.(){};,#]              { return yytext[0]; }
.                               { eroare_lexicala("caracter invalid: '%s'", yytext); }
<<EOF>>                         { coloana_atom = coloana; return SFARSIT; }

%%

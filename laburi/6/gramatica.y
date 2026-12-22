%{
#include <stdio.h>
#include "lexic.h"
static void yyerror(const char *mesaj);
%}

%define parse.error custom
%define parse.lac full
%token SFARSIT 0 "sfarsitul fisierului"
%token ID "identificator" NUMAR "numar"
%token INCLUDE "include" IOSTREAM "iostream" USING "using" NAMESPACE "namespace" STD "std"
%token INT "int" MAIN "main" RETURN "return" CIN "cin" COUT "cout" ENDL "endl"
%token INSERARE "<<" EXTRAGERE ">>"

%%

program
    : antet "int" "main" '(' ')' '{' declaratii instructiuni "return" NUMAR ';' '}'
    ;

antet
    : '#' "include" '<' "iostream" '>' "using" "namespace" "std" ';'
    ;

declaratii
    : %empty
    | declaratii declaratie
    ;

declaratie
    : "int" lista_id ';'
    ;

lista_id
    : ID
    | lista_id ',' ID
    ;

instructiuni
    : %empty
    | instructiuni instr
    ;

instr
    : atribuire
    | citire
    | scriere
    ;

atribuire
    : ID '=' expresie ';'
    ;

citire
    : "cin" ">>" ID ';'
    ;

scriere
    : "cout" "<<" ID "<<" "endl" ';'
    ;

expresie
    : termen
    | expresie '+' termen
    | expresie '-' termen
    ;

termen
    : factor
    | termen '*' factor
    ;

factor
    : ID
    | NUMAR
    | '(' expresie ')'
    ;

%%

static void yyerror(const char *mesaj) {
    printf("Eroare la linia %d: %s\n", yylineno, mesaj);
}

static int este_categorie(yysymbol_kind_t simbol) {
    return simbol == YYSYMBOL_ID || simbol == YYSYMBOL_NUMAR || simbol == YYSYMBOL_YYEOF;
}

static void afiseaza_simbol(yysymbol_kind_t simbol) {
    const char *nume = yysymbol_name(simbol);
    printf(este_categorie(simbol) || nume[0] == '\'' ? "%s" : "'%s'", nume);
}

static void afiseaza_atom(yysymbol_kind_t atom) {
    afiseaza_simbol(atom);
    if (atom == YYSYMBOL_ID || atom == YYSYMBOL_NUMAR)
        printf(" '%s'", yytext);
}

static int yyreport_syntax_error(const yypcontext_t *context) {
    enum { MAX_ASTEPTATE = 8 };
    yysymbol_kind_t asteptate[MAX_ASTEPTATE];
    int numar = yypcontext_expected_tokens(context, asteptate, MAX_ASTEPTATE);

    printf("Eroare sintactica la linia %d, coloana %d: neasteptat ", yylineno, coloana_atom);
    afiseaza_atom(yypcontext_token(context));
    for (int i = 0; i < numar; i++) {
        printf(i == 0 ? ", se astepta " : " sau ");
        afiseaza_simbol(asteptate[i]);
    }
    printf("\n");
    return numar < 0 ? numar : 0;
}

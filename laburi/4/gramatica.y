%{
#include <stdio.h>
#include "lexic.h"
static void yyerror(const char *mesaj);
%}

%define parse.error custom
%define parse.lac full
%token SFARSIT 0 "sfarsitul fisierului"
%token ID "identificator" CONST "constanta"
%token INCLUDE "include" IOSTREAM "iostream" USING "using" NAMESPACE "namespace" STD "std"
%token INT "int" DOUBLE "double" STRUCT "struct" MAIN "main" RETURN "return"
%token IF "if" ELSE "else" WHILE "while" CIN "cin" COUT "cout" ENDL "endl"
%token EGAL "==" DIFERIT "!=" MAI_MIC_EGAL "<=" MAI_MARE_EGAL ">="
%token INSERARE "<<" EXTRAGERE ">>"

%%

program
    : antet structuri "int" "main" '(' ')' '{' declaratii instructiuni "return" CONST ';' '}'
    ;

antet
    : '#' "include" '<' "iostream" '>' "using" "namespace" "std" ';'
    ;

structuri
    : %empty
    | structuri decl_struct
    ;

decl_struct
    : "struct" ID '{' campuri '}' ';'
    ;

campuri
    : camp
    | campuri camp
    ;

camp
    : tip_simplu lista_id ';'
    ;

declaratii
    : %empty
    | declaratii declaratie
    ;

declaratie
    : tip lista_id ';'
    ;

tip
    : tip_simplu
    | ID
    ;

tip_simplu
    : "int"
    | "double"
    ;

lista_id
    : ID
    | lista_id ',' ID
    ;

instructiuni
    : %empty
    | instr instructiuni
    ;

instr
    : atribuire
    | citire
    | scriere
    | instr_if
    | instr_while
    ;

atribuire
    : variabila '=' expresie ';'
    ;

variabila
    : ID
    | ID '.' ID
    ;

citire
    : "cin" lista_citire ';'
    ;

lista_citire
    : ">>" variabila
    | lista_citire ">>" variabila
    ;

scriere
    : "cout" lista_scriere ';'
    ;

lista_scriere
    : "<<" element
    | lista_scriere "<<" element
    ;

element
    : expresie
    | "endl"
    ;

instr_if
    : "if" '(' conditie ')' bloc
    | "if" '(' conditie ')' bloc "else" bloc
    ;

instr_while
    : "while" '(' conditie ')' bloc
    ;

bloc
    : '{' instructiuni '}'
    ;

conditie
    : expresie op_relational expresie
    ;

op_relational
    : '<' | "<=" | '>' | ">=" | "==" | "!="
    ;

expresie
    : termen
    | expresie op_aditiv termen
    ;

op_aditiv
    : '+' | '-'
    ;

termen
    : factor
    | termen op_multiplicativ factor
    ;

op_multiplicativ
    : '*' | '/' | '%'
    ;

factor
    : variabila
    | CONST
    | '(' expresie ')'
    ;

%%

static void yyerror(const char *mesaj) {
    printf("Eroare la linia %d: %s\n", yylineno, mesaj);
}

static int este_categorie(yysymbol_kind_t simbol) {
    return simbol == YYSYMBOL_ID || simbol == YYSYMBOL_CONST || simbol == YYSYMBOL_YYEOF;
}

static void afiseaza_simbol(yysymbol_kind_t simbol) {
    const char *nume = yysymbol_name(simbol);
    printf(este_categorie(simbol) || nume[0] == '\'' ? "%s" : "'%s'", nume);
}

static void afiseaza_atom(yysymbol_kind_t atom) {
    afiseaza_simbol(atom);
    if (atom == YYSYMBOL_ID || atom == YYSYMBOL_CONST)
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

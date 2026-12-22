%option noyywrap yylineno nounput noinput nounistd never-interactive

%{
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "atomi.h"
#include "tabela_simboluri.h"

#define MAX_FIP 4096
#define MAX_ERORI 128
#define LUNGIME_MAX_MESAJ 127
#define LUNGIME_MAX_CALE 260

typedef struct {
    int cod;
    int pozitie;
} IntrareFip;

typedef struct {
    int linie;
    int coloana;
    char mesaj[LUNGIME_MAX_MESAJ + 1];
} Eroare;

static IntrareFip fip[MAX_FIP];
static int lungime_fip = 0;
static TabelaSimboluri ts_id;
static TabelaSimboluri ts_const;
static Eroare erori[MAX_ERORI];
static int numar_erori = 0;
static int coloana = 1;
static int coloana_atom = 1;

static void actualizeaza_coloana(void) {
    coloana_atom = coloana;
    for (int i = 0; i < yyleng; i++)
        coloana = yytext[i] == '\n' ? 1 : coloana + 1;
}
#define YY_USER_ACTION actualizeaza_coloana();

static void adauga_in_fip(int cod, int pozitie) {
    if (lungime_fip == MAX_FIP) {
        fprintf(stderr, "FIP este plin\n");
        exit(1);
    }
    fip[lungime_fip].cod = cod;
    fip[lungime_fip].pozitie = pozitie;
    lungime_fip++;
}

static void adauga_eroare(const char *format, ...) {
    if (numar_erori == MAX_ERORI)
        return;
    Eroare *eroare = &erori[numar_erori++];
    eroare->linie = yylineno;
    eroare->coloana = coloana_atom;
    va_list argumente;
    va_start(argumente, format);
    vsnprintf(eroare->mesaj, sizeof(eroare->mesaj), format, argumente);
    va_end(argumente);
}

static void adauga_cuvant(void) {
    if (este_cuvant_rezervat(yytext))
        adauga_in_fip(cod_atom(yytext), FARA_POZITIE);
    else if (yyleng > LUNGIME_MAX_ID)
        adauga_eroare("identificator prea lung (%d > %d caractere): '%s'", yyleng, LUNGIME_MAX_ID, yytext);
    else
        adauga_in_fip(COD_ID, ts_adauga(&ts_id, yytext));
}

static void adauga_constanta(void) {
    adauga_in_fip(COD_CONST, ts_adauga(&ts_const, yytext));
}

static void adauga_simbol(void) {
    adauga_in_fip(cod_atom(yytext), FARA_POZITIE);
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
{REAL}                          { adauga_constanta(); }
{INTREG}                        { adauga_constanta(); }
{REALA_INVALIDA}                { adauga_eroare("constanta reala invalida: '%s'", yytext); }
{CONST_INVALIDA}                { adauga_eroare("constanta invalida: '%s'", yytext); }
{IDENTIFICATOR}                 { adauga_cuvant(); }
"=="|"!="|"<="|">="|"<<"|">>"   { adauga_simbol(); }
[-+*/%=<>.(){};,#]              { adauga_simbol(); }
.                               { adauga_eroare("caracter invalid: '%s'", yytext); }

%%

static const char *atom_din_fip(const IntrareFip *intrare) {
    if (intrare->cod == COD_ID)
        return ts_simbol(&ts_id, intrare->pozitie);
    if (intrare->cod == COD_CONST)
        return ts_simbol(&ts_const, intrare->pozitie);
    return TOTI_ATOMII[intrare->cod];
}

static void afiseaza_fip(void) {
    printf("FIP\n");
    printf("%5s  %3s %3s  Atom\n", "Linie", "Cod", "Poz");
    for (int nr = 0; nr < lungime_fip; nr++)
        printf("%5d  %3d %3d  %s\n",
               nr + 1, fip[nr].cod, fip[nr].pozitie, atom_din_fip(&fip[nr]));
}

static void afiseaza_ts(const char *titlu, const TabelaSimboluri *ts) {
    printf("%s\n", titlu);
    printf("%5s  %-10s %3s %3s\n", "Linie", "Simbol", "St", "Dr");
    for (int nr = 0; nr < ts->numar; nr++) {
        const Nod *nod = &ts->noduri[nr];
        printf("%5d  %-10s %3d %3d\n", nr + 1, nod->simbol, nod->stanga, nod->dreapta);
    }
    const char *simboluri[MAX_NODURI];
    int numar = ts_in_ordine(ts, simboluri);
    printf("In ordine lexicografica: ");
    for (int i = 0; i < numar; i++)
        printf(i == 0 ? "%s" : ", %s", simboluri[i]);
    printf("\n");
}

static void afiseaza_erori(void) {
    if (numar_erori == 0) {
        printf("Programul este corect din punct de vedere lexical.\n");
        return;
    }
    printf("Erori lexicale: %d\n", numar_erori);
    for (int i = 0; i < numar_erori; i++)
        printf("  Eroare lexicala la linia %d, coloana %d: %s\n",
               erori[i].linie, erori[i].coloana, erori[i].mesaj);
}

static void scrie_fip(const char *cale) {
    FILE *fisier = fopen(cale, "w");
    for (int nr = 0; nr < lungime_fip; nr++)
        fprintf(fisier, "%3d %3d\n", fip[nr].cod, fip[nr].pozitie);
    fclose(fisier);
}

static void scrie_ts(const char *cale, const TabelaSimboluri *ts) {
    FILE *fisier = fopen(cale, "w");
    for (int nr = 0; nr < ts->numar; nr++) {
        const Nod *nod = &ts->noduri[nr];
        fprintf(fisier, "%-10s %3d %3d\n", nod->simbol, nod->stanga, nod->dreapta);
    }
    fclose(fisier);
}

static void cale_iesire(const char *sursa, const char *sufix, char *rezultat, size_t marime) {
    const char *nume = strrchr(sursa, '/');
    const char *nume_windows = strrchr(sursa, '\\');
    if (nume_windows > nume)
        nume = nume_windows;
    const char *punct = strrchr(nume ? nume : sursa, '.');
    size_t lungime = punct ? (size_t)(punct - sursa) : strlen(sursa);
    snprintf(rezultat, marime, "%.*s%s", (int)lungime, sursa, sufix);
}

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
    yylex();
    fclose(yyin);

    char fisier_fip[LUNGIME_MAX_CALE];
    char fisier_ts_id[LUNGIME_MAX_CALE];
    char fisier_ts_const[LUNGIME_MAX_CALE];
    cale_iesire(argumente[1], "_fip.txt", fisier_fip, sizeof(fisier_fip));
    cale_iesire(argumente[1], "_ts_id.txt", fisier_ts_id, sizeof(fisier_ts_id));
    cale_iesire(argumente[1], "_ts_const.txt", fisier_ts_const, sizeof(fisier_ts_const));
    scrie_fip(fisier_fip);
    scrie_ts(fisier_ts_id, &ts_id);
    scrie_ts(fisier_ts_const, &ts_const);

    afiseaza_fip();
    printf("\n");
    afiseaza_ts("TS identificatori", &ts_id);
    printf("\n");
    afiseaza_ts("TS constante", &ts_const);
    printf("\n");
    afiseaza_erori();
    printf("\nFisiere scrise: %s, %s, %s\n", fisier_fip, fisier_ts_id, fisier_ts_const);
    return 0;
}

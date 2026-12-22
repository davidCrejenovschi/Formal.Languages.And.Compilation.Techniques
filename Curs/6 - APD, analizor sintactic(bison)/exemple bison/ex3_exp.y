%{
#include <stdio.h>
#include <ctype.h>

int yylex();
int yyerror();
%}

%token DIGIT

%%
line : expr '\n'         { printf("OK\n");}
     ;
expr : expr '+' expr 
		| expr '*' expr 
		| DIGIT
     ;


%%
int yylex()
{
        int c;

        c = getchar();

        if (isdigit(c)) {
			return DIGIT;
        }
        return c;
}

int yyerror()
{
    printf("syntax error\n");
}

int main()
{
    yyparse();
	return 0;
}

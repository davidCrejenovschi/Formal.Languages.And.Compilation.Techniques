%{
#include <stdio.h>
int yylex();
int yyerror();
%}

%%
input :  /* secv. vida */
        | line '\n' input
        ;

line :
      | bindigit line
     ;

bindigit: 	'0'
			| '1'
		;
	 
%%
int yylex() {
        int c;
        c = getchar();
        return c;
}

int yyerror()
{
    printf("syntax error\n");
}

int main()
{
    if(0==yyparse()) printf("Result yyparse OK\n");
	return 0;
}

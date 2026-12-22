%{
#include <stdio.h>
int yylex();
int yyerror();
%}

%%
input : start '\n'
start :  'a' start 'b'
		| 'a' 'b'
        ;

	 
%%
int yylex() {
        int c;
        c = getchar();
        return c;
}

int yyerror()
{
    printf("Mymessage: syntax error\n");
}

int main()
{
    if(0==yyparse()) printf("Result yyparse OK\n");
	return 0;
}

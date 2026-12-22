%option noyywrap nounput noinput nounistd never-interactive

%{
#include <ctype.h>
%}

%%

[a-zA-Z]        { return tolower(yytext[0]); }
"#"             { return '#'; }
.|\n            ;

%%

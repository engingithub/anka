#include <libintl.h>
int main(void){
    char bad[1]={'x'};
    ngettext("file",bad,1);
    return 1;
}

/* TC212. One output-only transaction. Resolve color pairs to values here.
 * No WINDOW, screen pointer or guest address leaves protected C. */
#include <anka/screen.h>

int anka_screen_publish(int y,int x){
    int forced=anka_screen_forced();
    int rows=LINES;
    int cols=COLS;
    int r=0;
    int c;
    int style;
    int pair;
    int fg;
    int bg;
    int field;
    int mark;
    int scalar;
    if(forced==ERR || y<0 || y>=rows || x<0 || x>=cols)return ERR;
    if(syscall(44,1,rows,cols)!=0)return ERR;
    while(r<rows){
        c=0;
        while(c<cols){
            scalar=anka_screen_field(r,c,0);
            style=anka_screen_field(r,c,1);
            pair=style/2048;
            fg=anka_screen_pair(pair,0);
            bg=anka_screen_pair(pair,1);
            if(fg<0 || bg<0)return ERR;
            style=((style/256)&7)+fg*8+bg*2048;
            if(syscall(44,2,scalar,style)!=0)return ERR;
            field=2;
            mark=anka_screen_field(r,c,field);
            while(mark>0){
                if(syscall(44,3,mark,0)!=0)return ERR;
                field++;
                mark=anka_screen_field(r,c,field);
            }
            c++;
        }
        r++;
    }
    if(syscall(44,4+forced,y,x)!=0)return ERR;
    return OK;
}

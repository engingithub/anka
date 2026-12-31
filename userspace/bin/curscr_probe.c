#include <anka/screen.h>
#include <locale.h>

static int rows=2;
static int cols=5;
static int fail;
static int frames;
static int forced;
static int seen;
static int mode;

static int driver(int op,int y,int x,struct anka_reply *r){
    int full;
    if(op==fail)return ERR;
    if(op==AS_GEOMETRY){r->y=rows;r->x=cols;return OK;}
    if(op==AS_PRESENT){
        full=anka_screen_forced();
        if(full<0 || wrefresh(curscr)!=ERR || endwin()!=ERR || anka_screen_close()!=ERR)return ERR;
        if(full)forced++;
        frames++;
        seen=anka_screen_field(0,0,0);
        if(mode=='L')return OK;
        return anka_screen_publish(y,x);
    }
    if(op==AS_READ){r->code=KEY_RESIZE;return OK;}
    if(op==AS_END || op==AS_RESUME)return OK;
    return ERR;
}

int main(void){
    WINDOW *root;
    WINDOW *w;
    WINDOW *id;
#ifdef TC212_HOST
    mode=TC212_HOST;
#else
    char m[1];
    if(read_bytes(m,1)!=1)return 1;
    mode=m[0];
#endif
#ifdef TC212_DARWIN
    if(!setlocale(LC_CTYPE,"en_US.UTF-8"))return 2;
#else
    if(!setlocale(LC_CTYPE,"C.UTF-8"))return 2;
#endif
    if(curscr || wrefresh(curscr)!=ERR || anka_screen_forced()!=ERR)return 3;
    if(anka_screen_attach(driver,59,4,1)!=OK || initscr() || curscr)return 4;
    if(anka_screen_close()!=OK || anka_screen_attach(driver,120,4,1)!=OK)return 5;
    root=initscr();
    id=curscr;
    if(!root || !id || root==id || initscr())return 6;
    if(wnoutrefresh(id)!=ERR || wmove(id,0,0)!=ERR || delwin(id)!=ERR)return 7;
    if(waddch(id,'!')!=ERR || wgetch(id)!=ERR || wredrawln(id,0,1)!=ERR)return 8;
    if(anka_screen_publish(0,0)!=ERR || anka_screen_forced()!=ERR)return 9;
    if(mode=='D' || mode=='G'){
        if(wrefresh(id)!=ERR || doupdate()!=ERR)return 10;
        if(anka_screen_close()!=OK || curscr)return 11;
        return 42;
    }
    w=newwin(1,5,0,0);
    if(!w || start_color()!=OK || init_pair(1,COLOR_RED,COLOR_BLUE)!=OK)return 12;
    if(wattron(w,COLOR_PAIR(1)|A_BOLD)!=OK || waddch(w,'A')!=OK)return 13;
    if(wrefresh(w)!=OK || seen!='A' || forced || frames!=1)return 14;
    if(mvwaddnstr(w,0,0,"B\xe7\x95\x8c\xcc\x81",6)!=OK || wnoutrefresh(w)!=OK)return 15;
    if(mvwaddch(root,0,0,'R')!=OK || mvwaddch(w,0,0,'C')!=OK)return 16;
    fail=AS_PRESENT;
    if(wrefresh(id)!=ERR || frames!=1 || anka_screen_forced()!=ERR)return 17;
    fail=0;
    if(doupdate()!=OK || forced!=1 || seen!='B')return 18;
    if(doupdate()!=OK || forced!=1 || frames!=3)return 19;
    if(wrefresh(curscr)!=OK || forced!=2 || frames!=4 || seen!='B')return 20;
    if(anka_screen_field(0,1,0)!=30028 || anka_screen_field(0,2,0)!=0 ||
       anka_screen_field(0,1,2)!=769)return 21;
    if(delwin(w)!=OK || endwin()!=OK || wrefresh(id)!=ERR)return 22;
    if(mode=='L'){
        fail=AS_RESUME;
        if(refresh()!=ERR || !isendwin())return 23;
        fail=0;
        if(refresh()!=OK || id!=curscr)return 24;
        cols=4;
        if(wgetch(root)!=KEY_RESIZE || COLS!=4 || wrefresh(id)!=OK)return 25;
        cols=100;
        if(wgetch(root)!=ERR || COLS!=4 || wrefresh(id)!=OK)return 26;
        fail=AS_END;
        if(anka_screen_close()!=ERR || curscr!=id)return 27;
        fail=0;
    }
    if(anka_screen_close()!=OK || curscr || wrefresh(curscr)!=ERR)return 28;
    if(mode=='L'){
        cols=5;
        if(anka_screen_attach(driver,120,4,1)!=OK || !initscr() || !curscr)return 29;
        if(wrefresh(curscr)!=OK || seen!=' ' || anka_screen_close()!=OK || curscr)return 30;
    }
    return 42;
}

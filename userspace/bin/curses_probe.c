/* In-process deterministic screen driver. No terminal grants or host I/O. */
#include <anka/screen.h>
#include <locale.h>
#include <limits.h>
static int height=6;
static int width=12;
static int fail_op;
static int frames;
static int key;
static int wait_ms;
static int decode;
static int rejected;
static int driver(int op,int arg,int flags,struct anka_reply *r){
    if(op==fail_op)return ERR;
    if(op==AS_GEOMETRY){r->y=height;r->x=width;return OK;}
    if(op==AS_PRESENT){
        if(arg<0 || arg>=LINES || flags<0 || flags>=COLS)return ERR;
        if(anka_screen_close()==ERR && newwin(1,1,0,0)==0)rejected++;
        frames++;
        return OK;
    }
    if(op==AS_READ){
        wait_ms=arg;decode=flags;
        r->code=key;r->x=4;r->y=2;r->buttons=BUTTON1_CLICKED;
        return OK;
    }
    if(op==AS_SLEEP)return arg==20 ? OK : ERR;
    if(op==AS_CURSOR || op==AS_BEEP || op==AS_MOUSE || op==AS_END || op==AS_RESUME)return OK;
    return ERR;
}
int main(void){
    WINDOW *screen;
    WINDOW *w;
    WINDOW *cover;
    MEVENT event;
    int y=2;
    int x=4;
    mmask_t old=99;
#ifdef TC186_DARWIN_HOST
    if(setlocale(LC_CTYPE,"en_US.UTF-8")==0)return 1;
#else
    if(setlocale(LC_CTYPE,"C.UTF-8")==0)return 1;
#endif
    if(initscr()!=0 || anka_screen_attach(driver,575,16,2)!=OK)return 2;
    if(initscr()!=0 || anka_screen_close()!=OK)return 3;
    if(anka_screen_attach(driver,2048,16,2)!=OK || anka_screen_attach(driver,2048,16,2)!=ERR)return 4;
    screen=initscr();
    if(screen==0 || LINES!=6 || COLS!=12 || delwin(screen)!=ERR)return 5;
    if(newwin(1,1,-1,0)!=0 || newwin(INT_MAX,1,0,0)!=0 || newwin(1,2,0,11)!=0)return 6;
    w=newwin(3,8,1,2);
    if(w==0 || !has_colors() || start_color()!=OK || COLORS!=256)return 7;
    if(init_pair(16,1,2)!=ERR || init_pair(1,COLOR_RED,COLOR_BLUE)!=OK || anka_screen_pair(1,1)!=4)return 8;
    if(wattron(w,COLOR_PAIR(1)|A_BOLD)!=OK || waddstr(w,"A\xe7\x95\x8c\xcc\x81")!=OK)return 9;
    if(anka_screen_field(1,2,0)!=' ' || wnoutrefresh(w)!=OK || frames!=0)return 10;
    if(anka_screen_field(1,3,0)!=30028 || anka_screen_field(1,4,0)!=0 || anka_screen_field(1,3,2)!=769)return 11;
    if(anka_screen_field(1,3,1)!=(COLOR_PAIR(1)|A_BOLD) || wattroff(w,A_BOLD|COLOR_PAIR(1))!=OK)return 12;
    if(waddnstr(w,"\xe7\x95\x8c",2)!=ERR || waddstr(w,"\xff")!=ERR)return 13;
    if(mvwaddch(w,0,2,'Q')!=OK || wrefresh(w)!=OK || anka_screen_field(1,3,0)!=' ')return 14;
    if(wmove(w,3,0)!=ERR || mvwaddstr(w,1,0,"abc")!=OK || wscrl(w,1)!=ERR)return 15;
    if(scrollok(w,TRUE)!=OK || wscrl(w,1)!=OK || wnoutrefresh(w)!=OK || anka_screen_field(1,2,0)!='a')return 16;
    if(wscrl(w,-1)!=OK || wredrawln(w,1,1)!=OK || anka_screen_field(2,2,0)!='a')return 17;
    if(mvwprintw(w,0,0,"%*s",3,"X")!=OK || wprintw(w,"!")!=OK || wrefresh(w)!=OK)return 18;
    if(anka_screen_field(1,4,0)!='X' || anka_screen_field(1,5,0)!='!')return 19;
    fail_op=AS_PRESENT;
    if(doupdate()!=ERR)return 20;
    fail_op=0;
    if(doupdate()!=OK || frames!=rejected || frames!=3)return 21;
    if(!wenclose(w,y,x) || !wmouse_trafo(w,&y,&x,FALSE) || y!=1 || x!=2)return 22;
    if(!wmouse_trafo(w,&y,&x,TRUE) || y!=2 || x!=4)return 23;
    if(mousemask(ALL_MOUSE_EVENTS,&old)!=ALL_MOUSE_EVENTS || old!=0 || mouseinterval(50)!=166)return 24;
    key=KEY_MOUSE;
    if(wgetch(w)!=KEY_MOUSE || getmouse(&event)!=OK || event.x!=4 || event.bstate!=BUTTON1_CLICKED || getmouse(&event)!=ERR)return 25;
    if(halfdelay(0)!=ERR || halfdelay(8)!=OK || keypad(w,TRUE)!=OK)return 26;
    key=KEY_UP;
    if(wgetch(w)!=KEY_UP || wait_ms!=800 || !decode || nodelay(w,TRUE)!=OK || wgetch(w)!=KEY_UP || wait_ms!=0)return 27;
    if(ungetch(127)!=OK || ungetch(128)!=ERR || wgetch(w)!=127)return 28;
    if(raw()!=OK || nonl()!=OK || noecho()!=OK || typeahead(-1)!=OK || beep()!=OK || napms(20)!=OK || curs_set(0)!=1)return 29;
    key=KEY_RESIZE;width=INT_MAX;
    if(wgetch(w)!=ERR || COLS!=12)return 30;
    width=6;
    if(wgetch(w)!=KEY_RESIZE || COLS!=6 || wmove(w,0,0)!=ERR || delwin(w)!=OK)return 31;
    if(endwin()!=OK || !isendwin() || doupdate()!=ERR)return 32;
    fail_op=AS_RESUME;
    if(refresh()!=ERR || !isendwin())return 33;
    fail_op=0;height=4;
    if(refresh()!=OK || LINES!=4 || isendwin())return 34;
    cover=newwin(0,0,0,0);
    if(cover==0 || mvwaddnstr(cover,0,1,"xyz",2)!=OK || wclrtoeol(cover)!=OK)return 35;
    if(waddch(cover,'!')!=OK || wrefresh(cover)!=OK || anka_screen_field(0,3,0)!='!')return 36;
    if(mvwprintw(cover,1,0,"%*zd",3,(long)12)!=OK || wrefresh(cover)!=OK ||
       anka_screen_field(1,1,0)!='1' || anka_screen_field(1,2,0)!='2')return 37;
    if(mvwaddch(cover,0,0,'P')!=OK || wredrawln(cover,1,1)!=OK || anka_screen_field(0,0,0)=='P')return 38;
    if(wredrawln(cover,3,2)!=ERR || wmove(cover,0,0)!=OK || waddstr(cover,"e\xcc\x81\xcc\x81")!=OK ||
       waddstr(cover,"\xcc\x81")!=ERR)return 39;
    key=KEY_F0;
    if(keypad(cover,TRUE)!=OK || wgetch(cover)!=ERR)return 40;
    key=KEY_MOUSE;
    if(mousemask(0,0)!=0 || wgetch(cover)!=ERR || getmouse(&event)!=ERR)return 41;
    fail_op=AS_END;
    if(endwin()!=ERR || isendwin())return 43;
    fail_op=0;
    if(anka_screen_close()!=OK || anka_screen_close()!=ERR || LINES!=0)return 44;
    if(anka_screen_attach(driver,192,2,2)!=OK || initscr()==0 || newwin(1,1,0,0)!=0)return 45;
    if(anka_screen_close()!=OK)return 46;
    return 42;
}

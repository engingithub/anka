/* TC186. Cooperative, single-context nano screen. The driver has only
 * ordinary C call authority. The terminal service authenticates its own
 * grants independently. Neither geometry nor a key is an authority. */
#include <anka/screen.h>
#include <limits.h>
#include <stdlib.h>
#include <wchar.h>
#include <stdio.h>
#include <stdarg.h>

struct anka_window {
    int rows, cols, top, left, y, x;
    int style, scroll, poll, keys, words;
    int *cells;
    WINDOW *next;
};

static anka_driver backend;
static WINDOW *windows;
static WINDOW *root;
/* Never use the writable public symbol as the authority or a list node. */
WINDOW *curscr=0;
static WINDOW *physical;
static int presenting, force_pending;
static int *stage;
static int *palette;
static int available, stride, pairs, rows, cols;
static int busy, suspended, colorful, cy, cx;
static int visibility, delay, pending, pushed, interval, mouse_ready;
static mmask_t buttons;
static MEVENT mouse;

int anka_lines(void){return rows;}
int anka_cols(void){return cols;}
int anka_colors(void){return colorful ? 256 : 0;}

static int dispatch(int op,int a,int b,struct anka_reply *reply){
    int result;
    if(busy || backend==0)return ERR;
    busy=1;
    result=backend(op,a,b,reply);
    busy=0;
    return result==OK ? OK : ERR;
}
static int control(int op,int a,int b){
    struct anka_reply reply={0};
    return dispatch(op,a,b,&reply);
}
static int active(void){return !busy && root!=0 && !suspended;}
static int member(WINDOW *w){
    WINDOW *p=windows;
    while(p!=0){
        if(p==w)return 1;
        p=p->next;
    }
    return 0;
}
static int live(WINDOW *w){
    return active() && member(w) && w->top<=rows-w->rows && w->left<=cols-w->cols;
}
static int inside(int y,int x,int height,int width){
    return y>=0 && x>=0 && y<height && x<width;
}
int anka_screen_attach(anka_driver driver,int words,int count,int marks){
    if(busy || backend!=0 || driver==0 || words<=0 || (size_t)words>INT_MAX/sizeof(int)
       || count<2 || count>INT_MAX/2048 || marks<0 || marks>words-2)return ERR;
    palette=calloc(count,2*sizeof(int));
    if(palette==0)return ERR;
    palette[0]=COLOR_WHITE;
    available=words;
    stride=2+marks;
    pairs=count;
    backend=driver;
    visibility=1;
    delay=-1;
    interval=166;
    return OK;
}
static int extent(int h,int w){
    if(h<1 || w<1 || h>available/stride/w)return 0;
    return h*w*stride;
}
static int *plane(int words){
    int *p=calloc(words,sizeof(int));
    int i=0;
    if(p==0)return 0;
    while(i<words){p[i]=' '; i+=stride;}
    return p;
}
/* Reserve the replacement while the old frame is still live. */
static int geometry(void){
    struct anka_reply reply={0};
    int n;
    int *next;
    int *scratch;
    if(dispatch(AS_GEOMETRY,0,0,&reply)!=OK)return ERR;
    if(rows>0 && reply.y==rows && reply.x==cols)return OK;
    n=extent(reply.y,reply.x);
    if(n==0 || n>available/2)return ERR;
    next=plane(n);
    if(next==0)return ERR;
    scratch=plane(n);
    if(scratch==0){free(next);return ERR;}
    if(suspended && control(AS_RESUME,0,0)!=OK){
        free(scratch);free(next);return ERR;
    }
    if(stage!=0){
        available+=2*root->words;
        free(stage);
        free(root->cells);
    }
    stage=next;
    root->cells=scratch;
    available-=2*n;
    root->words=n;
    rows=reply.y;
    cols=reply.x;
    root->rows=rows;
    root->cols=cols;
    root->x=0;root->y=0;
    cx=0;cy=0;
    mouse_ready=0;
    suspended=0;
    return OK;
}
WINDOW *initscr(void){
    if(busy || backend==0 || root!=0)return 0;
    root=calloc(1,sizeof(WINDOW));
    if(root==0)return 0;
    root->cells=0;root->next=0;
    physical=calloc(1,sizeof(WINDOW));
    if(physical==0){free(root);root=0;return 0;}
    if(geometry()!=OK){
        free(physical);physical=0;free(root);root=0;return 0;
    }
    curscr=physical;
    windows=root;
    return root;
}
WINDOW *newwin(int h,int w,int y,int x){
    WINDOW *p;
    int n;
    if(!active() || !inside(y,x,rows,cols))return 0;
    if(h==0)h=rows-y;
    if(w==0)w=cols-x;
    if(h>rows-y || w>cols-x)return 0;
    n=extent(h,w);
    if(n==0)return 0;
    p=calloc(1,sizeof(WINDOW));
    if(p==0)return 0;
    p->cells=plane(n);
    if(p->cells==0){free(p);return 0;}
    p->top=y;p->left=x;p->rows=h;p->cols=w;p->words=n;
    p->next=windows;windows=p;
    available-=n;
    return p;
}
int delwin(WINDOW *w){
    WINDOW *p=windows;
    WINDOW *prev=0;
    if(busy || w==0 || w==root)return ERR;
    while(p!=0 && p!=w){prev=p;p=p->next;}
    if(p==0)return ERR;
    if(prev==0)windows=w->next;
    else prev->next=w->next;
    available+=w->words;
    free(w->cells);free(w);
    return OK;
}
int endwin(void){
    if(!active() || control(AS_END,0,0)!=OK)return ERR;
    suspended=1;
    return OK;
}
int isendwin(void){return suspended;}
int anka_screen_close(void){
    WINDOW *p;
    if(busy || backend==0)return ERR;
    if(active() && endwin()!=OK)return ERR;
    curscr=0;
    if(physical!=0)free(physical);
    physical=0;force_pending=0;
    while(windows!=0){
        p=windows;windows=p->next;
        free(p->cells);free(p);
    }
    if(stage!=0)free(stage);
    free(palette);
    root=0;stage=0;palette=0;backend=0;
    rows=0;cols=0;cy=0;cx=0;suspended=0;colorful=0;
    pending=0;mouse_ready=0;buttons=0;
    return OK;
}
int anka_screen_field(int y,int x,int field){
    if(!inside(y,x,rows,cols) || field<0 || field>=stride)return ERR;
    return stage[(y*cols+x)*stride+field];
}
int anka_screen_pair(int pair,int background){
    if(palette==0 || pair<0 || pair>=pairs || background<0 || background>1)return ERR;
    return palette[2*pair+background];
}
int has_colors(void){return active();}
int start_color(void){
    if(!active())return ERR;
    colorful=1;return OK;
}
int init_pair(int pair,int fg,int bg){
    if(!active() || !colorful || pair<=0 || pair>=pairs || !inside(fg,bg,256,256))return ERR;
    palette[2*pair]=fg;palette[2*pair+1]=bg;
    return OK;
}
int wattron(WINDOW *w,int attrs){
    if(!live(w) || attrs<0 || attrs/2048>=pairs || (attrs&255)!=0)return ERR;
    if(attrs>=2048)w->style&=2047;
    w->style|=attrs;
    return OK;
}
int wattroff(WINDOW *w,int attrs){
    if(!live(w) || attrs<0 || attrs/2048>=pairs)return ERR;
    if(attrs>=2048)w->style&=2047;
    w->style&=~attrs;
    return OK;
}
int wmove(WINDOW *w,int y,int x){
    if(!live(w) || !inside(y,x,w->rows,w->cols))return ERR;
    w->y=y;w->x=x;return OK;
}
static void blank(int *p,int at){
    int i=1;
    p[at]=' ';
    while(i<stride){p[at+i]=0;i++;}
}
/* A zero base is the trailing column of a wide scalar. */
static void erase_cell(int *p,int at,int x,int width){
    if(x>0 && p[at]==0)blank(p,at-stride);
    if(x+1<width && p[at+stride]==0)blank(p,at+stride);
    blank(p,at);
}
int wclrtoeol(WINDOW *w){
    int x;
    if(!live(w))return ERR;
    x=w->x;
    while(x<w->cols){
        erase_cell(w->cells,(w->y*w->cols+x)*stride,x,w->cols);
        x++;
    }
    return OK;
}
int scrollok(WINDOW *w,int on){
    if(!live(w))return ERR;
    w->scroll=on!=0;return OK;
}
int wscrl(WINDOW *w,int lines){
    int i=0;
    int amount;
    if(!live(w) || !w->scroll)return ERR;
    if(lines>w->rows)lines=w->rows;
    if(lines< -w->rows)lines= -w->rows;
    amount=lines*w->cols*stride;
    if(amount>0){
        while(i<w->words-amount){w->cells[i]=w->cells[i+amount];i++;}
        while(i<w->words){blank(w->cells,i);i+=stride;}
    }else if(amount<0){
        i=w->words;
        while(i> -amount){i--;w->cells[i]=w->cells[i+amount];}
        while(i>0){i-=stride;blank(w->cells,i);}
    }
    return OK;
}
static int advance_line(WINDOW *w){
    if(w->y+1<w->rows)w->y++;
    else if(wscrl(w,1)!=OK){w->x=w->cols-1;return ERR;}
    w->x=0;return OK;
}
static int put_scalar(WINDOW *w,int value,int width,int style){
    int at;
    int i;
    if(width<0 || width>2 || width>w->cols)return ERR;
    if(width==0){
        at=(w->y*w->cols+w->x)*stride;
        if(at==0)return ERR;
        at-=stride;
        if(w->cells[at]==0)at-=stride;
        if(at<0)return ERR;
        i=2;
        while(i<stride && w->cells[at+i]!=0)i++;
        if(i==stride)return ERR;
        w->cells[at+i]=value;return OK;
    }
    if(w->x+width>w->cols){
        wclrtoeol(w);
        if(advance_line(w)!=OK)return ERR;
    }
    at=(w->y*w->cols+w->x)*stride;
    erase_cell(w->cells,at,w->x,w->cols);
    if(width==2){
        erase_cell(w->cells,at+stride,w->x+1,w->cols);
        w->cells[at+stride]=0;
        w->cells[at+stride+1]=style;
    }
    w->cells[at]=value;w->cells[at+1]=style;
    w->x+=width;
    if(w->x==w->cols)return advance_line(w);
    return OK;
}
int waddch(WINDOW *w,int ch){
    int style;
    if(!live(w) || ch<0 || ch/2048>=pairs)return ERR;
    style=w->style;
    if(ch>=2048)style&=2047;
    style|=ch&~255;
    ch&=255;
    if(ch=='\n'){wclrtoeol(w);return advance_line(w);}
    if(ch=='\r'){w->x=0;return OK;}
    if(ch=='\b'){if(w->x>0)w->x--;return OK;}
    if(ch<32 || ch>=127)return ERR;
    return put_scalar(w,ch,1,style);
}
int waddnstr(WINDOW *w,const char *text,int bytes){
    mbstate_t state={0};
    wchar_t scalar=0;
    size_t n;
    if(!live(w) || text==0)return ERR;
    while(bytes!=0 && *text!=0){
        if((unsigned char)*text<128){
            if(waddch(w,*text)!=OK)return ERR;
            n=1;
        }else{
            n=mbrtowc(&scalar,text,bytes<0 ? 4 : bytes,&state);
            if(n==0 || n>4)return ERR;
            if(put_scalar(w,scalar,wcwidth(scalar),w->style)!=OK)return ERR;
        }
        text+=n;
        if(bytes>0)bytes-=n;
    }
    return OK;
}
int waddstr(WINDOW *w,const char *s){return waddnstr(w,s,-1);}
int mvwaddch(WINDOW *w,int y,int x,int c){
    if(wmove(w,y,x)!=OK)return ERR;
    return waddch(w,c);
}
int mvwaddnstr(WINDOW *w,int y,int x,const char *s,int n){
    if(wmove(w,y,x)!=OK)return ERR;
    return waddnstr(w,s,n);
}
int mvwaddstr(WINDOW *w,int y,int x,const char *s){return mvwaddnstr(w,y,x,s,-1);}

static int print_window(WINDOW *w,const char *fmt,va_list ap){
    int count;
    int result=ERR;
    int capacity;
    char *text;
    if(!live(w) || fmt==0 || w->words>(INT_MAX-1)/4)return ERR;
    /* At most four UTF-8 bytes per scalar in the window's storage. */
    capacity=w->words*4+1;
    text=malloc(capacity);
    if(text==0)return ERR;
    count=vsnprintf(text,capacity,fmt,ap);
    if(count>=0 && count<capacity)result=waddnstr(w,text,count);
    free(text);return result;
}
int wprintw(WINDOW *w,const char *fmt,...){
    va_list ap;
    int result;
    va_start(ap,fmt);
    result=print_window(w,fmt,ap);
    va_end(ap);
    return result;
}
int mvwprintw(WINDOW *w,int y,int x,const char *fmt,...){
    va_list ap;
    int result;
    if(wmove(w,y,x)!=OK)return ERR;
    va_start(ap,fmt);
    result=print_window(w,fmt,ap);
    va_end(ap);
    return result;
}
static int stage_rows(WINDOW *w,int first,int count){
    int y=first;
    int at;
    int i;
    while(y<first+count){
        at=((y+w->top)*cols+w->left)*stride;
        /* When a window clips a wide scalar, clear its outside half. */
        if(w->left>0 && stage[at]==0)blank(stage,at-stride);
        if(w->left+w->cols<cols && stage[at+w->cols*stride]==0)blank(stage,at+w->cols*stride);
        i=0;
        while(i<w->cols*stride){
            stage[at+i]=w->cells[y*w->cols*stride+i];i++;
        }
        y++;
    }
    cy=w->top+w->y;cx=w->left+w->x;
    return OK;
}
int wnoutrefresh(WINDOW *w){
    if(!live(w))return ERR;
    return stage_rows(w,0,w->rows);
}
int anka_screen_forced(void){
    if(!busy || !presenting)return ERR;
    return force_pending;
}
int doupdate(void){
    int result;
    if(!active())return ERR;
    presenting=1;
    result=control(AS_PRESENT,cy,cx);
    presenting=0;
    if(result==OK)force_pending=0;
    return result;
}
int wrefresh(WINDOW *w){
    /* Preserve the composed stage and its cursor. A rejected full redraw
       remains pending until the driver acknowledges a complete frame. */
    if(active() && w==physical){
        force_pending=1;
        return doupdate();
    }
    if(wnoutrefresh(w)!=OK)return ERR;
    return doupdate();
}
int refresh(void){
    if(busy || root==0)return ERR;
    if(suspended){
        if(geometry()!=OK)return ERR;
        if(suspended && control(AS_RESUME,0,0)!=OK)return ERR;
        suspended=0;
    }
    return wrefresh(root);
}
int wredrawln(WINDOW *w,int first,int count){
    if(!live(w) || first<0 || count<1 || first>w->rows-count)return ERR;
    return stage_rows(w,first,count);
}
int beep(void){return active() ? control(AS_BEEP,0,0) : ERR;}
int napms(int ms){return !busy && ms>=0 ? control(AS_SLEEP,ms,0) : ERR;}
int curs_set(int mode){
    int old=visibility;
    if(!active() || mode<0 || mode>2 || control(AS_CURSOR,mode,0)!=OK)return ERR;
    visibility=mode;return old;
}
/* Driver contract is byte exact, no echo, no typeahead interruption. */
int raw(void){
    if(!active())return ERR;
    delay=-1;return OK;
}
int noecho(void){return active() ? OK : ERR;}
int nonl(void){return active() ? OK : ERR;}
int typeahead(int fd){return active() && fd== -1 ? OK : ERR;}
int halfdelay(int tenths){
    if(!active() || tenths<1 || tenths>255)return ERR;
    delay=tenths*100;return OK;
}
int keypad(WINDOW *w,int on){
    if(!live(w))return ERR;
    w->keys=on!=0;return OK;
}
int nodelay(WINDOW *w,int on){
    if(!live(w))return ERR;
    w->poll=on!=0;return OK;
}
int ungetch(int code){
    if(!active() || pending || code<0)return ERR;
    pending=1;pushed=code;return OK;
}
int wgetch(WINDOW *w){
    struct anka_reply reply={0};
    if(!live(w))return ERR;
    if(pending){pending=0;return pushed;}
    if(dispatch(AS_READ,w->poll ? 0 : delay,w->keys,&reply)!=OK)return ERR;
    if(reply.code==KEY_MOUSE){
        if(mouse_ready || !inside(reply.y,reply.x,rows,cols) || reply.buttons==0
           || (reply.buttons&buttons)!=reply.buttons)return ERR;
        mouse.y=reply.y;mouse.x=reply.x;mouse.bstate=reply.buttons;
        mouse_ready=1;
    }else if(reply.code==KEY_RESIZE){
        if(geometry()!=OK)return ERR;
    }else if(reply.code<0 || (reply.code>255 && !w->keys) ||
             (reply.code>KEY_UP && reply.code<=KEY_F0) || reply.code>KEY_F(63))return ERR;
    return reply.code;
}
mmask_t mousemask(mmask_t mask,mmask_t *previous){
    mmask_t selected=mask&ALL_MOUSE_EVENTS;
    if(!active() || control(AS_MOUSE,selected,interval)!=OK)return 0;
    if(previous!=0)*previous=buttons;
    buttons=selected;
    mouse_ready=0;
    return buttons;
}
int mouseinterval(int ms){
    int old=interval;
    if(!active() || ms<0 || control(AS_MOUSE,buttons,ms)!=OK)return ERR;
    interval=ms;return old;
}
int getmouse(MEVENT *out){
    if(!active() || out==0 || !mouse_ready)return ERR;
    *out=mouse;mouse_ready=0;return OK;
}
int wenclose(WINDOW *w,int y,int x){
    return live(w) && y>=w->top && x>=w->left && y<w->top+w->rows && x<w->left+w->cols;
}
int wmouse_trafo(WINDOW *w,int *y,int *x,int to_screen){
    if(!live(w) || y==0 || x==0 || y==x)return FALSE;
    if(to_screen){
        if(!inside(*y,*x,w->rows,w->cols))return FALSE;
        *y+=w->top;*x+=w->left;
    }else{
        if(!wenclose(w,*y,*x))return FALSE;
        *y-=w->top;*x-=w->left;
    }
    return TRUE;
}

#ifndef ANKA_CURSES_H
#define ANKA_CURSES_H 1
#include <stdio.h>
/* TC186 nano subset. Window identities are protected object pointers.
 * Key codes are local to this interface. Bytes occupy 0..255. */
typedef struct anka_window WINDOW;
/* TC212. Full redraw identity only. No window mutation or terminal grant. */
extern WINDOW *curscr;
typedef unsigned long mmask_t;
typedef struct anka_mouse { int x; int y; mmask_t bstate; } MEVENT;
#define TRUE 1
#define FALSE 0
#define OK 0
#define ERR (-1)
#define NCURSES_MOUSE_VERSION 2
#define BUTTON1_RELEASED 1UL
#define BUTTON1_CLICKED 2UL
#define BUTTON4_PRESSED 4UL
#define BUTTON5_PRESSED 8UL
#define ALL_MOUSE_EVENTS 15UL
#define KEY_F0 320
#define KEY_F(n) (KEY_F0 + (n))
#define KEY_A1 256
#define KEY_A3 257
#define KEY_B2 258
#define KEY_BACKSPACE 259
#define KEY_BEG 260
#define KEY_BTAB 261
#define KEY_C1 262
#define KEY_C3 263
#define KEY_CANCEL 264
#define KEY_DC 265
#define KEY_DOWN 266
#define KEY_END 267
#define KEY_ENTER 268
#define KEY_EOL 269
#define KEY_HOME 270
#define KEY_IC 271
#define KEY_LEFT 272
#define KEY_MOUSE 273
#define KEY_NPAGE 274
#define KEY_PPAGE 275
#define KEY_RESIZE 276
#define KEY_RIGHT 277
#define KEY_SBEG 278
#define KEY_SCANCEL 279
#define KEY_SDC 280
#define KEY_SDOWN 281
#define KEY_SEND 282
#define KEY_SF 283
#define KEY_SHOME 284
#define KEY_SIC 285
#define KEY_SLEFT 286
#define KEY_SNEXT 287
#define KEY_SPREVIOUS 288
#define KEY_SR 289
#define KEY_SRIGHT 290
#define KEY_SSUSPEND 291
#define KEY_SUP 292
#define KEY_SUSPEND 293
#define KEY_UP 294

#define A_NORMAL 0
#define A_BOLD 256
#define A_REVERSE 512
#define A_ITALIC 1024
#define COLOR_PAIR(n) ((n) * 2048)
#define COLOR_BLACK 0
#define COLOR_RED 1
#define COLOR_GREEN 2
#define COLOR_YELLOW 3
#define COLOR_BLUE 4
#define COLOR_MAGENTA 5
#define COLOR_CYAN 6
#define COLOR_WHITE 7
int anka_lines(void);
int anka_cols(void);
int anka_colors(void);
#define LINES (anka_lines())
#define COLS (anka_cols())
#define COLORS (anka_colors())
WINDOW *initscr(void);
WINDOW *newwin(int rows,int cols,int y,int x);
int delwin(WINDOW *w);
int endwin(void);
int isendwin(void);
int refresh(void);
int doupdate(void);
int wnoutrefresh(WINDOW *w);
int wrefresh(WINDOW *w);
int wredrawln(WINDOW *w,int first,int count);
int wmove(WINDOW *w,int y,int x);
int wclrtoeol(WINDOW *w);
int scrollok(WINDOW *w,int on);
int wscrl(WINDOW *w,int lines);
int waddch(WINDOW *w,int ch);
int waddnstr(WINDOW *w,const char *text,int bytes);
int waddstr(WINDOW *w,const char *text);
int mvwaddch(WINDOW *w,int y,int x,int ch);
int mvwaddnstr(WINDOW *w,int y,int x,const char *text,int bytes);
int mvwaddstr(WINDOW *w,int y,int x,const char *text);
int wprintw(WINDOW *w,const char *format,...);
int mvwprintw(WINDOW *w,int y,int x,const char *format,...);
int wattron(WINDOW *w,int attrs);
int wattroff(WINDOW *w,int attrs);
int has_colors(void);
int start_color(void);
int init_pair(int pair,int fg,int bg);
int raw(void);
int nonl(void);
int noecho(void);
int typeahead(int fd);
int keypad(WINDOW *w,int on);
int nodelay(WINDOW *w,int on);
int halfdelay(int tenths);
int wgetch(WINDOW *w);
int ungetch(int code);
int curs_set(int visibility);
int beep(void);
int napms(int ms);
mmask_t mousemask(mmask_t mask,mmask_t *previous);
int mouseinterval(int ms);
int getmouse(MEVENT *out);
int wenclose(WINDOW *w,int y,int x);
int wmouse_trafo(WINDOW *w,int *y,int *x,int to_screen);
#endif

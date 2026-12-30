#include <anka/screen_terminal.h>
#include <anka/terminal.h>

int anka_screen_terminal_read(int wait_ms,int keypad_mode,int interruptible,
                              struct anka_reply *reply,int *kind){
    struct anka_terminal_result result;
    int status;
    if(wait_ms!= -1 || reply==0 || kind==0)return ERR;
    status=anka_terminal_read(interruptible,&result);
    if(status!=1)return status;
    *kind=result.kind;
    if(result.kind!=ANKA_TERMINAL_VALUE)return 1;
    /* The byte stream is already decoded by the service when keypad is on.
       Mouse requires a separate coordinate receipt. Never invent one. */
    if(result.value>255 && (!keypad_mode || result.value==KEY_MOUSE ||
       (result.value>KEY_UP && result.value<=KEY_F0) || result.value>KEY_F(63)))return ERR;
    reply->code=result.value;
    return 1;
}

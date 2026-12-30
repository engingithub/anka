/* Host diagnostic only. Emulate the nonlocal transfer and a broken return. */
#include <setjmp.h>
static jmp_buf terminal;
static int broken;
static int64_t captured;
static int writes_at_exit;
static int write_attempts;
void tc_exit(int64_t);
void tc_abort(void){longjmp(terminal,2);}
static int64_t terminal_trap(int64_t status,int64_t a,int64_t b){
    if(a || b)longjmp(terminal,3);
    captured=status;
    writes_at_exit=write_attempts;
    if(broken)return -1;
    longjmp(terminal,1);
}
int native_exit(int64_t status,int should_return){
    broken=should_return;
    switch(setjmp(terminal)){case 1:return 1;case 2:return 2;case 3:return 3;}
    tc_exit(status);
    return 0;
}
int64_t native_status(void){return captured;}
int native_attempts(void){return writes_at_exit;}

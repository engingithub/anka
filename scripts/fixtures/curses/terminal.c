/* Same trusted scalar descriptor as SA148. The runner interrupts an
 * outstanding real read. The screen adapter must leave the key untouched. */
#include <anka/screen_terminal.h>
#include <anka/terminal.h>
static int interrupts;
static void interrupt(int label){
    if(label==SIGINT)interrupts++;
}
int main(void){
    char data[64];
    unsigned long fields[8];
    int i;
    int j;
    int kind=0;
    struct anka_terminal_binding b;
    struct sigaction act;
    struct anka_reply r={0};
    if(read_bytes(data,64)!=64)return 1;
    for(i=0;i<8;i++){
        fields[i]=0;
        for(j=0;j<8;j++){
            fields[i]|=((unsigned long)(unsigned char)data[8*i+j])<<(8*j);
        }
    }
    b.epoch=fields[0];b.source_slot=fields[1];b.source_generation=fields[2];
    b.geometry=fields[3];b.attention=fields[4];b.wake=fields[5];
    b.request=fields[6];b.result=fields[7];
    if(anka_signal_configure(1000UL)<0)return 2;
    act.sa_handler=interrupt;act.sa_mask=0;act.sa_flags=0;
    if(sigaction(SIGINT,&act,0)<0 || anka_terminal_bind(&b)<0)return 3;
    r.code=77;
    if(anka_screen_terminal_read(0,1,1,&r,&kind)!=ERR)return 4;
    if(anka_screen_terminal_read(-1,1,1,&r,&kind)!=1)return 5;
    if(kind!=ANKA_TERMINAL_INTERRUPTED || interrupts!=1 || r.code!=77)return 6;
    return 42;
}

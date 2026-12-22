/* Native compiler/linker diagnostic entry. A trusted runner supplies a
 * real binding at runtime; no guessed grant values can enter this probe. */
#include <anka/terminal.h>
static int interrupts;
static void on_interrupt(int label){if(label==SIGINT)interrupts++;}
int terminal_probe(const struct anka_terminal_binding *binding){
    struct sigaction act;
    struct anka_terminal_result result;
    int status;
    if(anka_signal_configure(1000UL)<0)return 1; /* selected diagnostic fixture work */
    act.sa_handler=on_interrupt;act.sa_mask=0;act.sa_flags=0;
    if(sigaction(SIGINT,&act,0)<0)return 2;
    if(anka_terminal_bind(binding)<0)return 3;
    status=anka_terminal_read(1,&result);
    if(status!=1)return 4;
    if(result.kind!=ANKA_TERMINAL_INTERRUPTED || interrupts!=1)return 5;
    return 42;
}
/* Trusted loader provisions an exact descriptor as little-endian scalar
   input. No guessed capability, pointer or register turns into authority. */
int main(){
    char data[64];
    unsigned long words[8];
    struct anka_terminal_binding binding;
    int i;
    int j;
    if(read_bytes(data,64)!=64)return 6;
    for(i=0;i<8;i++){
        words[i]=0;
        for(j=0;j<8;j++){
            words[i]=words[i]|(((unsigned long)(unsigned char)data[i*8+j])<<(j*8));
        }
    }
    binding.epoch=words[0];binding.source_slot=words[1];binding.source_generation=words[2];
    binding.geometry=words[3];binding.attention=words[4];binding.wake=words[5];
    binding.request=words[6];binding.result=words[7];
    return terminal_probe(&binding);
}

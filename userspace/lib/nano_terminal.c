/* TC193. Same trusted launch descriptor as terminal_adapter_probe.c.
 * This lane is reserved for the descriptor only in the terminal port.
 * Binding and subsequent live checks stay in the SM149/NE147 adapter. */
#include <anka/nano_signals.h>
#include <errno.h>
int anka_nano_terminal_start(unsigned long work_attempts){
    char data[64];
    unsigned long words[8];
    struct anka_terminal_binding binding;
    int i;
    int j;
    if(anka_signal_configure(work_attempts)<0)return -1;
    if(read_bytes(data,64)!=64){errno=EIO;return -1;}
    for(i=0;i<8;i++){
        words[i]=0;
        for(j=0;j<8;j++)
            words[i]=words[i]|(((unsigned long)(unsigned char)data[i*8+j])<<(j*8));
    }
    binding.epoch=words[0];
    binding.source_slot=words[1];
    binding.source_generation=words[2];
    binding.geometry=words[3];
    binding.attention=words[4];
    binding.wake=words[5];
    binding.request=words[6];
    binding.result=words[7];
    return anka_terminal_bind(&binding);
}

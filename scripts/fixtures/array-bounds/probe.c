extern unsigned flags[4];
int main(void){
    unsigned flags_cmdline[sizeof(flags) / sizeof(flags[0])];
    unsigned stash[sizeof(flags) / sizeof(flags[0])];
    flags_cmdline[3]=40;
    stash[3]=2;
    if(sizeof(flags_cmdline)!=sizeof(flags))return 1;
    if(sizeof(stash)!=4*sizeof(unsigned))return 2;
    return flags_cmdline[3]+stash[3];
}

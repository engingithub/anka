/* No host signal headers, handlers, or syscalls. Explicit NE147 transport double. */
static char mode;
static long polls;
static long ready;
static long read_bytes(char *p,long n){
    long i;
    if(n==1){*p='R';return 1;}
    if(n!=64 || mode=='S')return 0;
    for(i=0;i<n;i++)p[i]=0;
    for(i=0;i<8;i++)p[8*i]=i+1;
    if(mode=='D')p[32]=4;
    return n;
}
static long anka_byte_check(void *out,unsigned long n,long write){
    if(!out || !n || !write)__builtin_trap();
    return 0;
}
static long anka_native_event_io(long op,unsigned long grant,unsigned long seq,
                                unsigned long c,unsigned long d,unsigned long *reply){
    polls++;
    for(long i=0;i<6;i++)reply[i]=0;
    if(op==9){reply[1]=1;return 0;}
    if(mode=='P' || grant<4 || grant>8)return 1;
    if(op!=2 && op!=3)return 1;
    if(grant>5 || !(ready&(1L<<grant)))return 0;
    reply[2]=10+grant;reply[3]=120;reply[4]=2;reply[5]=3;
    if(mode=='X')reply[5]=4;
    if(op==3){
        if(seq!=reply[2])return 1;
        ready &= ~(1L<<grant);
    }
    return 0;
}
/* GUEST */
int main(int argc,char **argv){
    struct sigaction a;
    if(argc!=2)return 1;
    mode=argv[1][0];
    if(mode=='R')return tc_main()==42?0:2;
    if(mode=='B'){
        if(anka_signal_configure(1)!=0 || anka_nano_interrupt_begin(note)!=0)return 3;
        if(anka_nano_interrupt_end()!=-1 || *__anka_errno_location()!=6 || !installed)return 4;
        return 0;
    }
    long status=anka_nano_terminal_start(40);
    if(mode=='S' || mode=='D')return status==-1 && !polls?0:5;
    if(mode=='P')return status==-1 && polls==1?0:6;
    if(status || polls!=4)return 7;
    a.sa_handler=note;a.sa_flags=0;a.sa_mask=0;
    if(sigaction(1,&a,0) || sigaction(2,&a,0) || sigaction(3,&a,0))return 8;
    ready=48;
    status=anka_terminal_service();
    if(mode=='X')return status==-1 && order==3 && ready==48?0:9;
    if(status!=1 || ready || order!=321 || nested!=-1)return 10;
    return anka_terminal_service()==0 && order==321?0:11;
}

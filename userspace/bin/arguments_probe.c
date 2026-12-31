#include <getopt.h>

int main(int argc,char **argv){
    char input[1];
    char *first;
    if(argc<1 || !argv || argv[argc]!=0)return 1;
    if(syscall(45,1,0,0)!=-1 || syscall(45,3,0,0)!=-1)return 2;
    if(argc==1){
        if(argv[0][0]!='x' || argv[0][1]!=0)return 3;
        argv[0][0]='X';
        return argv[0][0]=='X'?37:4;
    }
    if(argc!=5 || argv[0][0]!='n' || argv[0][4]!=0)return 5;
    if(argv[1][0]!='f' || argv[2][0]!='-' || argv[3][0]!=0)return 6;
    if(argv[4][0]!=255 || argv[4][1]!=0)return 7;
    if(getopt_long(argc,argv,"T:",0,0)!='T' || !optarg || optarg[0]!='8')return 8;
    if(getopt_long(argc,argv,"T:",0,0)!=-1 || optind!=2)return 9;
    if(argv[2][0]!='f' || argv[1][0]!='-' || argv[argc]!=0)return 10;
    first=argv[0];
    argv[0]=argv[2];
    argv[2]=first;
    argv[0][0]='F';
    if(argv[0][0]!='F' || argv[2][0]!='n')return 11;
    if(read_bytes(input,1)!=1 || input[0]!='!')return 12;
    return 42;
}

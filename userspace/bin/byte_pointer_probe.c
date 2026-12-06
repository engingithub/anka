int main(){
char bytes[3];
bytes[0]=17;
bytes[1]=255;
bytes[2]=51;
char *p=&bytes[1];
*p=511;
int observed=*p;
char copied=*p;
copied=298;
if((bytes[0]!=17)|(bytes[2]!=51)|(observed!=255)|(copied!=42)){return syscall(0,1,0,0);}
int status=syscall(0,observed+bytes[0]+bytes[2]+copied,0,0);
return 0;
}

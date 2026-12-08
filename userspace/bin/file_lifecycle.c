#include "/include/anka/file.h"
#include "/include/stdlib.h"
int main(){
void *scope=anka_file_scope();
void *file=0;
char *bytes=malloc(16);
int i=0;
int n=0;
if((scope==0)||(bytes==0)){return 1;}
file=anka_file_create(scope);
if(file==0){return 2;}
if(anka_file_result(1)!=1){return 3;}
bytes[0]=65;bytes[1]=110;bytes[2]=107;bytes[3]=97;
bytes[4]=54;bytes[5]=52;bytes[6]=10;
n=anka_file_io(5,file,bytes,7);
if(n!=7){return 4;}
if(anka_file_result(1)!=1){return 5;}
if(anka_file_result(4)!=2){return 6;}
if(anka_file_close(file)!=0){return 7;}
file=anka_file_open(scope);
if(file==0){return 8;}
while(i<16){bytes[i]=63;i=i+1;}
n=anka_file_io(4,file,bytes,16);
if(n!=7){return 9;}
if((bytes[0]!=65)||(bytes[1]!=110)||(bytes[2]!=107)||(bytes[3]!=97)||
   (bytes[4]!=54)||(bytes[5]!=52)||(bytes[6]!=10)){return 10;}
i=7;while(i<16){if(bytes[i]!=63){return 11;}i=i+1;}
if(anka_file_io(4,file,0,0)!=0){return 12;}
if(anka_file_result(3)!=0){return 13;}
if(anka_file_io(4,file,0,1)!=0){return 14;}
if(anka_file_result(3)!=1){return 15;}
if(write_bytes(bytes,7)!=7){return 16;}
if(anka_file_close(file)!=0){return 17;}
free(bytes);return 0;
}

#include "/include/anka/file.h"
#include "/include/stdlib.h"
int main(){
void *scope=anka_file_scope();
void *file=anka_file_open(scope);
char *bytes=malloc(16);
int n=0;
if((file==0)||(bytes==0)){return 1;}
n=anka_file_io(4,file,bytes,16);
if(n!=7){return 2;}
if((bytes[0]!=65)||(bytes[1]!=110)||(bytes[2]!=107)||(bytes[3]!=97)||
   (bytes[4]!=54)||(bytes[5]!=52)||(bytes[6]!=10)){return 3;}
if(write_bytes(bytes,n)!=n){return 4;}
if(anka_file_close(file)!=0){return 5;}
free(bytes);return 0;
}

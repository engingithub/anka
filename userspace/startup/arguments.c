/* TC213. Compile the application's translation units with the PP136
 * predefinition main=anka_application_main. Compile this unit separately. */
#include <stdlib.h>
#include <anka/argv.h>
#include <limits.h>

int anka_application_main(int argc,char **argv);

int main(void){
    int count=syscall(45,1,0,0);
    int length;
    int i;
    int byte;
    int result;
    char *data;
    char **vector;
    if(count<1 || count>=(int)(INT_MAX/sizeof(char *)))return 125;
    length=syscall(45,2,0,0);
    if(length<=count)return 125;
    data=malloc(length);
    if(!data)return 125;
    vector=malloc((count+1)*sizeof(char *));
    if(!vector){free(data);return 125;}
    result=125;
    for(i=0;i<length;i++){
        byte=syscall(45,3,i,0);
        if(byte<0 || byte>255)break;
        data[i]=byte;
    }
    if(i==length && anka_argv_decode(data,length,vector,count+1)==count)
        result=anka_application_main(count,vector);
    free(vector);
    free(data);
    return result;
}

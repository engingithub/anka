/* TC145 positive close control and separate hostile closed-token use.
   The host fixture generator selects the hostile suffix explicitly. */
#include <stdio.h>
#include <anka/file.h>
#include <anka/directory.h>
int main(){
    void *root=anka_file_scope();FILE *stream=0;FILE *alias=0;
    if(anka_directory_refresh(root)!=0 || anka_directory_create(root,"close")!=0)return 1;
    stream=fopen("close","r+");if(stream==0)return 2;alias=stream;
    if(anka_stdio_bind(0,stream)!=0 || anka_stdio_bind(1,stream)!=0 || anka_stdio_bind(2,stream)!=0)return 3;
    if(fclose(stream)!=0 || stdin!=0 || stdout!=0 || stderr!=0)return 4;
#ifdef ANKA_STDIO_REUSE_CLOSED
    /* A retired capability must fault before it reaches a second fclose. */
    return fclose(alias);
#else
    return 42;
#endif
}

/* TC204. Lexical components only. All indices refer to the input object.
 * Collapse a slash-only path (including "//") to the single Anka root. */
#include <libgen.h>
#include <stddef.h>

static char *path_component(char *path,int parent){
    size_t end=0;
    size_t start;
    if(!path || !path[0])return ".";
    while(path[end])end++;
    while(end>1 && path[end-1]=='/')end--;
    start=end;
    while(start>0 && path[start-1]!='/')start--;
    if(parent){
        if(!start)return ".";
        end=start;
        while(end>1 && path[end-1]=='/')end--;
        start=0;
    }else if(start==end){
        start=0;
    }
    if(path[end])path[end]=0;
    return path+start;
}

char *basename(char *path){return path_component(path,0);}
char *dirname(char *path){return path_component(path,1);}

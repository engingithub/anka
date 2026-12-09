/* FT131-R1: one supplied read-only snapshot; fixed scratch and finite reads.
 * The runner binds READ|LOOKUP. GF130 validates the opaque handle, destination,
 * current evidence and synchronous completion. No path or host fallback.
 */
#include "/include/anka/file.h"
#include "/include/stdlib.h"

/* Append one nonnegative bounded counter, with no leading zeroes. */
int anka_file_tool_decimal(char *out,int value){
    int places[10];
    int used=0;
    int i=0;
    int digit=0;
    places[0]=1000000000;places[1]=100000000;places[2]=10000000;
    places[3]=1000000;places[4]=100000;places[5]=10000;
    places[6]=1000;places[7]=100;places[8]=10;places[9]=1;
    /* At most nine subtractions per position; no division prerequisite. */
    while(i<10){
        digit=0;
        while(value>=places[i]){value=value-places[i];digit=digit+1;}
        if((digit!=0)||(used!=0)||(i==9)){out[used]=48+digit;used=used+1;}
        i=i+1;
    }
    return used;
}

/* 0 success; 1 scope/open; 2 allocation; 3 read/completion;
 * 4 output; 5 close; 6 work/count bound. Failure never becomes success.
 * The current output primitive accepts the entire chunk or fails atomically.
 */
int anka_file_tool_run(int count_only){
    void *scope=anka_file_scope();
    void *file=0;
    char *buffer=0;
    char report[24];
    int bytes=0;
    int lines=0;
    int work=8192;
    int status=0;
    int done=0;
    int n=0;
    int eof=0;
    int i=0;
    int used=0;
    if(scope==0){return 1;}
    file=anka_file_open(scope);
    if(file==0){return 1;}
    buffer=malloc(256);
    if(buffer==0){status=2;}
    while((status==0)&&(done==0)){
        if(work==0){status=6;}
        else{
            work=work-1;
            n=anka_file_io(4,file,buffer,256);
            eof=anka_file_result(3);
            if((n<0)||(n>256)||(anka_file_result(0)!=0)||
               (anka_file_result(2)!=n)||((eof!=0)&&(eof!=1))){status=3;}
            else{
                if(n==0){
                    if(eof==1){done=1;}else{status=3;}
                }
                else{
                    /* Positive data is never EOF, including a short read. */
                    if(eof!=0){status=3;}
                    else{
                        if(bytes>2147483647-n){status=6;}
                        else{
                            bytes=bytes+n;
                            if(count_only!=0){
                                i=0;
                                while(i<n){
                                    if(buffer[i]==10){lines=lines+1;}
                                    i=i+1;
                                }
                            }
                            else{
                                if(write_bytes(buffer,n)!=n){status=4;}
                            }
                        }
                    }
                }
            }
        }
    }
    if((status==0)&&(count_only!=0)){
        used=anka_file_tool_decimal(report,lines);
        report[used]=32;
        used=used+1;
        used=used+anka_file_tool_decimal(report+used,bytes);
        report[used]=10;
        used=used+1;
        if(write_bytes(report,used)!=used){status=4;}
    }
    if(anka_file_close(file)!=0){if(status==0){status=5;}}
    if(buffer!=0){
        i=0;
        while(i<256){buffer[i]=0;i=i+1;}
        free(buffer);
    }
    i=0;
    while(i<24){report[i]=0;i=i+1;}
    return status;
}

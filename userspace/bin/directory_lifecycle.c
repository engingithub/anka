#include "/include/anka/file.h"
#include "/include/anka/directory.h"
#include "/include/stdlib.h"
int main(){
    void *root=anka_file_scope();
    void *left=0;void *right=0;void *note=0;void *extra=0;
    void *file=0;void *reader=0;
    char *buffer=malloc(258);
    int n=0;
    char left_name[5];
    char right_name[6];
    char note_name[5];
    char extra_name[6];
    left_name[0]=108;left_name[1]=101;left_name[2]=102;left_name[3]=116;left_name[4]=0;
    right_name[0]=114;right_name[1]=105;right_name[2]=103;right_name[3]=104;right_name[4]=116;right_name[5]=0;
    note_name[0]=110;note_name[1]=111;note_name[2]=116;note_name[3]=101;note_name[4]=0;
    extra_name[0]=101;extra_name[1]=120;extra_name[2]=116;extra_name[3]=114;extra_name[4]=97;extra_name[5]=0;

    if((root==0)||(buffer==0)){return 1;}
    if(anka_directory_refresh(root)!=0){return 2;}
    if(anka_directory_mkdir(root,left_name)!=0){return 3;}
    left=anka_directory_lookup(root,left_name);if(left==0){return 4;}
    if(anka_directory_refresh(root)!=0){return 5;}
    if(anka_directory_mkdir(root,right_name)!=0){return 6;}
    right=anka_directory_lookup(root,right_name);if(right==0){return 7;}
    if(anka_directory_refresh(right)!=0){return 8;}
    if(anka_directory_create(right,note_name)!=0){return 9;}
    note=anka_directory_lookup(right,note_name);if(note==0){return 10;}
    file=anka_file_open(note);if(file==0){return 11;}
    buffer[0]=65;buffer[1]=110;buffer[2]=107;buffer[3]=97;
    buffer[4]=54;buffer[5]=52;buffer[6]=10;
    if(anka_file_io(5,file,buffer,7)!=7){return 12;}
    if(anka_file_close(file)!=0){return 13;}
    if(anka_directory_refresh(root)!=0){return 14;}
    if(anka_directory_create(root,extra_name)!=0){return 15;}
    extra=anka_directory_lookup(root,extra_name);if(extra==0){return 16;}
    file=anka_file_open(extra);if(file==0){return 17;}
    buffer[0]=111;buffer[1]=116;buffer[2]=104;buffer[3]=101;buffer[4]=114;buffer[5]=10;
    if(anka_file_io(5,file,buffer,6)!=6){return 18;}
    if(anka_file_close(file)!=0){return 19;}
    reader=anka_file_open(extra);if(reader==0){return 20;}
    if(anka_directory_refresh(root)!=0){return 21;}
    if(anka_directory_unlink(root,extra_name)!=0){return 22;}
    if(anka_directory_lookup(root,extra_name)!=0){return 23;}
    if((anka_file_result(0)!=0)||(anka_file_result(3)!=1)){return 24;}
    if(anka_file_io(4,reader,buffer,6)!=6){return 25;}
    if((buffer[0]!=111)||(buffer[5]!=10)){return 26;}
    if(anka_file_close(reader)!=0){return 27;}
    if(anka_file_close(extra)!=0){return 28;}
    /* Begin enumeration, then mutate: cursor must not silently splice revisions. */
    if(anka_directory_scan(root)!=0){return 29;}
    if(anka_directory_refresh(root)!=0){return 30;}
    if(anka_directory_destination(left)!=0){return 31;}
    buffer[0]=114;buffer[1]=105;buffer[2]=103;buffer[3]=104;buffer[4]=116;buffer[5]=0;
    buffer[6]=114;buffer[7]=105;buffer[8]=103;buffer[9]=104;buffer[10]=116;buffer[11]=0;
    if(anka_directory_move(root,buffer)!=0){return 32;}
    if(anka_directory_page(root,buffer)!=-1){return 33;}
    if((anka_file_result(0)!=4)||(anka_file_result(3)!=0)){return 34;}
    /* /left/right/note now exists. /right is absent, old right capability works. */
    if(anka_directory_lookup(root,right_name)!=0){return 35;}
    if(anka_directory_scan(left)!=0){return 36;}
    if(anka_directory_page(left,buffer)!=168){return 37;}
    if((buffer[24]!=1)||(buffer[32]!=5)||(buffer[40]!=114)){return 38;}
    if(anka_directory_page(left,buffer)!=0){return 39;}
    if(anka_file_result(3)!=1){return 40;}
    /* Move /left beneath /left/right: reject the cycle even with fresh revision. */
    if(anka_directory_refresh(root)!=0){return 41;}
    if(anka_directory_destination(right)!=0){return 42;}
    buffer[0]=108;buffer[1]=101;buffer[2]=102;buffer[3]=116;buffer[4]=0;
    buffer[5]=108;buffer[6]=101;buffer[7]=102;buffer[8]=116;buffer[9]=0;
    if(anka_directory_move(root,buffer)!=-1){return 43;}
    if(anka_file_result(0)!=4){return 44;}
    if(anka_directory_refresh(root)!=0){return 45;}
    if(anka_directory_rmdir(root,left_name)!=-1){return 46;}
    if(anka_file_result(0)!=4){return 47;}
    file=anka_file_open(note);if(file==0){return 48;}
    n=anka_file_io(4,file,buffer,16);if(n!=7){return 49;}
    if((buffer[0]!=65)||(buffer[6]!=10)){return 50;}
    if(write_bytes(buffer,n)!=n){return 51;}
    if(anka_file_close(file)!=0){return 52;}
    if(anka_file_close(note)!=0){return 53;}
    if(anka_file_close(right)!=0){return 54;}
    if(anka_file_close(left)!=0){return 55;}
    free(buffer);return 0;
}

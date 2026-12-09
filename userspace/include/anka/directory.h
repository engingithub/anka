/* DR132-R1 directory interface over GF130's protected reference/byte traps.
 * Include file.h before this header (file_tools.h already includes file.h).
 * Names are exact NUL-terminated components, 1..128 bytes, never paths.
 * The caller must refresh before EACH mutation. No wrapper retries a conflict.
 * Lookup returns an opaque scope: directory operations accept directory scopes;
 * anka_file_open accepts file scopes and independently checks file authority.
 */
int anka_directory_length(char *name){
    int n=0;
    while(n<129){if(name[n]==0){return n;}n=n+1;}
    return -1;
}
int anka_directory_refresh(void *directory){return anka_file_io(19,directory,0,0);}
void *anka_directory_lookup(void *directory,char *name){
    int n=anka_directory_length(name);
    if(n<1){return 0;}
    if(anka_file_io(10,directory,name,n)!=0){return 0;}
    if(anka_file_result(3)!=0){return 0;}
    return anka_file_ref(10,directory);
}
int anka_directory_mkdir(void *directory,char *name){
    int n=anka_directory_length(name);if(n<1){return -1;}
    return anka_file_io(11,directory,name,n);
}
int anka_directory_create(void *directory,char *name){
    int n=anka_directory_length(name);if(n<1){return -1;}
    return anka_file_io(12,directory,name,n);
}
int anka_directory_unlink(void *directory,char *name){
    int n=anka_directory_length(name);if(n<1){return -1;}
    return anka_file_io(13,directory,name,n);
}
int anka_directory_rmdir(void *directory,char *name){
    int n=anka_directory_length(name);if(n<1){return -1;}
    return anka_file_io(14,directory,name,n);
}
/* A move consumes a separately selected destination and the refreshed revision.
 * names contains old-name NUL new-name NUL, at most 258 bytes including terminators.
 */
int anka_directory_destination(void *directory){
    void *target=anka_file_ref(11,directory);if(target==0){return -1;}return 0;
}
int anka_directory_move(void *source,char *names){
    int a=anka_directory_length(names);int b=0;
    if(a<1){return -1;}b=anka_directory_length(names+a+1);
    if(b<1){return -1;}return anka_file_io(15,source,names,a+1+b);
}
/* One plain 168-byte record: five little-endian 64-bit words (id, generation,
 * parent, kind 0=file/1=directory, name length), then 128 zero-padded name bytes.
 * stat overwrites the name buffer; caller must allocate at least 168 bytes.
 * page returns 168, or zero with EOF=1. Stale/denied is an error, never EOF.
 */
int anka_directory_stat(void *directory,char *record){
    int n=anka_directory_length(record);if(n<1){return -1;}
    return anka_file_io(16,directory,record,n);
}
int anka_directory_scan(void *directory){return anka_file_io(17,directory,0,0);}
int anka_directory_page(void *directory,char *record){return anka_file_io(18,directory,record,168);}

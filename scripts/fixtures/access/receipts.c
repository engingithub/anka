/* Host-only scripted receipts. The protected guest runs the real resolver. */
static int64_t access_receipt(int64_t op,void *b,int64_t n){
    static const char *paths[]={"/",".","/./","note","absent/note","note",
        "/note","./note","/../note","note","note","note/","note","note"};
    static const int modes[]={0,1,7,0,4,0,4,2,6,1,5,0,2,0};
    static unsigned next;
    unsigned i=next++;
    if(i>=sizeof(modes)/sizeof(modes[0]) || op!=32+modes[i] ||
       n!=(int64_t)strlen(paths[i])+1 || memcmp(b,paths[i],n))abort();
    if(i==3 || i==4 || i==13)reply[3]=1;
    if(i>=9 && i<=11){reply[0]=1;return -1;}
    return 0;
}

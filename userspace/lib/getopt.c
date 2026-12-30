/* TC188. One scan per process. Only scalar cursors survive between calls,
 * apart from the public optarg borrow. No pointer copies through byte spans. */
#include <getopt.h>
#include <anka/argv.h>

char *optarg=0;
int optind=1;
int optopt=0;
static int first=1;
static int last=1;
static int offset;
static int expected=1;
static int finished;

int anka_argv_decode(char *bytes,int length,char **argv,int slots){
    int i=0;
    int count=0;
    if(bytes==0 || argv==0 || length<1 || slots<2)return -1;
    if(bytes[0]==0 || bytes[length-1]!=0)return -1;
    /* Refuse malformed input and over-capacity before changing any slot. */
    while(i<length){
        if(bytes[i]==0){
            count++;
            if(count>=slots)return -1;
        }
        i++;
    }
    i=0;
    count=0;
    while(i<length){
        argv[count]=bytes+i;
        count++;
        while(bytes[i]!=0)i++;
        i++;
    }
    argv[count]=0;
    return count;
}

static void reverse_args(char **argv,int lo,int hi){
    char *saved;
    while(lo<hi){
        hi--;
        saved=argv[lo];
        argv[lo]=argv[hi];
        argv[hi]=saved;
        lo++;
    }
}

/* [first,last) holds skipped operands. Move a completed option, including
 * any separate value, ahead of that block without reordering either. */
static void exchange_args(char **argv){
    if(first<last && last<optind){
        reverse_args(argv,first,last);
        reverse_args(argv,last,optind);
        reverse_args(argv,first,optind);
        first+=optind-last;
    }else if(first==last)first=optind;
    last=optind;
}

static int long_choice(int argc,char **argv,const struct option *options,
                       int *index,int missing){
    char *word=argv[optind]+2;
    int len=0;
    int row=0;
    int match=-1;
    int ambiguous=0;
    int i;
    int kind;
    int value;
    optind++;
    while(word[len]!=0 && word[len]!='=')len++;
    if(!len || !options)return '?';
    while(options[row].name!=0){
        i=0;
        while(i<len && options[row].name[i]==word[i])i++;
        if(i==len){
            if(options[row].name[i]==0){match=row;ambiguous=0;break;}
            if(match<0)match=row;
            else if(options[row].val!=options[match].val ||
                    options[row].has_arg!=options[match].has_arg ||
                    options[row].flag!=options[match].flag)ambiguous=1;
        }
        row++;
    }
    if(match<0 || ambiguous)return '?';
    kind=options[match].has_arg;
    value=options[match].val;
    if(kind<0 || kind>optional_argument || (word[len]=='=' && kind==no_argument)){
        optopt=value;return '?';
    }
    if(word[len]=='=')optarg=word+len+1;
    else if(kind==required_argument){
        if(optind==argc){optopt=value;return missing;}
        optarg=argv[optind];optind++;
    }
    if(index!=0)*index=match;
    if(options[match].flag!=0){
        *options[match].flag=value;
        return 0;
    }
    return value;
}

static int short_choice(int argc,char **argv,const char *spec,int missing){
    char *word=argv[optind];
    int c=(unsigned char)word[offset];
    int i=0;
    offset++;
    while(spec[i]!=0 && spec[i]!=c)i++;
    if(!spec[i] || c==':'){
        optopt=c;
        c='?';
    }else if(spec[i+1]==':'){
        if(word[offset]!=0)optarg=word+offset;
        else if(spec[i+2]!=':'){
            if(optind+1==argc){optopt=c;c=missing;}
            else {optind++;optarg=argv[optind];}
        }
        offset=0;
    }
    if(offset==0 || word[offset]==0){offset=0;optind++;}
    return c;
}

int getopt_long(int argc,char **argv,const char *shorts,
                const struct option *options,int *index){
    int result;
    int missing='?';
    int order=0;
    optarg=0;
    optopt=0;
    if(optind==0 || optind!=expected){
        if(optind==0)optind=1;
        first=optind;last=optind;offset=0;finished=0;
    }
    if(!argv || !shorts || optind<1 || optind>argc || finished)return -1;
    if(shorts[0]=='+' || shorts[0]=='-'){order=shorts[0];shorts++;}
    if(shorts[0]==':'){missing=':';shorts++;}
    if(!offset){
        exchange_args(argv);
        while(optind<argc && (argv[optind][0]!='-' || !argv[optind][1])){
            if(order=='+')break;
            if(order=='-'){
                optarg=argv[optind];optind++;expected=optind;
                return 1;
            }
            optind++;
        }
        last=optind;
        if(optind<argc && argv[optind][0]=='-' && argv[optind][1]){
            if(argv[optind][1]!='-')offset=1;
            else if(argv[optind][2]){
                result=long_choice(argc,argv,options,index,missing);
                expected=optind;
                return result;
            }else{
                optind++;
                exchange_args(argv);
            }
        }
        if(!offset){
            optind=first;expected=first;finished=1;
            return -1;
        }
    }
    result=short_choice(argc,argv,shorts,missing);
    expected=optind;
    return result;
}

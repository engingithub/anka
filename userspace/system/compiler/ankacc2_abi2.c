int qnamed(int **cx,int action,int first);
int qcw(int **cx);
int qfvalue(int **cx,int fi);
int qvaname(int **cx,int ns,int nl);
int qva(int **cx,int mode);
int qcmemit(int **cx,int codebytes,int symbols);
int qfnarg(int **cx,int type,int index);
int qcallsite(int **cx,int pc,int type,int args);
int qcall(int **cx,int type,int fi,int target);
int qctype(int **cx,int d);
int qfnmake(int **cx,int result,int params,int packed);
int quaddr(int **cx,int d,int offset,int member);
int qurelbytes(int **cx,int p);
int qurelout(int **cx,int p);
int quchoice(int **cx,int r,int d,int offset);
int quchoose(int **cx,int r,int packed,int offset);
int quinit(int **cx,int slot,int packed,int offset);
int quunion(int **cx,int d);
int quhas(int **cx,int d);
int qurow(int **cx,int rec,int offset,int packed);
int qukind(int **cx,int rec,int kind);
int qucis(int **cx,int d,int pair);
int qushape(int **cx,int packed,int offset,int rec);
int quview(int **cx,int d,int member);
int qgreset(int **cx ) ;
int qgnew(int **cx , int name , int d , int binding ) ;
int qglookup(int **cx , int ns , int nl ) ;
int qgfind(int **cx , int ns , int nl ) ;
int qgbyte(int **cx , int r , int at ) ;
int qgname(int **cx , int r ) ;
int qgfun(int **cx , int fi , int storage ) ;
int qgbindfn(int **cx , int fi ) ;
int qgleaves(int **cx , int r , int packed , int offset ) ;
int qgallocate(int **cx , int r ) ;
int qgstring(int **cx , int literal ) ;
int qgreloc(int **cx , int r , int offset , int target ) ;
int qgaddrbody(int **cx , int d ) ;
int qginit(int **cx , int r , int packed , int offset ) ;
int qgdecl(int **cx , int name , int d , int storage ) ;
int qgexpr(int **cx , int r ) ;
int qgfinish(int **cx ) ;
int qgmanifest(int **cx , int functions ) ;
int qgsymbols(int **cx ) ;
int qgtypes(int **cx , int emit ) ;
int qgreadonly(int **cx , int d ) ;
int qgaddress(int **cx,int d,int mode);
int qgshift(int **cx , int r , int type ) ;
int qgequal(int **cx , int ns , int nl , int r ) ;
int qbslit(int **cx,int d,int brace);
int qainfer(int **cx,int elem);
int qacompat(int **cx,int to,int from);
int qaname(int **cx,int d);
int qcountparse(int **cx);
int qadecl(int **cx,int base,int mode,int out);
int qaapply(int **cx,int base,int head);
int qachain(int **cx,int mode,int out);
int qarehome(int **cx,int rec);
int qamake(int **cx,int d,int count);
int qacount(int **cx,int d);
int qaelem(int **cx,int d);
int qaarray(int **cx,int d);
int qcfbinary(int **cx,int bu);
int q50(int **cx,int compound) ;
int qcfice(int **cx, int floor ) ;
int qcfword(int **cx,  int token ) ;
int qcfcharge(int **cx,  int kind ) ;
int qcfbranch(int **cx,  int cond ) ;
int qcfpatch(int **cx,  int at , int target ) ;
int qcfjump(int **cx,  int target ) ;
int qcfsave(int **cx,  int d ) ;
int qcfload(int **cx,  int reg , int d , int slot ) ;
int qcfstore(int **cx,  int d , int slot ) ;
int qcfcalc(int **cx,  int op , int left , int right ) ;
int qcfupdate(int **cx,  int packed , int op , int post ) ;
int qcfcommon(int **cx,  int left , int right ) ;
int qcfsnapshot(int **cx,  int d ) ;
int qcfconditional(int **cx,  int packed ) ;
int qcfexpr(int **cx,  int floor ) ;
int qcfparse(int **cx,  int floor ) ;
int q47(int **cx,  int bu ) ;
int qcflink(int **cx,  int head ) ;
int qcffinish(int **cx,  int head , int target , int scope ) ;
int qcfexpect(int **cx,  int token ) ;
int qcfcondition(int **cx) ;
int qcfcontrol(int **cx,  int kind ) ;
int qcfbreak(int **cx,  int token ) ;
int qcfloop(int **cx,  int kind ) ;
int qcfswitch(int **cx) ;
int qcfcase(int **cx,  int token,int compound) ;
int qcfblock(int **cx,  int direct ) ;
int qcfdecl(int **cx,  int slot ) ;
int qcfleave(int **cx,  int block , int stop , int mode ) ;
int qcfalive(int **cx,  int slot , int mode ) ;
int qcfstatement(int **cx,int compound) ;
int qtice(int **cx,  int floor ) ;
int qcfaccess(int **cx,  int identity , int write ) ;
int qcfmerge(int **cx,  int left , int check ) ;
int qcfwritten(int **cx,  int identity ) ;
int main(int **cx,int *reply);
int q19(int **cx, int d );
int q18(int **cx, int d );
int q17(int **cx, int d );
int qdir(int **cx,int slot);
int q0(int **cx,int c);
int q1(int **cx);
int q2(int **cx);
int q3(int **cx,int bo);
int qtabneed(int **cx,int table,int minimum);
int qoutneed(int **cx,int extra);
int qcomment(int mode,int ch,int next);
int q4(int **cx);
int q7(int **cx,int g,int m);
int q8(int **cx);
int q9(int n);
int q10(int **cx,int g);
int q11(int **cx);
int q12(int **cx);
int q13(int **cx);
int qlpeek(int **cx);
int qlget(int **cx);
int qlput(int **cx,int out,int at,int byte);
int qlutf(int **cx,int out,int at,int c);
int qszlit(int **cx);
int qlscan(int **cx,int out,int quote);
int qlliteral(int **cx,int quote);
int qlemit(int **cx,int rec);
int qlpool(int **cx);
int qlinit(int **cx,int slot,int rec,int count);
int qladecl(int **cx,int name,int d,int e);
int qlsizeof(int **cx);
int q14(int **cx);
int q15(int **cx,int az,int bk);
int q16(int i,int x);
int q20(int **cx, int g , int m );
int q21(int **cx, int g , int m , int d );
int q23(int **cx, int g , int m ,int kind);
int q24(int **cx,int d);
int q25(int **cx,int d);
int q26(int **cx);
int qbflayout(int **cx,int g,int m,int d,int width);
int qbfpromote(int **cx,int packed);
int qbfkind(int **cx,int packed);
int qbfread(int **cx,int packed);
int qbfstore(int **cx,int packed,int slot);
int qbfapply(int **cx,int packed,int slot,int op,int rightpost);
int qbfrow(int **cx,int field,int offset,int rec);
int q27(int **cx,int g,int d);
int q28(int **cx, int g , int m ,int kind);
int q29(int **cx, int g , int m , int value );
int q30(int **cx, int g , int m );
int q31(int **cx, int g , int m );
int q32(int u,int bg,int ag,int bw);
int q33(int u,int bg,int o,int am);
int q35(int **cx,int ao);
int qpatch(int **cx,int c,int ao);
int qipatch(int **cx,int c,int ao);
int qiset(int **cx,int c,int ao);
int qiget(int **cx,int c);
int q36(int **cx,int c,int y);
int q37(int **cx,int i);
int q60(int **cx,int d,int e);
int q61(int **cx,int reg,int d);
int q62(int **cx,int reg,int d);
int q38(int **cx,int g,int m);
int qparam(int **cx,int a,int c);
int q39(int **cx,int a);
int q40(int **cx,int g,int y);
int q41(int **cx,int c,int fi);
int q42(int **cx, int bh , int ae );
int q43(int **cx,int g,int d);
int q44(int **cx, int g , int m );
int q45(int **cx,int vi);
int q46(int **cx,int s,int d);
int qbooltruth(int **cx,int d);
int qboolpatch(int **cx,int packed,int target);
int qbinary(int **cx,int left,int right);
int qvalue(int **cx,int packed);
int qindex(int **cx,int packed);
int qfptr(int **cx,int at,int mode);
int qfemit(int **cx,int j,int slots);
int qfile(int **cx,int j);
int qstring(int **cx,int j);
int q47(int **cx,int bu);
int q48(int **cx);
int q49(int **cx,int bv);
int q50(int **cx,int compound);
int q52(int **cx,int fi,int k);
int qtspec(int **cx,int allowed);
int qivisible(int **cx,int ns,int nl);
int qirestrict(int **cx);
int qiclassify(int **cx);
int q53(int **cx,int w,int name,int spec);
int q54(int **cx);
int q55(int **cx,int i);
int q56(int **cx,int fi);
int q57(int **cx, int d );
int q58(int **cx,int fi);
int q59(int **cx);
int q63(int **cx);
int q66(int **cx);
int q64(int **cx,int packed);
int q65(int **cx, int sc );
int qsgview(int **cx,int offset,int length);
int qsgfield(int **cx,int d,int index);
int qsgfind(int **cx,int d,int name);
int qsgshape(int **cx,int packed,int offset,int rec);
int qsgdesc(int **cx,int d,int e);
int qsgcopy(int **cx,int slot,int packed,int source);
int qaplane(int **cx,int d);
int qapcopy(int **cx,int d,int slot);
int qsgassign(int **cx,int destination,int d);
int qsgput(int **cx,int slot,int d,int offset);
int qsginit(int **cx,int slot,int packed,int offset);
int qsv(int **cx,int d);
int qsgdecl(int **cx,int slot,int packed);
int qsglimit(int **cx,int i);
int qsgscale(int **cx,int size);
int qtalloc(int **cx, int bytes );
int qtnode(int **cx, int d );
int qtbare(int **cx, int d );
int qtqual(int **cx, int d );
int qtwith(int **cx, int d , int quals );
int qtint(int **cx, int d );
int qtunsigned(int **cx, int d );
int qtrank(int **cx, int d );
int qtbits(int **cx, int d );
int qtpromote(int **cx, int d );
int qtcommon(int **cx, int a , int b );
int qtwidth(int **cx, int d );
int qtconvert(int **cx, int d );
int qtconstant(int **cx, int value , int d );
int qtult(int **cx, int a , int b );
int qtudiv(int **cx, int a , int b );
int qtprec(int **cx, int token );
int qtnumber(int **cx);
int qtarith(int **cx, int op , int a , int b );
int qtunary(int **cx, int op , int d );
int qtlookup(int **cx, int ns , int nl , int tags );
int qtbind(int **cx, int name , int kind , int value );
int qtfold(int **cx, int packed , int a , int b );
int qtice(int **cx, int floor );
int qtstart(int **cx);
int qtdeclarator(int **cx, int base );
int qtlocal(int **cx, int isalias );
int q5(int n);
int q6(int n);
int qtdepth(int **cx, int d );
int qttag(int **cx, int d );
int qtquals(int **cx, int d , int part );
int qtref(int **cx, int d );
int qsgwire(int **cx, int d );
int qtregconvert(int **cx, int reg , int d );
int qtrawop(int **cx, int d , int write );
int qtconstconvert(int **cx, int value , int d );
int qtconstbinary(int **cx, int op , int a , int b );



int *qptr(int **cx,int a);
int main(int **cx,int *reply){
int *h=0;
int *w=0;
int n=0;
int capacity=0;
int error=0;
int status=0;
int cursor=0;
int i=0;
int ignored=0;
int extent=0;
int count=0;
int stride=0;
int request=0;
h=*(cx+34);
w=*(cx+18);
if((*h!=1094930994)|(*(h+1)!=2)|(*(h+2)!=128)|(*(h+11)!=5)|(*(h+12)!=128)|(*(h+14)!=128)|(*(h+15)!=5)){
ignored=syscall(0,1,0,0);return 1;}
if((*(h+16)!=1)|(*(h+17)!=1)|(*(h+32)!=2)|(*(h+33)!=3)|(*(h+48)!=3)|(*(h+49)!=3)|(*(h+64)!=15)|(*(h+65)!=1)|(*(h+80)!=16)|(*(h+81)!=3)){
ignored=syscall(0,1,0,0);return 1;}
request=1216;

if((*(h+128)<=0)|(*(h+129)<=0)|(131056<*(h+129))|((*(h+129)&15)!=0)|(*(h+130)<=0)|(((1<<30)-1)<*(h+130))|(*(h+131)<=0)|(2729<*(h+131))|(*(h+132)<=0)|(4096<*(h+132))){ignored=syscall(0,1,0,0);return 1;}
if(((((1<<62)-1)+(1<<62))/(*(h+130)+1)-15)<*(h+128)){ignored=syscall(0,1,0,0);return 1;}
if((*(h+136)!=137)|(*(h+137)!=1)){ignored=syscall(0,1,0,0);return 1;}
i=138;while(i<142){if((*(h+i)<=8)|(((1<<63)-4096)<*(h+i))){ignored=syscall(0,1,0,0);return 1;}i=i+1;}
if((*(h+13)!=request)|(*(h+70)!=request)){
ignored=syscall(0,1,0,0);return 1;}
if((*(h+38)<24576)|(*(h+127)<*(h+38))|(*(h+151)<*(h+127))|((*(h+38)&4095)!=0)){
ignored=syscall(0,1,0,0);return 1;}
i=0;extent=24576;
while(i<8){
stride=80;
if(i==1){stride=16;}
if(i==2){stride=40;}
if(i==3){stride=24;}
if(i==4){stride=48;}
if(i==5){stride=40;}
if(i==6){stride=24;}
if(i==7){stride=64;}
count=*(h+97+i*4);
if((count<=0)|(4096<count)|(*(h+96+i*4)!=extent)|(*(h+98+i*4)!=stride)|((i!=7)&(*(h+99+i*4)!=0))){
ignored=syscall(0,1,0,0);return 1;}
if((i==7)&(count!=*(h+97))){ignored=syscall(0,1,0,0);return 1;}
extent=extent+count*stride;
if(*(h+38)<extent){ignored=syscall(0,1,0,0);return 1;}
i=i+1;}
if(((extent+4095)&(0-4096))!=*(h+38)){ignored=syscall(0,1,0,0);return 1;}
n=*(h+23);capacity=*(h+54);
if((n<0)|((*(h+141)-8)<n)|(*(h+22)<n)|(*(h+22)<8)|((*(h+22)&7)!=0)|(capacity<4096)|((capacity&4095)!=0)|(*(h+86)!=128)){
ignored=syscall(0,1,0,0);return 1;}
if((*(h+144)!=138)|(*(h+145)!=1)|(*(h+151)<24576)|((*(h+151)&4095)!=0)){return 1;}
i=0;while(i<5){if(*(h+146+i)<=0){return 1;}*qptr(cx,69600+i*8)=*(h+146+i);i=i+1;}
if((*(h+133)!=144)|(*(h+134)<=0)|(*(h+135)<=0)|((*(h+135)&15)!=0)|(*(h+142)<=0)|((*(h+142)&7)!=0)|(*(h+143)<=0)){return 1;}
*qptr(cx,69800)=*(h+134);*qptr(cx,69808)=*(h+135);*qptr(cx,69816)=*(h+142);*qptr(cx,69824)=*(h+143);
*w=0;*(w+1)=n;*(w+9)=112;*(w+26)=(0-1);
*qptr(cx,69880)=0;*qptr(cx,69848)=0;*qptr(cx,69856)=0;*qptr(cx,69864)=0;*qptr(cx,69872)=0;qgreset(cx);*qptr(cx,49400)=0;*qptr(cx,49408)=0;*qptr(cx,49416)=0;*qptr(cx,49424)=0;*qptr(cx,49576)=0;*qptr(cx,49432)=0;*qptr(cx,49440)=0;*qptr(cx,49448)=0;
*(w+2413)=capacity;*(w+2415)=capacity;*(w+2416)=2;
*qptr(cx,69664)=0;*qptr(cx,69672)=0;*qptr(cx,69680)=0;*qptr(cx,69688)=0;*qptr(cx,69696)=0;*qptr(cx,69704)=0;*qptr(cx,69712)=0;*qptr(cx,69720)=0;*qptr(cx,69736)=0;*qptr(cx,69744)=0;*qptr(cx,69752)=0;
int groups=0;int reset=0;
(*qptr(cx,69888))=0;
if(qiclassify(cx)==1){
groups=(*qptr(cx,49240));
(*qptr(cx,49152))=0;reset=49184;while(reset<=49576){(*qptr(cx,reset))=0;reset=reset+8;}
(*qptr(cx,49224))=112;(*qptr(cx,49360))=0-1;(*qptr(cx,68456))=(*qptr(cx,68472));
(*qptr(cx,68504))=0;(*qptr(cx,68512))=0;(*qptr(cx,68520))=0;
(*qptr(cx,69664))=0;(*qptr(cx,69672))=0;(*qptr(cx,69704))=0;(*qptr(cx,69712))=0;(*qptr(cx,69720))=0;(*qptr(cx,69752))=0;
(*qptr(cx,69832))=0;(*qptr(cx,69840))=0;(*qptr(cx,69848))=0;(*qptr(cx,69856))=0;(*qptr(cx,69864))=0;(*qptr(cx,69872))=0;(*qptr(cx,69888))=0;
qgreset(cx);(*qptr(cx,70040))=groups;
qiclassify(cx);}
if((*qptr(cx,49176))==0){q59(cx);}
error=*(w+3);cursor=*w;
if(n<cursor){cursor=n;}
i=0;
while(i<16){*(reply+i)=0;i=i+1;}
*reply=1094930994;*(reply+1)=2;
*(reply+2)=*(h+3);*(reply+3)=*(h+4);
*(reply+8)=cursor;
i=0;
while(i<5){*(reply+10+i)=*(h+6+i);i=i+1;}
if(error==0){*(reply+7)=*(w+9);*(reply+8)=n;}
else{
if(error==17){*(reply+4)=1;*(reply+5)=3;*(reply+6)=*(w+3024);}
else{
if(error==20){*(reply+4)=1;*(reply+5)=*(w+3025);*(reply+6)=*(w+3026);}
else{
status=2;
if((error==8)|(error==12)|(error==13)|(error==16)|(error==19)){status=3;}
*(reply+4)=status;*(reply+9)=error;
}
}
}
ignored=syscall(0,0,0,0);
return 0;}
int qdir(int **cx,int slot){
int *h=0;
int value=0;
h=*(cx+34);
if(slot==32){return 49152+*(h+38);}
value=*(h+96+slot);
if((slot&3)==0){value=value+49152;}
return value;}

int *qptr(int **cx,int a){
int *p=0;
int *w=0;
int *h=0;
int offset=0;
int out=0;
h=*(cx+34);
w=*(cx+18);
out=49152+*(h+38);
if((a<49152)|((a&7)!=0)){return 0;}
if(a<out){return w+((a-49152)>>3);}
p=*(cx+26);
offset=a-out;
if(*(h+54)-8<offset){
if(*(w+3)==0){q3(cx,19);}
return p;}
return p+(offset>>3);}

int q0(int **cx,int c){
int *s=0;
int *w=0;
int length=0;
int value=0;
s=*(cx+10);
w=*(cx+18);
length=*(w+1);
if((c<0)|(length<=c)){return 0;}
value=*(s+(c>>3));
return (value>>((c&7)*8))&255;}
int q1(int **cx){
int c=0;
c=*qptr(cx,49152);
if((*qptr(cx,49160)<=c)){
return 0;
}
return q0(cx,c);
}
int q2(int **cx){
*qptr(cx,49152)=(*qptr(cx,49152)+1);
return 0;
}
/* A table reservation is retryable within the current request encoding.
   Report the whole failed reservation; the coordinator owns growth, quotas,
   cleanup and cumulative work. No partial artifact is published on failure. */
int qtabneed(int **cx,int table,int minimum){
int *w=*(cx+18);
int count=0;
if(*(w+3)!=0){return 0;}
*(w+3)=8;
if((table<0)|(6<table)){return 0;}
count=qdir(cx,table*4+1);
if((minimum<=count)|(4096<minimum)){return 0;}
*(w+3025)=32+table;*(w+3026)=minimum;*(w+3)=20;
return 0;}
int q3(int **cx,int bo){
int *w=0;
int *h=0;
int table=0;
int count=0;
int extra=4;
w=*(cx+18);
if(*(w+3)!=0){return 0;}
if((20<=bo)&(bo<=26)){
h=*(cx+34);table=bo-20;
count=qdir(cx,table*4+1);
return qtabneed(cx,table,count+1);
}
if((bo==17)|(bo==18)){
if(bo==18){extra=56;}
return qoutneed(cx,extra);
}
*(w+3)=bo;
return 0;}
/* Output bytes and live tail scratch share one selected arena. A failed
   reservation requests their checked combined extent, never a type refusal. */
int qoutneed(int **cx,int extra){
int *w=0;
int f=0;
int t=0;
int c=0;
int back=0;
int need=0;
int maximum=9223372036854775807;
w=*(cx+18);
if(*(w+3)!=0){return 0;}
f=*(w+9);t=*(w+2413);c=*(w+2415);
*(w+3)=19;
if((0<extra)&(0<=f)&(f<=t)&(t<=c)){
back=c-t;
if(back<=maximum-f){
need=f+back;
if(extra<=maximum-need){
need=need+extra;
if(c<need){*(w+3024)=need;*(w+3)=17;}
}
}
}
return 0;}
int qcomment(int mode,int ch,int next){
if((ch==0)|((ch==92)&((next==10)|(next==13)))){return 9;}
if(mode==5){if((ch==10)|(ch==13)){return 0;}return 5;}
if(mode==8){return 6;}
if((mode==7)&(ch==47)){return 0;}
if(ch==42){return 7;}
return 6;
}
int q4(int **cx){
int *s=0;
int *w=0;
int c=0;
int length=0;
int value=0;
int ch=0;
int next=0;
int mode=0;
s=*(cx+10);w=*(cx+18);c=*w;length=*(w+1);
if(c<0){return 0;}
while((c<length)&(*(w+3)==0)){
value=*(s+(c>>3));
if((mode==0)&((c&7)==0)&(8<=length-c)&(value==2314885530818453536)){c=c+8;}
else{
ch=(value>>((c&7)*8))&255;
if(mode==0){
if((0<ch)&(ch<=32)){c=c+1;}
else{
next=0;
if(c+1<length){next=q0(cx,c+1);}
if((ch!=47)|((next!=42)&(next!=47))){return 0;}
if(next==42){mode=8;}else{mode=5;}c=c+1;
}
}else{
next=0;
if(c+1<length){next=q0(cx,c+1);}
mode=qcomment(mode,ch,next);
if(mode==9){q3(cx,27);return 0;}
c=c+1;
}
}
*w=c;
}
if((mode!=0)&(mode!=5)){q3(cx,27);}
return 0;
}

int q7(int **cx,int g,int m){
int h=0;
int c=0;
int j=3;
if(m==4){
if((q0(cx,g)==103)&(q0(cx,g+1)==111)&(q0(cx,g+2)==116)&(q0(cx,g+3)==111)){return 109;}
if((q0(cx,g+0)==98)&(q0(cx,g+1)==111)&(q0(cx,g+2)==111)&(q0(cx,g+3)==108)){return 61;}
if((q0(cx,g+0)==116)&(q0(cx,g+1)==114)&(q0(cx,g+2)==117)&(q0(cx,g+3)==101)){*qptr(cx,49456)=5;*qptr(cx,49192)=1;return 4;}
}
if(m==5){if((q0(cx,g+0)==102)&(q0(cx,g+1)==97)&(q0(cx,g+2)==108)&(q0(cx,g+3)==115)&(q0(cx,g+4)==101)){*qptr(cx,49456)=5;*qptr(cx,49192)=0;return 4;}}
while(c<m){
h=(h<<5)|(q0(cx,g+c)-96);
c=c+1;}
if((m==3)&(h==9684)){j=1;}
if((m==6)&(h==(22094|(18612<<15)))){j=2;}
if((m==6)&(h==(21620|(20114<<15)))){j=15;}
if((m==7)&(h==(4262|(26117<<15)|(20<<30)))){j=16;}
if((m==4)&(h==(15021|(5<<15)))){j=17;}
if((m==4)&(h==(15652|(22<<15)))){j=18;}
if((m==4)&(h==(8242|(3<<15)))){j=19;}
if((m==6)&(h==(5606|(19770<<15)))){j=23;}
if((m==2)&(h==294)){j=24;}
if((m==4)&(h==(12901|(5<<15)))){j=25;}
if((m==5)&(h==(9605|(744<<15)))){j=26;}
if((m==7)&(h==(1420|(26211<<15)|(19<<30)))){j=34;}
if(m==11){if((q0(cx,g+0)==119)&(q0(cx,g+1)==114)&(q0(cx,g+2)==105)&(q0(cx,g+3)==116)&(q0(cx,g+4)==101)&(q0(cx,g+5)==95)&(q0(cx,g+6)==98)&(q0(cx,g+7)==121)&(q0(cx,g+8)==116)&(q0(cx,g+9)==101)&(q0(cx,g+10)==115)){j=35;}}
if(m==10){if((q0(cx,g+0)==114)&(q0(cx,g+1)==101)&(q0(cx,g+2)==97)&(q0(cx,g+3)==100)&(q0(cx,g+4)==95)&(q0(cx,g+5)==98)&(q0(cx,g+6)==121)&(q0(cx,g+7)==116)&(q0(cx,g+8)==101)&(q0(cx,g+9)==115)){j=36;}}
if(m==6){if((q0(cx,g)==109)&(q0(cx,g+1)==97)&(q0(cx,g+2)==108)&(q0(cx,g+3)==108)&(q0(cx,g+4)==111)&(q0(cx,g+5)==99)){j=37;}}
if(m==5){if((q0(cx,g)==97)&(q0(cx,g+1)==98)&(q0(cx,g+2)==111)&(q0(cx,g+3)==114)&(q0(cx,g+4)==116)){j=111;}}
if(m==6){if((q0(cx,g+0)==99)&(q0(cx,g+1)==97)&(q0(cx,g+2)==108)&(q0(cx,g+3)==108)&(q0(cx,g+4)==111)&(q0(cx,g+5)==99)){j=110;}}
if(m==7){if((q0(cx,g+0)==114)&(q0(cx,g+1)==101)&(q0(cx,g+2)==97)&(q0(cx,g+3)==108)&(q0(cx,g+4)==108)&(q0(cx,g+5)==111)&(q0(cx,g+6)==99)){j=108;}}
if(m==4){if((q0(cx,g)==102)&(q0(cx,g+1)==114)&(q0(cx,g+2)==101)&(q0(cx,g+3)==101)){j=38;}}
if(m==5){if(q0(cx,g)==115){
if((q0(cx,g+1)==114)&(q0(cx,g+2)==101)&(q0(cx,g+3)==99)&(q0(cx,g+4)==118)){j=41;}
if((q0(cx,g+1)==115)&(q0(cx,g+2)==101)&(q0(cx,g+3)==110)&(q0(cx,g+4)==100)){j=42;}
if((q0(cx,g+1)==115)&(q0(cx,g+2)==104)&(q0(cx,g+3)==117)&(q0(cx,g+4)==116)){j=43;}
}}
if(m==13){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==102)&(q0(cx,g+6)==105)&(q0(cx,g+7)==108)&(q0(cx,g+8)==101)&(q0(cx,g+9)==95)&(q0(cx,g+10)==114)&(q0(cx,g+11)==101)&(q0(cx,g+12)==102)){j=48;}}
if(m==12){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==102)&(q0(cx,g+6)==105)&(q0(cx,g+7)==108)&(q0(cx,g+8)==101)&(q0(cx,g+9)==95)&(q0(cx,g+10)==105)&(q0(cx,g+11)==111)){j=49;}}
if(m==15){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==98)&(q0(cx,g+6)==121)&(q0(cx,g+7)==116)&(q0(cx,g+8)==101)&(q0(cx,g+9)==95)&(q0(cx,g+10)==99)&(q0(cx,g+11)==104)&(q0(cx,g+12)==101)&(q0(cx,g+13)==99)&(q0(cx,g+14)==107)){j=53;}}
if(m==14){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==98)&(q0(cx,g+6)==121)&(q0(cx,g+7)==116)&(q0(cx,g+8)==101)&(q0(cx,g+9)==95)&(q0(cx,g+10)==112)&(q0(cx,g+11)==97)&(q0(cx,g+12)==105)&(q0(cx,g+13)==114)){j=54;}}
if(m==17){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==115)&(q0(cx,g+6)==116)&(q0(cx,g+7)==114)&(q0(cx,g+8)==105)&(q0(cx,g+9)==110)&(q0(cx,g+10)==103)&(q0(cx,g+11)==95)&(q0(cx,g+12)==115)&(q0(cx,g+13)==116)&(q0(cx,g+14)==97)&(q0(cx,g+15)==116)&(q0(cx,g+16)==101)){j=55;}}
if(m==6){if((q0(cx,g+0)==115)&(q0(cx,g+1)==105)&(q0(cx,g+2)==103)&(q0(cx,g+3)==110)&(q0(cx,g+4)==101)&(q0(cx,g+5)==100)){j=57;}}
if(m==8){if((q0(cx,g+0)==117)&(q0(cx,g+1)==110)&(q0(cx,g+2)==115)&(q0(cx,g+3)==105)&(q0(cx,g+4)==103)&(q0(cx,g+5)==110)&(q0(cx,g+6)==101)&(q0(cx,g+7)==100)){j=58;}}
if(m==5){if((q0(cx,g+0)==115)&(q0(cx,g+1)==104)&(q0(cx,g+2)==111)&(q0(cx,g+3)==114)&(q0(cx,g+4)==116)){j=59;}}
if(m==4){if((q0(cx,g+0)==108)&(q0(cx,g+1)==111)&(q0(cx,g+2)==110)&(q0(cx,g+3)==103)){j=60;}}
if(m==5){if((q0(cx,g+0)==95)&(q0(cx,g+1)==66)&(q0(cx,g+2)==111)&(q0(cx,g+3)==111)&(q0(cx,g+4)==108)){j=61;}}
if(m==5){if((q0(cx,g+0)==99)&(q0(cx,g+1)==111)&(q0(cx,g+2)==110)&(q0(cx,g+3)==115)&(q0(cx,g+4)==116)){j=62;}}
if(m==8){if((q0(cx,g+0)==118)&(q0(cx,g+1)==111)&(q0(cx,g+2)==108)&(q0(cx,g+3)==97)&(q0(cx,g+4)==116)&(q0(cx,g+5)==105)&(q0(cx,g+6)==108)&(q0(cx,g+7)==101)){j=63;}}
if(m==6){if((q0(cx,g+0)==115)&(q0(cx,g+1)==116)&(q0(cx,g+2)==97)&(q0(cx,g+3)==116)&(q0(cx,g+4)==105)&(q0(cx,g+5)==99)){j=64;}}
if(m==6){if((q0(cx,g+0)==101)&(q0(cx,g+1)==120)&(q0(cx,g+2)==116)&(q0(cx,g+3)==101)&(q0(cx,g+4)==114)&(q0(cx,g+5)==110)){j=65;}}
if(m==4){if((q0(cx,g+0)==97)&(q0(cx,g+1)==117)&(q0(cx,g+2)==116)&(q0(cx,g+3)==111)){j=66;}}
if(m==8){if((q0(cx,g+0)==114)&(q0(cx,g+1)==101)&(q0(cx,g+2)==103)&(q0(cx,g+3)==105)&(q0(cx,g+4)==115)&(q0(cx,g+5)==116)&(q0(cx,g+6)==101)&(q0(cx,g+7)==114)){j=67;}}
if((m==3)&((q0(cx,g+0)==102)&(q0(cx,g+1)==111)&(q0(cx,g+2)==114))){j=90;}
if((m==2)&((q0(cx,g+0)==100)&(q0(cx,g+1)==111))){j=91;}
if((m==6)&((q0(cx,g+0)==115)&(q0(cx,g+1)==119)&(q0(cx,g+2)==105)&(q0(cx,g+3)==116)&(q0(cx,g+4)==99)&(q0(cx,g+5)==104))){j=92;}
if((m==5)&((q0(cx,g+0)==98)&(q0(cx,g+1)==114)&(q0(cx,g+2)==101)&(q0(cx,g+3)==97)&(q0(cx,g+4)==107))){j=93;}
if((m==8)&((q0(cx,g+0)==99)&(q0(cx,g+1)==111)&(q0(cx,g+2)==110)&(q0(cx,g+3)==116)&(q0(cx,g+4)==105)&(q0(cx,g+5)==110)&(q0(cx,g+6)==117)&(q0(cx,g+7)==101))){j=94;}
if((m==4)&((q0(cx,g+0)==99)&(q0(cx,g+1)==97)&(q0(cx,g+2)==115)&(q0(cx,g+3)==101))){j=95;}
if((m==7)&((q0(cx,g+0)==100)&(q0(cx,g+1)==101)&(q0(cx,g+2)==102)&(q0(cx,g+3)==97)&(q0(cx,g+4)==117)&(q0(cx,g+5)==108)&(q0(cx,g+6)==116))){j=96;}
if((m==5)&(q0(cx,g)==117)&(q0(cx,g+1)==110)&(q0(cx,g+2)==105)&(q0(cx,g+3)==111)&(q0(cx,g+4)==110)){j=97;}
if(m==15){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==108)&(q0(cx,g+6)==111)&(q0(cx,g+7)==99)&(q0(cx,g+8)==97)&(q0(cx,g+9)==108)&(q0(cx,g+10)==101)&(q0(cx,g+11)==95)&(q0(cx,g+12)==114)&(q0(cx,g+13)==101)&(q0(cx,g+14)==102)){j=98;}}
if(m==17){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==108)&(q0(cx,g+6)==111)&(q0(cx,g+7)==99)&(q0(cx,g+8)==97)&(q0(cx,g+9)==108)&(q0(cx,g+10)==101)&(q0(cx,g+11)==95)&(q0(cx,g+12)==118)&(q0(cx,g+13)==97)&(q0(cx,g+14)==108)&(q0(cx,g+15)==117)&(q0(cx,g+16)==101)){j=99;}}
if(m==14){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==115)&(q0(cx,g+6)==116)&(q0(cx,g+7)==100)&(q0(cx,g+8)==105)&(q0(cx,g+9)==111)&(q0(cx,g+10)==95)&(q0(cx,g+11)==114)&(q0(cx,g+12)==101)&(q0(cx,g+13)==102)){j=100;}}
if(m==13){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==115)&(q0(cx,g+6)==116)&(q0(cx,g+7)==100)&(q0(cx,g+8)==105)&(q0(cx,g+9)==111)&(q0(cx,g+10)==95)&(q0(cx,g+11)==105)&(q0(cx,g+12)==111)){j=101;}}
if(m==20){if((q0(cx,g+0)==97)&(q0(cx,g+1)==110)&(q0(cx,g+2)==107)&(q0(cx,g+3)==97)&(q0(cx,g+4)==95)&(q0(cx,g+5)==110)&(q0(cx,g+6)==97)&(q0(cx,g+7)==116)&(q0(cx,g+8)==105)&(q0(cx,g+9)==118)&(q0(cx,g+10)==101)&(q0(cx,g+11)==95)&(q0(cx,g+12)==101)&(q0(cx,g+13)==118)&(q0(cx,g+14)==101)&(q0(cx,g+15)==110)&(q0(cx,g+16)==116)&(q0(cx,g+17)==95)&(q0(cx,g+18)==105)&(q0(cx,g+19)==111)){j=105;}}
if(m==14){if((q0(cx,g+0)==95)&(q0(cx,g+1)==95)&(q0(cx,g+2)==97)&(q0(cx,g+3)==110)&(q0(cx,g+4)==107)&(q0(cx,g+5)==97)&(q0(cx,g+6)==95)&(q0(cx,g+7)==99)&(q0(cx,g+8)==107)&(q0(cx,g+9)==100)&(q0(cx,g+10)==95)&(q0(cx,g+11)==97)&(q0(cx,g+12)==100)&(q0(cx,g+13)==100)){j=102;}}
if(m==14){if((q0(cx,g+0)==95)&(q0(cx,g+1)==95)&(q0(cx,g+2)==97)&(q0(cx,g+3)==110)&(q0(cx,g+4)==107)&(q0(cx,g+5)==97)&(q0(cx,g+6)==95)&(q0(cx,g+7)==99)&(q0(cx,g+8)==107)&(q0(cx,g+9)==100)&(q0(cx,g+10)==95)&(q0(cx,g+11)==115)&(q0(cx,g+12)==117)&(q0(cx,g+13)==98)){j=103;}}
if(m==14){if((q0(cx,g+0)==95)&(q0(cx,g+1)==95)&(q0(cx,g+2)==97)&(q0(cx,g+3)==110)&(q0(cx,g+4)==107)&(q0(cx,g+5)==97)&(q0(cx,g+6)==95)&(q0(cx,g+7)==99)&(q0(cx,g+8)==107)&(q0(cx,g+9)==100)&(q0(cx,g+10)==95)&(q0(cx,g+11)==109)&(q0(cx,g+12)==117)&(q0(cx,g+13)==108)){j=104;}}
if(m==14){if((q0(cx,g+0)==95)&(q0(cx,g+1)==95)&(q0(cx,g+2)==97)&(q0(cx,g+3)==110)&(q0(cx,g+4)==107)&(q0(cx,g+5)==97)&(q0(cx,g+6)==95)&(q0(cx,g+7)==99)&(q0(cx,g+8)==111)&(q0(cx,g+9)==117)&(q0(cx,g+10)==110)&(q0(cx,g+11)==116)&(q0(cx,g+12)==111)&(q0(cx,g+13)==102)){j=106;}}
if(m==6){if((q0(cx,g)==105)&(q0(cx,g+1)==110)&(q0(cx,g+2)==108)&(q0(cx,g+3)==105)&(q0(cx,g+4)==110)&(q0(cx,g+5)==101)){j=107;}}
return j;}
int q8(int **cx){
int g=0;
int m=0;
int n=0;
g=*qptr(cx,49152);
m=0;
n=q1(cx);
while(((((((65<=n)&(n<=90))|((97<=n)&(n<=122))|(n==95))|((48<=n)&(n<=57)))==1)&(*qptr(cx,49176)==0))){
m=(m+1);
if((63<m)){
q3(cx,2);
return 0;
}
q2(cx);
n=q1(cx);
}
*qptr(cx,49200)=g;
*qptr(cx,49208)=m;
*qptr(cx,49184)=q7(cx,g,m);
return 0;
}
int q9(int n){
int i=0;
i=(0-1);
if(((48<=n)&(n<=57))){
i=(n-48);
}
if(((65<=n)&(n<=70))){
i=(n-55);
}
if(((97<=n)&(n<=102))){
i=(n-87);
}
return i;
}
int q10(int **cx,int g){
int ad=0;
int i=0;
int c=0;
int ab=0;
ad=0;
while(((ad<4)&(*qptr(cx,49176)==0))){
i=0;
c=0;
while(((c<5)&(*qptr(cx,49176)==0))){
i=((i*10)+(q0(cx,((g+(ad*5))+c))-48));
c=(c+1);
}
ab=0;
if((ad==0)){
ab=18446;
}
if((ad==1)){
ab=74407;
}
if((ad==2)){
ab=37095;
}
if((ad==3)){
ab=51615;
}
if((i<ab)){
return 1;
}
if((ab<i)){
return 0;
}
ad=(ad+1);
}
return 1;
}
int q11(int **cx){
int i=0;
int l=0;
int ah=0;
int aq=0;
int n=0;
int r=0;
i=0;
l=0;
ah=0;
aq=0;
n=q1(cx);
r=0;
while((((48<=n)&(n<=57))&(*qptr(cx,49176)==0))){
r=(n-48);
if((aq==0)){
if((r!=0)){
aq=1;
ah=*qptr(cx,49152);
l=1;
}
}
else {
l=(l+1);
}
i=((i*10)+r);
q2(cx);
n=q1(cx);
}
if((20<l)){
q3(cx,3);
return 0;
}
if((l==20)){
if((q10(cx,ah)==0)){
q3(cx,3);
return 0;
}
}
*qptr(cx,49192)=i;
*qptr(cx,49184)=4;
return 0;
}
int q12(int **cx){
int i=0;
int l=0;
int aq=0;
int bq=0;
int r=0;
int n=0;
i=0;
l=0;
aq=0;
bq=0;
r=0;
n=0;
q2(cx);
q2(cx);
n=q1(cx);
r=q9(n);
while(((0<=r)&(*qptr(cx,49176)==0))){
bq=1;
if((aq==0)){
if((r!=0)){
aq=1;
l=1;
}
}
else {
l=(l+1);
}
i=((i<<4)|r);
q2(cx);
n=q1(cx);
r=q9(n);
}
if((bq==0)){
q3(cx,3);
return 0;
}
if((16<l)){
q3(cx,3);
return 0;
}
*qptr(cx,49192)=i;
*qptr(cx,49184)=4;
return 0;
}
int q13(int **cx){return qtnumber(cx);}
/* TC134 literal token: scratch bytes live in the existing backwards arena.
 * Metadata globals: head/current/emitted-count at 49400/49408/49416. */
int qlpeek(int **cx){
int n=q1(cx);
while((n==92)&(*qptr(cx,49152)+1<*qptr(cx,49160))){
if(q0(cx,*qptr(cx,49152)+1)==10){*qptr(cx,49152)=*qptr(cx,49152)+2;}
else{if((q0(cx,*qptr(cx,49152)+1)==13)&(*qptr(cx,49152)+2<*qptr(cx,49160))&(q0(cx,*qptr(cx,49152)+2)==10)){*qptr(cx,49152)=*qptr(cx,49152)+3;}
else{return n;}}
n=q1(cx);}
return n;
}
int qlget(int **cx){int n=qlpeek(cx);if(*qptr(cx,49152)<*qptr(cx,49160)){q2(cx);}return n;}
int qlput(int **cx,int out,int at,int byte){
int p=0;int shift=0;
if(out!=0){p=out+(at&(0-8));shift=(at&7)*8;*qptr(cx,p)=*qptr(cx,p)|((byte&255)<<shift);}
return at+1;
}
int qlutf(int **cx,int out,int at,int c){
if(c<=127){return qlput(cx,out,at,c);}
if(c<=2047){at=qlput(cx,out,at,192|(c>>6));}
else{if(c<=65535){at=qlput(cx,out,at,224|(c>>12));}
else{at=qlput(cx,out,at,240|(c>>18));at=qlput(cx,out,at,128|((c>>12)&63));}
at=qlput(cx,out,at,128|((c>>6)&63));}
return qlput(cx,out,at,128|(c&63));
}
int qszlit(int **cx){
int start=*qptr(cx,49152);int depth=*qptr(cx,69672);int groups=0;int n=0;int ch=0;
q4(cx);
while((q1(cx)==40)&(*qptr(cx,49176)==0)){
if(qcfcharge(cx,1)==0){*qptr(cx,69672)=depth;return 0;}
groups=groups+1;q2(cx);q4(cx);}
*qptr(cx,69672)=depth;
if(q1(cx)!=34){*qptr(cx,49152)=start;return 0;}
n=qlscan(cx,0,34);
if(*qptr(cx,49176)!=0){return 0;}
while((0<groups)&(q1(cx)==41)&(*qptr(cx,49176)==0)){q2(cx);q4(cx);groups=groups-1;}
ch=q1(cx);
if((groups!=0)|(ch==91)|(ch==40)|(ch==46)){*qptr(cx,49152)=start;return 0;}
if(qcfcharge(cx,4)==0){return 0;}
if((qsglimit(cx,2)<=n)|(qsglimit(cx,0)<=n)){q3(cx,13);return 0;}
q14(cx);return n+1;
}
int qlscan(int **cx,int out,int quote){
int at=0;int c=0;int d=0;int n=0;int value=0;int width=0;int low=0;int high=0;
while(*qptr(cx,49176)==0){
if(qlget(cx)!=quote){q3(cx,30);return 0;}
c=qlpeek(cx);
while((c!=quote)&(*qptr(cx,49176)==0)){
if((c==0)|(c==10)|(c==13)|(*qptr(cx,49160)<=*qptr(cx,49152))){q3(cx,30);return 0;}
c=qlget(cx);
if(c==92){
c=qlget(cx);value=0-1;
if((c==39)|(c==34)|(c==63)|(c==92)){value=c;}
if(c==97){value=7;}if(c==98){value=8;}if(c==102){value=12;}
if(c==110){value=10;}if(c==114){value=13;}if(c==116){value=9;}if(c==118){value=11;}
if((48<=c)&(c<=55)){
value=c-48;n=1;
while((n<3)&(48<=qlpeek(cx))&(qlpeek(cx)<=55)){
value=value*8+qlget(cx)-48;n=n+1;}
if(255<value){q3(cx,30);return 0;}
}
if(c==120){
value=0;n=0;d=q9(qlpeek(cx));
while((0<=d)&(*qptr(cx,49176)==0)){
if((15<value)|((value==15)&(15<d))){q3(cx,30);return 0;}
value=value*16+d;qlget(cx);n=n+1;d=q9(qlpeek(cx));}
if(n==0){q3(cx,30);return 0;}
}
if((c==117)|(c==85)){
width=4;if(c==85){width=8;}n=0;value=0;
while(n<width){d=q9(qlget(cx));if(d<0){q3(cx,30);return 0;}value=value*16+d;n=n+1;}
if((1114111<value)|((55296<=value)&(value<=57343))|((value<160)&(value!=36)&(value!=64)&(value!=96))){q3(cx,30);return 0;}
at=qlutf(cx,out,at,value);value=0-2;
}
if(value==0-1){q3(cx,30);return 0;}if(0<=value){at=qlput(cx,out,at,value);}
}else{
if(128<=c){
width=0;low=128;high=191;
if((194<=c)&(c<=223)){width=1;}
if((224<=c)&(c<=239)){width=2;if(c==224){low=160;}if(c==237){high=159;}}
if((240<=c)&(c<=244)){width=3;if(c==240){low=144;}if(c==244){high=143;}}
if(width==0){q3(cx,30);return 0;}
at=qlput(cx,out,at,c);n=0;
while(n<width){d=qlget(cx);if((d<low)|(high<d)){q3(cx,30);return 0;}
at=qlput(cx,out,at,d);low=128;high=191;n=n+1;}
}else{at=qlput(cx,out,at,c);}
}
c=qlpeek(cx);
}
qlget(cx);
if(quote==39){return at;}
q4(cx);if(qlpeek(cx)!=34){return at;}
}
return 0;
}
int qlliteral(int **cx,int quote){
if(quote==76){
int wm=0;int ws=0;int wc=0;int wd=0;int wv=0;int wn=0;
int wlow=128;int whigh=191;
while(wm!=9){
if(*qptr(cx,49160)<=*qptr(cx,49152)){q3(cx,30);return 0;}
if(qcfcharge(cx,4)==0){return 0;}
wc=q1(cx);q2(cx);
ws=wm;
if(ws==0){if(wc!=76){q3(cx,30);return 0;}wm=1;}
if(ws==1){if(wc!=39){q3(cx,30);return 0;}wm=2;}
if(ws==2){
    if((wc==0)|(wc==10)|(wc==13)|(wc==39)){q3(cx,30);return 0;}
    if(wc==92){wm=3;}
    else{
        if(wc<128){wv=wc;wm=8;}
        else{
            if((wc<194)|(244<wc)){q3(cx,30);return 0;}
            wm=7;wn=1;wv=wc&31;
            if(224<=wc){wn=2;wv=wc&15;}
            if(240<=wc){wn=3;wv=wc&7;}
            if(wc==224){wlow=160;}
            if(wc==237){whigh=159;}
            if(wc==240){wlow=144;}
            if(wc==244){whigh=143;}
        }
    }
}
if(ws==3){
    if((wc==39)|(wc==34)|(wc==63)|(wc==92)){wv=wc;wm=8;}
    if(wc==97){wv=7;wm=8;}
    if(wc==98){wv=8;wm=8;}
    if(wc==102){wv=12;wm=8;}
    if(wc==110){wv=10;wm=8;}
    if(wc==114){wv=13;wm=8;}
    if(wc==116){wv=9;wm=8;}
    if(wc==118){wv=11;wm=8;}
    if((48<=wc)&(wc<=55)){wv=wc-48;wn=1;wm=4;}
    if(wc==120){wm=5;}
    if(wc==117){wn=4;wm=6;}
    if(wc==85){wn=8;wm=6;}
    if(wm==3){q3(cx,30);return 0;}
}
if(ws==4){
    if(wc==39){wm=9;}
    else{
        if((wc<48)|(55<wc)|(wn>=3)){q3(cx,30);return 0;}
        wv=wv*8+wc-48;wn=wn+1;
    }
}
if((ws==5)|(ws==6)){
    if((ws==5)&(wc==39)&(wn!=0)){wm=9;}
    else{
        wd=q9(wc);
        if((wd<0)|(wv>=(17<<12))){q3(cx,30);return 0;}
        wv=wv*16+wd;
        if(ws==5){wn=1;}
        else{
            wn=wn-1;
            if(wn==0){
                if((wv<160)&(wv!=36)&(wv!=64)&(wv!=96)){q3(cx,30);return 0;}
                wm=8;
            }
        }
    }
}
if(ws==7){
    if((wc<wlow)|(whigh<wc)){q3(cx,30);return 0;}
    wv=wv*64+(wc&63);wn=wn-1;
    wlow=128;whigh=191;
    if(wn==0){wm=8;}
}
if(ws==8){if(wc!=39){q3(cx,30);return 0;}wm=9;}
}
if((wv>=(17<<16))|((55296<=wv)&(wv<=57343))){q3(cx,30);return 0;}
*qptr(cx,49456)=1;*qptr(cx,49192)=wv;*qptr(cx,49184)=4;return 0;
}
int start=*qptr(cx,49152);int end=0;int count=qlscan(cx,0,quote);int rec=0;int size=0;int i=0;
if(*qptr(cx,49176)!=0){return 0;}
end=*qptr(cx,49152);
if(quote==39){
if(count!=1){q3(cx,30);return 0;}
/* A one-byte character needs one temporary word, never an object reference. */
rec=qdir(cx,32)+*qptr(cx,68456)-8;if(rec<qdir(cx,32)+*qptr(cx,49224)+8){qoutneed(cx,16);return 0;}
*qptr(cx,rec)=0;*qptr(cx,49152)=start;qlscan(cx,rec,quote);*qptr(cx,49152)=end;
*qptr(cx,49456)=1;*qptr(cx,49192)=*qptr(cx,rec)&255;*qptr(cx,49184)=4;return 0;
}
size=32+q16(count+1,8);rec=*qptr(cx,68456)-size;
if(rec<*qptr(cx,49224)+8){qoutneed(cx,size+8);return 0;}*qptr(cx,68456)=rec;rec=qdir(cx,32)+rec;
i=0;while(i<size){*qptr(cx,rec+i)=0;i=i+8;}
*qptr(cx,rec)=*qptr(cx,49400);*qptr(cx,rec+8)=count+1;*qptr(cx,rec+16)=0-1;
*qptr(cx,49400)=rec;*qptr(cx,49408)=rec;*qptr(cx,49152)=start;qlscan(cx,rec+32,quote);*qptr(cx,49152)=end;
*qptr(cx,49184)=56;return 0;
}
int qlemit(int **cx,int rec){
if(65536<=*qptr(cx,rec+8)){q3(cx,30);return 0;}
if(*qptr(cx,49424)!=0){return 268435456+*qptr(cx,rec+8);}
if(*qptr(cx,68480)!=2){q3(cx,9);return 0;}
q35(cx,q32(22,0,0,29));*qptr(cx,rec+16)=*qptr(cx,49224)-112;*qptr(cx,49416)=*qptr(cx,49416)+1;
q35(cx,(57<<26));q35(cx,q33(38,4,0,0));
return 268435456+*qptr(cx,rec+8);
}
int qlpool(int **cx){
int rec=*qptr(cx,49400);int i=0;int size=0;
if(*qptr(cx,49416)==0){return 0;}q55(cx,*qptr(cx,49416));
while(rec!=0){
if(0<=*qptr(cx,rec+16)){
q55(cx,*qptr(cx,rec+16));q55(cx,*qptr(cx,rec+8));size=q16(*qptr(cx,rec+8),8);i=0;
while(i<size){q55(cx,*qptr(cx,rec+32+i));i=i+8;}
}
rec=*qptr(cx,rec);
}
return 0;
}
int qlinit(int **cx,int slot,int rec,int count){
int i=0;int byte=0;
if((*qptr(cx,68480)!=2)|(*qptr(cx,rec+8)-1>count)){q3(cx,9);return 0;}
q35(cx,q32(45,6,0,slot));q35(cx,q32(22,12,0,1));
while(i<count){
byte=0;if(i<*qptr(cx,rec+8)){byte=*qptr(cx,rec+32+(i&(0-8)));byte=(byte>>((i&7)*8))&255;}
q37(cx,byte);q35(cx,q33(43,4,6,0));q35(cx,q33(39,6,6,12));i=i+1;
}
return 0;
}
int qladecl(int **cx,int name,int d,int e){
int rec=0;int count=0;int slot=0;
if((d!=2)|(*qptr(cx,49184)!=20)){q3(cx,9);return 0;}q14(cx);
if(*qptr(cx,49184)!=56){q3(cx,9);return 0;}rec=*qptr(cx,49408);count=e-(1<<30);
if(count==0){count=*qptr(cx,rec+8);}if((count<=0)|(qsglimit(cx,2)<count)){q3(cx,13);return 0;}
slot=q43(cx,name,2|((count+(1<<30))<<32));qlinit(cx,slot,rec,count);q14(cx);
if(*qptr(cx,49184)!=9){q3(cx,10);return 0;}q14(cx);return 0;
}
int qlsizeof(int **cx){
int paren=0;int type=0;int count=1;int code=*qptr(cx,49224);int live=*qptr(cx,49416);int rec=0;int size=0;
size=qszlit(cx);if(*qptr(cx,49176)!=0){return 0;}
if(size!=0){q37(cx,size);*qptr(cx,49560)=size;return 12;}
*qptr(cx,49424)=*qptr(cx,49424)+1;
q14(cx);if(*qptr(cx,49184)==5){paren=1;q14(cx);}
if(qtstart(cx)==1){
rec=qtalloc(cx,16);if(rec==0){return 0;}type=qtspec(cx,0);type=qadecl(cx,type,1,rec);
}else{
if(paren==1){type=q47(cx,257);}else{type=q47(cx,267);}
if((type&(1<<47))!=0){q3(cx,9);return 0;}type=type&4294967295;
}
if(paren==1){if(*qptr(cx,49184)!=6){q3(cx,4);return 0;}q14(cx);}
size=q24(cx,type);if((size==0)|(*qptr(cx,49176)!=0)){q3(cx,9);return 0;}
*qptr(cx,49224)=code;*qptr(cx,49416)=live;rec=*qptr(cx,49400);
while(rec!=0){if(code-112<=*qptr(cx,rec+16)){*qptr(cx,rec+16)=0-1;}rec=*qptr(cx,rec);}
*qptr(cx,49424)=*qptr(cx,49424)-1;q37(cx,size*count);*qptr(cx,49560)=size*count;return 12;
}
int q14(int **cx) { q4(cx) ; if( (*qptr(cx,49176)) != 0 ) { (*qptr(cx,49184)) = 0 ; return 0 ; } if( (*qptr(cx,49160)) <= (*qptr(cx,49152)) ) { (*qptr(cx,49184)) = 0 ; return 0 ; } int n = q1(cx) ; if(n==76){
    if(*qptr(cx,49152)+1<*qptr(cx,49160)){
        if(q0(cx,*qptr(cx,49152)+1)==39){return qlliteral(cx,76);}
    }
}
if( ( n == 34 ) | ( n == 39 ) ) { return qlliteral(cx ,  n ) ; } if( (((65<=( n ))&(( n )<=90))|((97<=( n ))&(( n )<=122))|(( n )==95)) == 1 ) { return q8(cx) ; } if( ( 48 <= n ) & ( n <= 57 ) ) { return q13(cx) ; } int j = 0 ; if( n == 63 ) { q2(cx) ; (*qptr(cx,49184)) = 88 ; return 0 ; } if( n == 58 ) { q2(cx) ; (*qptr(cx,49184)) = 89 ; return 0 ; } if( ( n == 43 ) | ( n == 45 ) | ( n == 42 ) | ( n == 47 ) | ( n == 37 ) | ( n == 38 ) | ( n == 94 ) | ( n == 124 ) | ( n == 60 ) | ( n == 62 ) ) { int next = 0 ; int token = 0 ; next = q0(cx ,  (*qptr(cx,49152)) + 1 ) ; if( ( ( n == 43 ) & ( next == 43 ) ) | ( ( n == 45 ) & ( next == 45 ) ) ) { q2(cx) ; q2(cx) ; (*qptr(cx,49184)) = 86 + ( n == 45 ) ; return 0 ; } if( ( next == 61 ) | ( ( ( n == 60 ) | ( n == 62 ) ) & ( next == n ) & ( q0(cx ,  (*qptr(cx,49152)) + 2 ) == 61 ) ) ) { if( n == 43 ) { token = 76 ; } if( n == 45 ) { token = 77 ; } if( n == 42 ) { token = 78 ; } if( n == 47 ) { token = 79 ; } if( n == 37 ) { token = 80 ; } if( ( n == 60 ) & ( next == n ) ) { token = 81 ; } if( ( n == 62 ) & ( next == n ) ) { token = 82 ; } if( n == 38 ) { token = 83 ; } if( n == 94 ) { token = 84 ; } if( n == 124 ) { token = 85 ; } if( token != 0 ) { q2(cx) ; q2(cx) ; if( ( token == 81 ) | ( token == 82 ) ) { q2(cx) ; } (*qptr(cx,49184)) = token ; return 0 ; } } } if( n == 40 ) { j = 5 ; } if( n == 41 ) { j = 6 ; } if( n == 123 ) { j = 7 ; } if( n == 125 ) { j = 8 ; } if( n == 59 ) { j = 9 ; } if( n == 44 ) { j = 10 ; } if( n == 46 ) { j = 40 ; } if( n == 126 ) { j = 74 ; } if( n == 94 ) { j = 75 ; } if( n == 42 ) { j = 11 ; } if( ( n == 47 ) | ( n == 37 ) ) { q2(cx) ; if( q1(cx) == 61 ) { q3(cx ,  4 ) ; (*qptr(cx,49184)) = 0 ; return 0 ; } (*qptr(cx,49184)) = 51 + ( n == 37 ) ; return 0 ; } if( n == 38 ) { q2(cx) ; j = 12 ; if( q1(cx) == 38 ) { q2(cx) ; j = 44 ; } (*qptr(cx,49184)) = j ; return 0 ; } if( n == 91 ) { j = 13 ; } if( n == 93 ) { j = 14 ; } if( n == 43 ) { q2(cx) ; if( q1(cx) == 43 ) { q3(cx ,  4 ) ; (*qptr(cx,49184)) = 0 ; return 0 ; } (*qptr(cx,49184)) = 21 ; return 0 ; } if( n == 45 ) { q2(cx) ; if( q1(cx) == 45 ) { q3(cx ,  4 ) ; (*qptr(cx,49184)) = 0 ; return 0 ; } if( q1(cx) == 62 ) { q2(cx) ; (*qptr(cx,49184)) = 39 ; return 0 ; } (*qptr(cx,49184)) = 22 ; return 0 ; } if( n == 124 ) { q2(cx) ; j = 33 ; if( q1(cx) == 124 ) { q2(cx) ; j = 45 ; } (*qptr(cx,49184)) = j ; return 0 ; } if( n == 61 ) { q2(cx) ; if( q1(cx) == 61 ) { q2(cx) ; j = 29 ; } else { j = 20 ; } (*qptr(cx,49184)) = j ; return 0 ; } if( n == 60 ) { q2(cx) ; n = q1(cx) ; if( n == 61 ) { q2(cx) ; j = 28 ; } else { if( n == 60 ) { q2(cx) ; j = 31 ; } else { j = 27 ; } } (*qptr(cx,49184)) = j ; return 0 ; } if( n == 62 ) { q2(cx) ; if( q1(cx) == 62 ) { q2(cx) ; (*qptr(cx,49184)) = 32 ; return 0 ; } j = 46 ; if( q1(cx) == 61 ) { q2(cx) ; j = 47 ; } (*qptr(cx,49184)) = j ; return 0 ; } if( n == 33 ) { q2(cx) ; if( q1(cx) == 61 ) { q2(cx) ; (*qptr(cx,49184)) = 30 ; return 0 ; } (*qptr(cx,49184)) = 73 ; return 0 ; } if( j != 0 ) { (*qptr(cx,49184)) = j ; q2(cx) ; return 0 ; } q3(cx ,  1 ) ; (*qptr(cx,49184)) = 0 ; return 0 ; }
int q15(int **cx,int az,int bk){
int bl=0;
int br=0;
int c=0;
bl=az&255;az=az>>8;br=bk&255;bk=bk>>8;
if((bl!=br)){
return 0;
}
c=0;
while(((c<bl)&(*qptr(cx,49176)==0))){
if((q0(cx,(az+c))!=q0(cx,(bk+c)))){
return 0;
}
c=(c+1);
}
return 1;
}
int q16(int i,int x){
return (((i+x)-1)&(0-x));
}
int q20(int **cx, int g , int m ) { int at = qtlookup(cx, g , m , 0 ) ;
if(2<=*qptr(cx,68480)){
if(m==8){if((q0(cx,g+0)==95)&(q0(cx,g+1)==70)&(q0(cx,g+2)==108)&(q0(cx,g+3)==111)&(q0(cx,g+4)==97)&(q0(cx,g+5)==116)&(q0(cx,g+6)==49)&(q0(cx,g+7)==54)){return 16;}}
if(m==5){if((q0(cx,g+0)==102)&(q0(cx,g+1)==108)&(q0(cx,g+2)==111)&(q0(cx,g+3)==97)&(q0(cx,g+4)==116)){return 17;}}
if(m==6){if((q0(cx,g+0)==100)&(q0(cx,g+1)==111)&(q0(cx,g+2)==117)&(q0(cx,g+3)==98)&(q0(cx,g+4)==108)&(q0(cx,g+5)==101)){return 18;}}
if(m==9){if((q0(cx,g+0)==95)&(q0(cx,g+1)==70)&(q0(cx,g+2)==108)&(q0(cx,g+3)==111)&(q0(cx,g+4)==97)&(q0(cx,g+5)==116)&(q0(cx,g+6)==49)&(q0(cx,g+7)==50)&(q0(cx,g+8)==56)){return 19;}}
}
 if(at != 0 ) { if(( *qptr(cx,at + 24) == 1 ) ) { return *qptr(cx,at + 32) ; } } return 0 ; }
int q21(int **cx, int g , int m , int d ) { return qtbind(cx, ( g << 8 ) | m , 1 , d ) ; }
int q23(int **cx, int g , int m ,int kind) { int tag = qtlookup(cx, g , m , 1 ) ; int i = *qptr(cx,49272) ; int at = 0 ; if(tag != 0 ) { if(m != 0 ) { if(*qptr(cx,tag + 40) == *qptr(cx,49528) ) { if(*qptr(cx,tag + 24) != (4+kind*3) ) { q3(cx, 10 ) ; return 0 - 1 ; } return *qptr(cx,tag + 32) ; } } } if(qdir(cx, 17 ) <= i ) { qtabneed(cx,4,i+1); return 0 - 1 ; } at = qdir(cx, 16 ) + i * 48 ; *qptr(cx,at) = g ; *qptr(cx,at + 8) = m ; *qptr(cx,at + 16) = *qptr(cx,49280) ; *qptr(cx,at + 24) = 0 ; *qptr(cx,at + 32) = 0 ; *qptr(cx,at + 40) = 1|(kind<<34); *qptr(cx,49272) = i + 1 ; if(m != 0 ) { qtbind(cx, ( g << 8 ) | m , (4+kind*3),i) ; } return i ; }
int q24(int **cx,int d){
d=qtbare(cx,d);if(qtint(cx,d)==1){int bits=qtbits(cx,d);if(bits<=8){return 1;}if(bits==16){return 2;}return 8;}
if((16<=d)&(d<=19)){return 2<<(d-16);}

if((268435456<d)&(d<268500992)){return d-268435456;}
int ar=0;
int a=0;
ar=0;
a=0;
ar=0;
if((d==1)){
ar=8;
}
if((d==2)){
ar=1;
}
if((q18(cx,d)==1)){
ar=8;
{
ar=16;
}
}
if(((100<=d)&(d<4196))){
if((d-100)==*qptr(cx,49360)){return 0;}
a=(qdir(cx,16)+((d-100)*48));
ar=*qptr(cx,(a+32));
}
return ar;
}
int q25(int **cx,int d){
d=qtbare(cx,d);if(qtint(cx,d)==1){int bits=qtbits(cx,d);if(bits<=8){return 1;}if(bits==16){return 2;}return 8;}
if((16<=d)&(d<=19)){return 2<<(d-16);}

if((268435456<d)&(d<268500992)){return 1;}
int x=0;
int a=0;
x=0;
a=0;
x=1;
if((d==1)){
x=8;
}
if((q18(cx,d)==1)){
x=8;
{
x=16;
}
}
if(((100<=d)&(d<4196))){
a=(qdir(cx,16)+((d-100)*48));
x=*qptr(cx,(a+40))&65535;
}
return x;
}
int q26(int **cx) { int base = qtspec(cx,0) ; *qptr(cx,49536) = base ; return qtdeclarator(cx, base ) ; }
int qbflayout(int **cx,int g,int m,int d,int width){
int sb=qdir(cx,16)+*qptr(cx,49360)*48;int n=*qptr(cx,sb+24);int pos=*qptr(cx,49280);int size=q24(cx,d);int al=q25(cx,d);int start=0;int shift=0;int prev=0;int bits=0;int last=0;int i=0;int a=0;int limit=qsglimit(cx,0);
if(((*qptr(cx,68480)<2)|(qtint(cx,d)==0))|(qtbare(cx,d)==15)|(width<0)|(qtbits(cx,d)<width)|((width==0)&(m!=0))|((*qptr(cx,sb+40)&(1<<34))!=0)){q3(cx,13);return 0;}
if(qdir(cx,21)<=pos){q3(cx,25);return 0;}
while(i<n){a=qdir(cx,20)+(*qptr(cx,sb+16)+i)*40;if((m!=0)&(q15(cx,(g<<8)|m,(*qptr(cx,a)<<8)|*qptr(cx,a+8))==1)){q3(cx,10);return 0;}i=i+1;}
if(limit<*qptr(cx,sb+32)){q3(cx,13);return 0;}
start=*qptr(cx,sb+32)+((0-*qptr(cx,sb+32))&(al-1));
if((n!=0)&(width!=0)){prev=qdir(cx,20)+(*qptr(cx,sb+16)+n-1)*40;last=*qptr(cx,prev+32);bits=(last&127)+((last>>7)&63);
if(((last&(1<<31))!=0)&((last&127)!=0)&(qtrank(cx,*qptr(cx,prev+16))==qtrank(cx,d))&(q24(cx,*qptr(cx,prev+16))==size)&(bits+width<=size*8)){start=*qptr(cx,prev+24);shift=bits;}}
if(width==0){if(limit<start){q3(cx,13);return 0;}*qptr(cx,sb+32)=start;}else{if(shift==0){if((limit<start)|(limit-start<size)){q3(cx,13);return 0;}*qptr(cx,sb+32)=start+size;}}
a=qdir(cx,20)+pos*40;*qptr(cx,a)=g;*qptr(cx,a+8)=m;*qptr(cx,a+16)=d;*qptr(cx,a+24)=start;*qptr(cx,a+32)=(1<<31)|(shift<<7)|width;
*qptr(cx,49280)=pos+1;*qptr(cx,sb+24)=n+1;if((*qptr(cx,sb+40)&65535)<al){*qptr(cx,sb+40)=(*qptr(cx,sb+40)&(0-65536))|al;}*qptr(cx,sb+40)=*qptr(cx,sb+40)|(1<<37);return 0;}
int qbfpromote(int **cx,int packed){int d=packed&((1<<32)-1);int width=(packed>>34)&127;if((qtbare(cx,d)==10)&(width<64)){return 1;}return qtpromote(cx,d);}
int qbfkind(int **cx,int packed){int d=packed&((1<<32)-1);return ((packed>>34)&8191)|(q24(cx,d)<<13)|((qtunsigned(cx,d)==0)<<17)|((qtbare(cx,d)==5)<<18);}
int qbfread(int **cx,int packed){q35(cx,q33(38,2,4,0));q37(cx,qbfkind(cx,packed));q35(cx,q32(22,5,0,0));q35(cx,q32(22,6,0,0));q35(cx,q32(22,7,0,0));q35(cx,q32(22,1,0,7));q35(cx,q32(22,0,0,33));q35(cx,(57<<26));q35(cx,q33(10,4,0,0));return qbfpromote(cx,packed);}
int qbfstore(int **cx,int packed,int slot){int d=packed&((1<<32)-1);int value=qcfsave(cx,12);q37(cx,qbfkind(cx,packed));qcfload(cx,6,12,value);q35(cx,q32(22,5,0,0));q35(cx,q32(22,7,0,0));qcfload(cx,2,q17(cx,d),slot);q35(cx,q32(22,1,0,8));q35(cx,q32(22,0,0,33));q35(cx,(57<<26));q35(cx,q33(10,4,0,0));return qbfpromote(cx,packed);}
int qbfapply(int **cx,int packed,int slot,int op,int rightpost){
int d=packed&((1<<32)-1);int left=qbfpromote(cx,packed);int right=rightpost&((1<<32)-1);int post=rightpost>>32;int common=qtcommon(cx,left,right);int flags=0;int value=qcfsave(cx,12);
if((op==31)|(op==32)){common=left;}flags=qtunsigned(cx,common)|(post<<1);
q37(cx,qbfkind(cx,packed));qcfload(cx,6,12,value);qcfload(cx,2,q17(cx,d),slot);
q35(cx,q32(22,5,0,op));q35(cx,q32(22,7,0,flags));q35(cx,q32(22,1,0,9));q35(cx,q32(22,0,0,33));q35(cx,(57<<26));q35(cx,q33(10,4,0,0));return left;}
int qbfrow(int **cx,int field,int offset,int rec){int e=*qptr(cx,field+32);if(*qptr(cx,field+8)!=0){qurow(cx,rec,offset,q24(cx,*qptr(cx,field+16)));qukind(cx,rec,7+((e&8191)<<8));}return 0;}
int q27(int **cx,int g,int d){
int m=0;
int array=0;
int e=0;
int i=0;
int sb=0;
int f=0;
int az=0;
int c=0;
int a=0;
int ba=0;
int al=0;
int sz=0;
int s=0;
m=g&255;g=g>>8;e=d>>32;d=d&4294967295;
i=0;
sb=0;
f=0;
az=0;
c=0;
a=0;
ba=0;
al=0;
sz=0;
s=0;
if((1<<30)<=e){array=(1<<30);e=e-(1<<30);}
i=*qptr(cx,49360);
sb=(qdir(cx,16)+(i*48));
f=*qptr(cx,(sb+24));
az=*qptr(cx,(sb+16));
c=0;
a=0;
while(((c<f)&(*qptr(cx,49176)==0))){
a=(qdir(cx,20)+((az+c)*40));
if((q15(cx,((g<<8)|m),((*qptr(cx,a)<<8)|*qptr(cx,(a+8))))==1)){
q3(cx,10);
return 0;
}
c=(c+1);
}
ba=*qptr(cx,49280);
if((qdir(cx,21)<=ba)){
q3(cx,25);
return 0;
}
al=q25(cx,d);
sz=q24(cx,d);
if((((sz==0)|(e<=0))|(qsglimit(cx,2)<e))){
q3(cx,13);
return 0;
}
s=q16(*qptr(cx,(sb+32)),al);
if((*qptr(cx,sb+40)&(1<<34))!=0){s=0;}
if((qsglimit(cx,0)<(s+(sz*e)))){
q3(cx,13);
return 0;
}
a=(qdir(cx,20)+(ba*40));
*qptr(cx,a)=g;
*qptr(cx,(a+8))=m;
*qptr(cx,(a+16))=d;
*qptr(cx,(a+24))=s;
*qptr(cx,(a+32))=e+array;
*qptr(cx,49280)=(ba+1);
*qptr(cx,(sb+24))=(f+1);
if((*qptr(cx,sb+40)&(1<<34))==0){*qptr(cx,sb+32)=s+sz*e;}else{if(*qptr(cx,sb+32)<sz*e){*qptr(cx,sb+32)=sz*e;}}
if((*qptr(cx,sb+40)&65535)<al){
*qptr(cx,sb+40)=(*qptr(cx,sb+40)&(0-65536))|al;
}
return 0;
}
int q28(int **cx,int g,int m,int kind){
int i = q23(cx,g,m,kind) ;
 int old = *qptr(cx,49360) ;
 int sb = 0 ;
 int base = 0 ;
 int d = 0 ;
 int ns = 0 ;
 int nl = 0 ;
 int e = 0 ;
 int depth = 1 ;
 int before = 0 ;
 int copy = 0 ;
 int target = 0 ;
 int field = 0 ; int width=0;int named=0;
 if(i < 0) { return 0 ;
 } sb = qdir(cx,16) + i * 48 ;
 if(( *qptr(cx,sb + 24) != 0 ) | ( *qptr(cx,49184) != 7 )) { q3(cx,10) ;
 return 0 ;
 } *qptr(cx,49360) = i ;
 *qptr(cx,sb + 16) = *qptr(cx,49280) ;
 q14(cx) ;
 while(( *qptr(cx,49184) != 8 ) & ( *qptr(cx,49176) == 0 )) { before = *qptr(cx,49280) ;
 base = qtspec(cx,0) ;
 if(before != *qptr(cx,49280)) { if(qdir(cx,21) - *qptr(cx,49280) < *qptr(cx,sb + 24)) { qtabneed(cx,5,*qptr(cx,49280)+*qptr(cx,sb+24));
 return 0 ;
 } copy = 0 ;
 target = *qptr(cx,49280) ;
 while(copy < *qptr(cx,sb + 24)) { field = 0 ;
 while(field < 40) { *qptr(cx,qdir(cx,20) + ( target + copy ) * 40 + field) = *qptr(cx,qdir(cx,20) + ( *qptr(cx,sb + 16) + copy ) * 40 + field) ;
 field = field + 8 ;
 } copy = copy + 1 ;
 } *qptr(cx,49280) = target + copy ;
 *qptr(cx,sb + 16) = target ;
 } while(( base != 0 ) & ( *qptr(cx,49176) == 0 )) { field = qtalloc(cx,16) ;
 if(field == 0) { return 0 ;
 } ns=0;nl=0;d=base;if(*qptr(cx,49184)!=89){d=qadecl(cx,base,0,field);ns=*qptr(cx,field);nl=*qptr(cx,field+8);}e=1;qarehome(cx,sb);
if(nl!=0){named=named+1;}
if(*qptr(cx,49184)==89){q14(cx);int wu=*qptr(cx,49424);int wi=*qptr(cx,49488);if(*qptr(cx,49576)==2){*qptr(cx,49424)=0;*qptr(cx,49488)=0;}width=qtice(cx,1);*qptr(cx,49424)=wu;*qptr(cx,49488)=wi;if(*qptr(cx,49176)!=0){return 0;}qbflayout(cx,ns,nl,d,width);}else{if(nl==0){q3(cx,10);return 0;}q27(cx,(ns<<8)|nl,d|(e<<32));}
 if(*qptr(cx,49184) == 9) { q14(cx) ;
 base = 0 ;
 } else { if(*qptr(cx,49184) != 10) { q3(cx,10) ;
 return 0 ;
 } q14(cx) ;
 } } } if(( *qptr(cx,49184) != 8 ) | ( named == 0 )) { q3(cx,13) ;
 return 0 ;
 } q14(cx) ;
 *qptr(cx,sb + 32) = q16(*qptr(cx,sb+32),*qptr(cx,sb+40)&65535) ;
 ns = 0 ;
 while(ns < *qptr(cx,sb + 24)) { d = qtbare(cx,*qptr(cx,qdir(cx,20) + ( *qptr(cx,sb + 16) + ns ) * 40 + 16)) ;
 if(( 100 <= d ) & ( d < 4196 )) { nl = ( ( *qptr(cx,qdir(cx,16) + ( d - 100 ) * 48 + 40) >> 16 ) & 65535 ) + 1 ;
 if(depth < nl) { depth = nl ;
 } } ns = ns + 1 ;
 } if(( qsglimit(cx,0) < *qptr(cx,sb + 32) ) | ( qsglimit(cx,4) < depth )) { q3(cx,13) ;
 return 0 ;
 } *qptr(cx,sb + 40) = *qptr(cx,sb + 40) | ( depth << 16 ) ;
 *qptr(cx,49360) = old ;
 return i ;
 }
int q29(int **cx, int g , int m , int value ) { return qtbind(cx, ( g << 8 ) | m , 3 , value ) ; }
int q30(int **cx, int g , int m ) { int at = qtlookup(cx, g , m , 0 ) ; *qptr(cx,49496) = 0 ; if(at != 0 ) { if(( *qptr(cx,at + 24) == 3 ) ) { *qptr(cx,49496) = 1 ; return *qptr(cx,at + 32) ; } } return 0 ; }
int q31(int **cx, int g , int m ) { int value = 0 ; int ns = 0 ; int nl = 0 ; int first = 1 ; int explicit = 0 ; if(m != 0 ) { qtbind(cx, ( g << 8 ) | m , 5 , 1 ) ; } if(*qptr(cx,49184) != 7 ) { q3(cx, 10 ) ; return 0 ; } q14(cx) ; while(( *qptr(cx,49184) != 8 ) & ( *qptr(cx,49176) == 0 ) ) { if(*qptr(cx,49184) != 3 ) { q3(cx, 10 ) ; return 0 ; } ns = *qptr(cx,49200) ; nl = *qptr(cx,49208) ; q14(cx) ; explicit = *qptr(cx,49184) == 20 ; if(explicit == 1 ) { q14(cx) ; value = qtice(cx, 1 ) ; if(( qtunsigned(cx, *qptr(cx,49480) ) == 1 ) & ( value < 0 ) ) { q3(cx, 33 ) ; return 0 ; } } else { if(first == 0 ) { value = qtfold(cx, 22 | ( 1 << 8 ) , value , 0 - 1 ) ; } } q29(cx, ns , nl , value ) ; first = 0 ; if(*qptr(cx,49184) == 10 ) { q14(cx) ; } else { if(*qptr(cx,49184) != 8 ) { q3(cx, 10 ) ; return 0 ; } } } if(( first == 1 ) | ( *qptr(cx,49184) != 8 ) ) { q3(cx, 10 ) ; return 0 ; } q14(cx) ; return 0 ; }
int q32(int u,int bg,int ag,int bw){
return ((((u<<26)|(bg<<22))|(ag<<18))|((bw<<46)>>46));
}
int q33(int u,int bg,int o,int am){
return ((((u<<26)|(bg<<22))|(o<<18))|(am<<14));
}
int q35(int **cx,int ao){int c=*qptr(cx,49224);
if(*qptr(cx,49176)!=0){return 0;}
if((c<0)|((c&3)!=0)|(*qptr(cx,68456)<4)|(*qptr(cx,68456)-4<c)){q3(cx,17);return 0;}
qiset(cx,c,ao);*qptr(cx,49224)=c+4;return 0;}
int qpatch(int **cx,int c,int ao){
int end=*qptr(cx,49224);
if(*qptr(cx,49176)!=0){return 0;}
if((c<0)|((c&7)!=0)|(end<8)|(*qptr(cx,68456)<end)|(*qptr(cx,68472)<end)){q3(cx,4);return 0;}
if(end-8<c){q3(cx,4);return 0;}
*qptr(cx,qdir(cx,32)+c)=ao;
return 1;
}
int qiset(int **cx,int c,int ao){void *raw=*(cx+26);unsigned char *p=raw;
p[c]=ao&255;p[c+1]=(ao>>8)&255;p[c+2]=(ao>>16)&255;p[c+3]=(ao>>24)&255;return 0;}
int qiget(int **cx,int c){void *raw=*(cx+26);unsigned char *p=raw;
int a=p[c];int b=p[c+1];int d=p[c+2];int e=p[c+3];return a|(b<<8)|(d<<16)|(e<<24);}
int qipatch(int **cx,int c,int ao){int end=*qptr(cx,49224);
if(*qptr(cx,49176)!=0){return 0;}
if((c<0)|((c&3)!=0)|(end<4)|(*qptr(cx,68456)<end)|(*qptr(cx,68472)<end)|(end-4<c)){q3(cx,4);return 0;}
qiset(cx,c,ao);return 1;}

int q36(int **cx, int c , int y ) { int v = ( y >> 2 ) - ( c >> 2 ) ; if ( ( y < 112 ) | ( ( y & 3 ) != 0 ) | ( v < ( 0 - ( 1 << 21 ) ) ) | ( ( 1 << 21 ) - 1 < v ) ) { q3(cx, 35 ) ; return 0 ; } int op = qiget(cx, c ) >> 26 ; if ( ( op != 47 ) & ( op != 50 ) ) { q3(cx, 35 ) ; return 0 ; } return qipatch(cx, c , ( op << 26 ) | ( ( v << 42 ) >> 42 ) ) ; }
int q37(int **cx,int i){
int c=0;
int ak=0;
int bb=0;
if(((((0-131071)-1)<=i)&(i<=131071))){
q35(cx,q32(22,4,0,i));
return 0;
}
c=0;
ak=0;
bb=0;
q35(cx,q32(22,4,0,0));
q35(cx,q32(22,5,0,4));
while(((c<16)&(*qptr(cx,49176)==0))){
q35(cx,q33(6,4,4,5));
ak=((15-c)*4);
bb=((i>>ak)&15);
q35(cx,q32(22,0,0,bb));
q35(cx,q33(4,4,4,0));
c=(c+1);
}
return 0;
}
int q60(int **cx,int d,int e){
int n=0;
int z=0;
int length=0;
int a=0;
int end=0;
int r=0;
int at=0;
if(*qptr(cx,49176)!=0){return 0;}
n=*qptr(cx,68512);
if(((1<<17)<=n)){
q3(cx,8);
return 0;
}
z=(q24(cx,d)*e);
length=z;
if((z==0)){
q3(cx,9);
return 0;
}
a=q25(cx,d);
if((z<8)){
z=8;
}
end=q16((*qptr(cx,49296)+z),a);
if((qsglimit(cx,1)<q16(end+16,16))){
q3(cx,13);
return 0;
}
*qptr(cx,49296)=end;
if((*qptr(cx,68456)-*qptr(cx,49224))<56){q3(cx,18);return 0;}
r=*qptr(cx,68456)-48;
*qptr(cx,68456)=r;
at=((qdir(cx,32)+0)+r);
*qptr(cx,at)=n;
*qptr(cx,(at+8))=*qptr(cx,68504);
*qptr(cx,(at+16))=(0-end);
*qptr(cx,(at+24))=length;
*qptr(cx,(at+32))=a;
*qptr(cx,(at+40))=(1+((q18(cx,d)==1)*(e==1)*2));
*qptr(cx,68504)=at;
*qptr(cx,68512)=(n+1);
return n;
}
int q61(int **cx,int reg,int d){
int slot=0;
slot=reg>>8;reg=reg&255;
qtregconvert(cx,reg,d);
q35(cx,q32(45,8,0,slot));
if(((q18(cx,d)==1)==1)){
q35(cx,q32(41,reg,8,0));
}
else {
q35(cx,(q33(43,reg,8,0)+(qtwidth(cx,d))));
if(qtbare(cx,d)==19){q35(cx,q32(22,12,0,8));q35(cx,q33(39,8,8,12));q35(cx,q33(43,reg+1,8,0)+3);}
}
return 0;
}
int q62(int **cx,int reg,int d){
int slot=0;
slot=reg>>8;reg=reg&255;
q35(cx,q32(45,8,0,slot));
if(((q18(cx,d)==1)==1)){
q35(cx,q32(40,reg,8,0));
}
else {
q35(cx,(q33(42,reg,8,0)+(qtwidth(cx,d))));
if(qtbare(cx,d)==19){q35(cx,q32(22,12,0,8));q35(cx,q33(39,8,8,12));q35(cx,q33(42,reg+1,8,0)+3);}
}
qtregconvert(cx,reg,d);
return 0;
}
int q38(int **cx,int g,int m){
int e=0;
int c=0;
int a=0;
e=0;
c=0;
a=0;
e=*qptr(cx,49240);
c=0;
a=0;
while(((c<e)&(*qptr(cx,49176)==0))){
a=(qdir(cx,0)+(c*80));
if((q15(cx,((g<<8)|m),((*qptr(cx,a)<<8)|*qptr(cx,(a+8))))==1)){
return c;
}
c=(c+1);
}
return (0-1);
}
int qparam(int **cx, int a , int c ) { return (*qptr(cx,(*qptr(cx,a + 48)) + c * 32)) ; }
int q39(int **cx,int a) {int w=*qptr(cx,49344);int k=*qptr(cx,49352); int c = 0 ; if(qtbare(cx, *qptr(cx,a + 32) ) != qtbare(cx, w ) ) { return 0 ; } if((*qptr(cx,a + 40) != k)|(*qptr(cx,a+56)!=*qptr(cx,69840))) { return 0 ; } c = 0 ; while(c < k ) { if(qtbare(cx, qparam(cx, a, c) ) != qtbare(cx, *qptr(cx,*qptr(cx,69832)+c*32+0) ) ) { return 0 ; } c = c + 1 ; } return 1 ; }
int q40(int **cx,int g,int y){
int m=0;
int aw=0;
int w=0;
int k=0;
int fi=0;
int a=0;
int e=0;
int c=0;
int val=0;
int old=0;
m=g&255;g=g>>8;aw=y&1;y=y&(0-4);
w=0;
k=0;
fi=0;
a=0;
e=0;
c=0;
w=*qptr(cx,49344);
k=*qptr(cx,49352);
fi=q38(cx,g,m);
a=0;
if((0<=fi)){
a=(qdir(cx,0)+(fi*80));
if((q39(cx,a)==0)){
q3(cx,11);
return fi;
}
if((aw==1)){
if((*qptr(cx,(a+24))==1)){
q3(cx,5);
return fi;
}
*qptr(cx,(a+24))=1;
*qptr(cx,a+48)=*qptr(cx,69832);
*qptr(cx,(a+16))=y;
}
return fi;
}
e=*qptr(cx,49240);
if((qdir(cx,1)<=e)){
q3(cx,20);
return 0;
}
val=qfnmake(cx,w,*qptr(cx,69832),k*2+*qptr(cx,69840));
if(*qptr(cx,49176)!=0){return 0;}
a=(qdir(cx,0)+(e*80));
if((*qptr(cx,70040))!=0){
if((e>=(*qptr(cx,70040)))|((*qptr(cx,a))!=g)|((*qptr(cx,a+8))!=m)){q3(cx,10);return 0;}
(*qptr(cx,a+72))=(*qptr(cx,a+72))&64;}
else{(*qptr(cx,a+72))=0;}
*qptr(cx,a)=g;
*qptr(cx,(a+8))=m;
*qptr(cx,(a+16))=y;
*qptr(cx,(a+24))=aw;
*qptr(cx,(a+32))=w;
*qptr(cx,(a+40))=k;
*qptr(cx,a+48)=*qptr(cx,69832);*qptr(cx,a+56)=*qptr(cx,69840);*qptr(cx,a+64)=val;
*qptr(cx,49240)=e+1;return e;}
int q41(int **cx,int c,int fi){
int e=0;
int c6=0;
int a=0;
if((*qptr(cx,49424)!=0)|(*qptr(cx,49176)!=0)){return 0;}
e=0;
c6=0;
a=0;
e=*qptr(cx,49248);
if((qdir(cx,5)<=e)){
q3(cx,21);
return 0;
}
c6=(qdir(cx,0)+(fi*80));
if((*qptr(cx,(c6+24))==0)){
*qptr(cx,(c6+24))=2;
}
a=(qdir(cx,4)+(e*16));
*qptr(cx,a)=c;
*qptr(cx,(a+8))=fi;
*qptr(cx,49248)=(e+1);
return 0;
}
int qcsiname(int **cx,int ns,int nl){
if((nl!=17)&(nl!=18)){return 0;}
if(((q0(cx,ns+0)==95)&(q0(cx,ns+1)==95)&(q0(cx,ns+2)==97)&(q0(cx,ns+3)==110)&(q0(cx,ns+4)==107)&(q0(cx,ns+5)==97)&(q0(cx,ns+6)==95)&(q0(cx,ns+7)==99)&(q0(cx,ns+8)==50)&(q0(cx,ns+9)==51)&(q0(cx,ns+10)==95))==0){return 0;}
if(nl==17){if((q0(cx,ns+11)==109)&(q0(cx,ns+12)==101)&(q0(cx,ns+13)==109)&(q0(cx,ns+14)==99)&(q0(cx,ns+15)==104)&(q0(cx,ns+16)==114)){return 1;}}
if(nl==17){if((q0(cx,ns+11)==115)&(q0(cx,ns+12)==116)&(q0(cx,ns+13)==114)&(q0(cx,ns+14)==99)&(q0(cx,ns+15)==104)&(q0(cx,ns+16)==114)){return 2;}}
if(nl==18){if((q0(cx,ns+11)==115)&(q0(cx,ns+12)==116)&(q0(cx,ns+13)==114)&(q0(cx,ns+14)==114)&(q0(cx,ns+15)==99)&(q0(cx,ns+16)==104)&(q0(cx,ns+17)==114)){return 2;}}
if(nl==17){if((q0(cx,ns+11)==115)&(q0(cx,ns+12)==116)&(q0(cx,ns+13)==114)&(q0(cx,ns+14)==115)&(q0(cx,ns+15)==116)&(q0(cx,ns+16)==114)){return 3;}}
if(nl==18){if((q0(cx,ns+11)==115)&(q0(cx,ns+12)==116)&(q0(cx,ns+13)==114)&(q0(cx,ns+14)==112)&(q0(cx,ns+15)==98)&(q0(cx,ns+16)==114)&(q0(cx,ns+17)==107)){return 3;}}
return 0;}
int q42(int **cx, int bh , int ae ) { int to = 0 ; int from = 0 ; int tq = 0 ; int fq = 0 ; if ( ( qtint(cx, bh ) == 1 ) & ( qtint(cx, ae ) == 1 ) ) { return 1 ; } bh = qtbare(cx, bh ) ; ae = qtbare(cx, ae ) ;
if(bh==5){if(q18(cx,ae)==1){return qbooltruth(cx,ae);}}
 if ( bh == ae ) { return 1 ; } if ( ( q18(cx, bh ) == 1 ) & ( q18(cx, ae ) == 1 ) ) { to = q19(cx, bh ) ; from = q19(cx, ae ) ; tq = qtqual(cx, to ) ; fq = qtqual(cx, from ) ; if ( ( fq & tq ) != fq ) { return 0 ; } to = qtbare(cx, to ) ; from = qtbare(cx, from ) ; if ( qacompat(cx, to , from ) == 1 ) { return 1 ; } if ( ( ( to == 3 ) | ( from == 3 ) ) & ( qctype(cx, bh ) == 0 ) & ( qctype(cx, ae ) == 0 ) ) { return 1 ; } return 0 ; } if ( ( q18(cx, bh ) == 1 ) & ( qtint(cx, ae ) == 1 ) & ( (*qptr(cx,49368)) == 1 ) ) { q35(cx,q32(22,5,0,0));return 1 ; } return 0 ; }
int q43(int **cx,int g,int d){
int m=0;
int e=0;
int vc=0;
int array=0;
int c=0;
int a=0;
int slot=0;
int sz=0;
int al=0;
int aj=0;
int bi=0;
m=g&255;g=g>>8;e=d>>32;d=d&4294967295;
vc=0;
array=0;
c=0;
a=0;
slot=0;
sz=0;
al=0;
aj=0;
bi=0;
array=0;
if((1&((1<<30)<=e))){
array=1;
e=(e-(1<<30));
}
vc=*qptr(cx,49288);
qtbind(cx,(g<<8)|m,2,vc);if(*qptr(cx,49176)!=0){return 0;}
c=0;
a=0;

if((qdir(cx,9)<=vc)){
q3(cx,22);
return 0;
}
if(((d==3)|(e<=0))){
q3(cx,9);
return 0;
}
if((qsglimit(cx,2)<e)){
q3(cx,13);
return 0;
}
{
slot=q60(cx,d,e);qcfdecl(cx,slot);
a=(qdir(cx,8)+(vc*40));
*qptr(cx,a)=g;
*qptr(cx,(a+8))=m;
*qptr(cx,(a+16))=d;
*qptr(cx,(a+24))=slot;
*qptr(cx,(a+32))=(e+(array*(1<<30)));
*qptr(cx,49288)=(vc+1);
return slot;
}
sz=(q24(cx,d)*e);
al=q25(cx,d);
aj=q16(*qptr(cx,49296),al);
bi=sz;
if((bi<8)){
bi=8;
}
aj=(aj+bi);
if((qsglimit(cx,1)<aj)){
q3(cx,13);
return 0;
}
*qptr(cx,49296)=aj;
a=(qdir(cx,8)+(vc*40));
*qptr(cx,a)=g;
*qptr(cx,(a+8))=m;
*qptr(cx,(a+16))=d;
*qptr(cx,(a+24))=(0-aj);
*qptr(cx,(a+32))=e;
*qptr(cx,49288)=(vc+1);
return (0-aj);
}
int q44(int **cx, int g , int m ) { int at = qtlookup(cx, g , m , 0 ) ; if(at != 0 ) { if(*qptr(cx,at + 24) == 2 ) { return *qptr(cx,at + 32) ; } } return 0 - 1 ; }
int q45(int **cx,int vi){
int a=qdir(cx,8)+vi*40;int d=*qptr(cx,a+16);int e=*qptr(cx,a+32);int slot=*qptr(cx,a+24);
q35(cx,q32(45,4,0,slot));
if(1<e){d=qamake(cx,d,e&((1<<30)-1));}
return d|(1<<33)|((vi+1)<<48);
}
int q46(int **cx,int s,int d){
qtconvert(cx,d);

{
return q61(cx,(4|(s<<8)),d);
}
q35(cx,q32((33+((d==2)*4)),4,13,s));
return 0;
}
int qbooltruth(int **cx,int d){
if(*qptr(cx,49176)!=0){return 0;}
if((qtint(cx,d)==0)&((q18(cx,d)==1)==0)){q3(cx,9);return 0;}
if(q18(cx,d)==1){
q35(cx,q33(4,12,4,5));q35(cx,q32(21,0,12,0));
}else{q35(cx,q32(21,0,4,0));}
q35(cx,q32(22,4,0,0));
q35(cx,(48<<26)|2);
q35(cx,q32(22,4,0,1));
if(*qptr(cx,49176)!=0){return 0;}
return 1;
}
int qboolpatch(int **cx,int packed,int target){
int c=packed&4294967295;
int cond=packed>>32;
int end=*qptr(cx,49224);
int v=0;
if(*qptr(cx,49176)!=0){return 0;}
if((end<4)|(c<0)|((c&3)!=0)|((cond!=0)&(cond!=1))){q3(cx,4);return 0;}
if((end-4<c)|(target<c+4)|(end<target)|((target&3)!=0)){q3(cx,4);return 0;}
v=(target-c)>>2;
if(((1<<21)-1)<v){q3(cx,4);return 0;}
return qipatch(cx,c,((48<<26)|(cond<<22)|v));
}
int qbinary(int **cx,int left,int right){
int o=left&4294967295;
int u=(left>>32)&255;
int lz=left>>40;
int am=right&4294967295;
int rz=right>>32;
int sz=0;
int at=0;
int ax=0;
int handled=0;
if(*qptr(cx,49176)!=0){return 0;}
{
if(((u==22)&(q18(cx,o)==1)&(q18(cx,am)==1))|(((u==27)|(u==28)|(u==46)|(u==47))&((q18(cx,o)==1)|(q18(cx,am)==1)))){
if((q18(cx,o)==0)|(q18(cx,am)==0)|(qctype(cx,o)!=0)|(qctype(cx,am)!=0)){q3(cx,9);return 0;}
at=qtbare(cx,q19(cx,o));ax=qtbare(cx,q19(cx,am));
if((q24(cx,at)==0)|(q24(cx,ax)==0)|(qacompat(cx,at,ax)==0)){q3(cx,9);return 0;}
q35(cx,q33(38,2,6,0));
if(u==22){
sz=q24(cx,at);if(sz!=q24(cx,ax)){q3(cx,9);return 0;}
q35(cx,q33(38,6,4,0));q37(cx,sz);q35(cx,q32(22,5,0,0));
q35(cx,q32(22,1,0,14));o=11;
}else{o=1;
q35(cx,q32(22,1,0,10+(u==28)+(u==46)*2+(u==47)*3));}
q35(cx,q32(22,0,0,33));q35(cx,(57<<26));q35(cx,q33(10,4,0,0));
handled=1;
}else{
if((((u==29)|(u==30))&(((q18(cx,o)==1)==1)|((q18(cx,am)==1)==1)))){
if(((q18(cx,o)==1)==0)){
if(((qtint(cx,o)==0)|(lz!=1))){
q3(cx,9);
return 0;
}
q35(cx,q32(22,7,0,0));
}
if(((q18(cx,am)==1)==0)){
if(((qtint(cx,am)==0)|(rz!=1))){
q3(cx,9);
return 0;
}
q35(cx,q32(22,5,0,0));
}
if((q18(cx,o)==1)&(q18(cx,am)==1)){if(q42(cx,o,am)==0){if(q42(cx,am,o)==0){q3(cx,9);return 0;}}}
q35(cx,q33(5,12,6,4));
q35(cx,q33(5,10,7,5));
q35(cx,q33(4,12,12,10));
q35(cx,q32(21,0,12,0));
q35(cx,q32(22,4,0,0));
q35(cx,(((48<<26)|((u==29)<<22))|2));
q35(cx,q32(22,4,0,1));
o=1;
handled=1;
}
else {
if(((q18(cx,o)==1)==1)){
if((((u!=21)&(u!=22))|((qtint(cx,am)==0)))){
q3(cx,9);
return 0;
}
sz=q24(cx,(q19(cx,o)));
if((sz==0)){
q3(cx,9);
return 0;
}
q35(cx,q33(10,12,4,0));
if((u==22)){
q37(cx,(1<<63));
q35(cx,q33(9,0,12,4));
q35(cx,(((48<<26)|(1<<22))|3));
q35(cx,q32(22,10,0,0));
q35(cx,q33(39,4,10,12));
q35(cx,q32(22,4,0,0));
q35(cx,q33(2,12,4,12));
}
qsgscale(cx,sz);
}
else {
if(((q18(cx,am)==1)==1)){
if(((u!=21)|((qtint(cx,o)==0)))){
q3(cx,9);
return 0;
}
sz=q24(cx,(q19(cx,am)));
if((sz==0)){
q3(cx,9);
return 0;
}
q35(cx,q33(10,12,6,0));q35(cx,q33(38,6,4,0));qsgscale(cx,sz);
o=am;
}
else {
if((((qtint(cx,o)==0))|((qtint(cx,am)==0)))){
q3(cx,9);
return 0;
}
q35(cx,q33(10,5,6,0));
}
}
}
}
}
if((((q18(cx,o)==1)==0)&(handled==0))){
o=qtarith(cx,u,o,am);

}
return o;
}
int qubool(int **cx,int d){int done=0;if(qtbare(cx,d)!=5){return 0;}q35(cx,q32(21,0,4,1));done=qcfbranch(cx,8);q35(cx,q32(22,6,0,0));q35(cx,q32(22,7,0,0));q35(cx,q33(42,4,6,0));qcfpatch(cx,done,*qptr(cx,49224));return 0;}
int qvalue(int **cx,int packed){
int d=packed&((1<<32)-1);
if(((1<<28)<d)&(d<((1<<28)+65536))){return q17(cx,2);}
if(*qptr(cx,49176)!=0){return 0;}if((packed&(1<<47))!=0){qcfaccess(cx,((packed>>48)&65535),0);return qbfread(cx,packed);}
if(qaarray(cx,d)==1){if(2<=*qptr(cx,68480)){qsgview(cx,0,q24(cx,d));}return q17(cx,qaelem(cx,d));}
if((qctype(cx,d)!=0)&(q18(cx,d)==0)){return q17(cx,d);}
if((((packed>>33)&1))==0){return d;}
if((100<=qtbare(cx,d))&(qtbare(cx,d)<4196)){return d;}
if((qtint(cx,d)==0)&(q18(cx,d)==0)&((qtbare(cx,d)<16)|(19<qtbare(cx,d)))){q3(cx,9);return 0;}
if(2<=*qptr(cx,68480)){
if(q18(cx,d)==1){q35(cx,q32(40,4,4,0));}
else{if(qtbare(cx,d)==19){q35(cx,q32(22,12,0,8));q35(cx,q33(39,8,4,12));q35(cx,q33(42,4,4,0)+3);q35(cx,q33(42,5,8,0)+3);}else{q35(cx,q33(42,4,4,0)+qtwidth(cx,d));}}
}else{q35(cx,q32(qtrawop(cx,d,0),4,4,0));}
qcfaccess(cx,((packed>>48)&65535),0);qubool(cx,d);qtconvert(cx,d);return qtbare(cx,d);
}
int qindex(int **cx,int packed){
int left=qvalue(cx,packed);
int slot=0;
int right=0;
int dt=0;
if(*qptr(cx,49176)!=0){return 0;}
if((left!=1)&(left!=2)&(left<65536)){q3(cx,9);return 0;}
slot=q60(cx,left,1);q61(cx,4|(slot<<8),left);
q14(cx);right=q47(cx,0);
if(*qptr(cx,49176)!=0){return 0;}
if(*qptr(cx,49184)!=14){q3(cx,4);return 0;}
q62(cx,6|(slot<<8),left);
dt=qbinary(cx,left|(21<<32),right);
if((dt<65536)|(*qptr(cx,49176)!=0)){q3(cx,9);return 0;}
q14(cx);return (q19(cx,dt))|(1<<33);
}

int qfptr(int **cx,int at,int mode){
int slot=0;int type=65539-mode;
if(mode==0){if(((q18(cx,at)==1)==0)&((qtint(cx,at)==0)|(*qptr(cx,49368)!=1))){q3(cx,9);return 0;}}
else{if((at!=65538)&((qtint(cx,at)==0)|(*qptr(cx,49368)!=1))){q3(cx,9);return 0;}}
if(qtint(cx,at)==1){q35(cx,q32(22,5,0,0));}
slot=q60(cx,type,1);q61(cx,4|(slot<<8),type);return slot;
}
int qfemit(int **cx,int j,int slots){
int t2=slots&((1<<32)-1);int t3=slots>>32;
if(j==49){q62(cx,(4|(t2<<8)),65538);q62(cx,(6|(t3<<8)),1);q35(cx,q32(22,7,0,0));}
else{q35(cx,q32(22,4,0,0));q35(cx,q32(22,5,0,0));}
q35(cx,q32(22,0,0,26+(j==49)));q35(cx,(57<<26));
if(j==48){q35(cx,q33(38,4,0,0));return 65539;}
q35(cx,q33(10,4,0,0));return 1;

}
int qfile(int **cx,int j){
int at=0;int t0=0;int t1=0;int t2=0;int t3=0;

q14(cx);if(*qptr(cx,49184)!=5){q3(cx,4);return 0;}
q14(cx);at=q47(cx,1);if((qtint(cx,at)==0)){q3(cx,9);return 0;}
t0=q60(cx,1,1);q61(cx,(4|(t0<<8)),1);
if(*qptr(cx,49184)!=10){q3(cx,12);return 0;}q14(cx);at=q47(cx,1);
t1=qfptr(cx,at,0);
if(j==49){
if(*qptr(cx,49184)!=10){q3(cx,12);return 0;}q14(cx);at=q47(cx,1);
t2=qfptr(cx,at,1);
if(*qptr(cx,49184)!=10){q3(cx,12);return 0;}q14(cx);at=q47(cx,1);
if((qtint(cx,at)==0)){q3(cx,9);return 0;}
t3=q60(cx,1,1);q61(cx,(4|(t3<<8)),1);
}
if(*qptr(cx,49184)!=6){q3(cx,12);return 0;}q14(cx);
q62(cx,(1|(t0<<8)),1);q62(cx,(2|(t1<<8)),65539);
return qfemit(cx,j,t2|(t3<<32));
}
int qstring(int **cx,int j){
int a=0;int b=0;int c=0;int d=0;int at=0;
int nk=0;int nv=0;int mk=0;int mv=0;int pc=0;int bad=0;int done=0;
q14(cx);if(*qptr(cx,49184)!=5){q3(cx,4);return 0;}q14(cx);
at=q47(cx,1);a=qfptr(cx,at,0);
if(*qptr(cx,49184)!=10){q3(cx,12);return 0;}q14(cx);at=q47(cx,1);nk=*qptr(cx,49552);nv=*qptr(cx,49560);
if(((j==54)|(j==100)|(j==101))|(j==98)){b=qfptr(cx,at,0);}else{
if((qtint(cx,at)==0)){q3(cx,9);return 0;}b=q60(cx,1,1);q61(cx,4|(b<<8),1);}
if(j!=55){
if(*qptr(cx,49184)!=10){q3(cx,12);return 0;}q14(cx);at=q47(cx,1);mk=*qptr(cx,49552);mv=*qptr(cx,49560);
if((qtint(cx,at)==0)){q3(cx,9);return 0;}c=q60(cx,1,1);q61(cx,4|(c<<8),1);
}
if((j==54)|(j==100)|(j==101)){
if(*qptr(cx,49184)!=10){q3(cx,12);return 0;}q14(cx);at=q47(cx,1);
if((qtint(cx,at)==0)){q3(cx,9);return 0;}d=q60(cx,1,1);q61(cx,4|(d<<8),1);
}
if(*qptr(cx,49184)!=6){q3(cx,12);return 0;}q14(cx);
q62(cx,2|(a<<8),65539);
if((j==54)|(j==100)|(j==101)){q62(cx,4|(b<<8),65539);q62(cx,1|(c<<8),1);q62(cx,6|(d<<8),1);}
else{if(j==98){q62(cx,4|(b<<8),65539);q62(cx,1|(c<<8),1);}else{q62(cx,1|(b<<8),1);if((j==53)|(j==99)){q62(cx,4|(c<<8),1);}}}
if((j==53)&(mk==1)&(*qptr(cx,49424)==0)){
if((mv==2)&(nk==1)&(nv==1)){
pc=*qptr(cx,49224);q35(cx,q33(42,4,2,0));
*qptr(cx,69864)=0;*qptr(cx,69872)=0-1;qcallsite(cx,pc,1,0);if(*qptr(cx,49176)!=0){return 0;}*qptr(cx,*qptr(cx,69848)+48)=2;
return 1;
}
if((mv==3)&((nk==0)|((0<=nv)&(nv<=255)))){
if(nk==0){q35(cx,q32(21,0,1,255));bad=qcfbranch(cx,9);}
pc=*qptr(cx,49224);q35(cx,q33(43,1,2,0));
*qptr(cx,69864)=0;*qptr(cx,69872)=0-1;qcallsite(cx,pc,1,0);if(*qptr(cx,49176)!=0){return 0;}*qptr(cx,*qptr(cx,69848)+48)=3;
q37(cx,0);
if(nk==0){
done=qcfbranch(cx,15);qcfpatch(cx,bad,*qptr(cx,49224));
q35(cx,q32(22,0,0,30));q35(cx,(57<<26));q35(cx,q33(10,4,0,0));qcfpatch(cx,done,*qptr(cx,49224));
}
return 1;
}}
if((j==100)|(j==101)){q35(cx,q32(22,0,0,36+(j==101)));}else{if(j==98){q35(cx,q32(22,0,0,34));}else{if(j==99){q37(cx,0);q35(cx,q33(10,5,4,0));q62(cx,4|(c<<8),1);q35(cx,q32(22,0,0,35));}else{q35(cx,q32(22,0,0,j-23));}}}q35(cx,(57<<26));
if((j==55)|(j==98)|(j==100)){q35(cx,q33(38,4,0,0));if((j==98)|(j==100)){return 65539;}return 65538;}
q35(cx,q33(10,4,0,0));return 1;
}
int qcfbinary(int **cx,int bu){
int effects=0;int identity=0;int known=0;int value=0;int inactive=0;
int o=0;
int s=0;
int u=0;
int z=0;
int am=0;
int nz=0;
int lz=0;
int packed=0;
int cp=0;

o=0;
s=0;
u=0;
z=0;
am=0;
nz=0;
lz=0;
packed=0;
packed=q63(cx);known=*qptr(cx,49552);value=*qptr(cx,49560);
o=(packed&4294967295);
nz=(packed>>32)&1;
while(*qptr(cx,49176)==0){
u=*qptr(cx,49184);
z=qtprec(cx,u);
if((z<(bu&255))){
*qptr(cx,49552)=known;*qptr(cx,49560)=value;
*qptr(cx,49368)=nz;
*qptr(cx,49320)=o;
if((bu&256)!=0){return packed;}
return qvalue(cx,packed);
}
o=qvalue(cx,packed);
if((u==44)|(u==45)){
if(qbooltruth(cx,o)==0){return 0;}
q35(cx,q32(21,0,4,0));
cp=*qptr(cx,49224);
q35(cx,(48<<26)|((u==45)<<22));
effects=*qptr(cx,69752);*qptr(cx,69752)=0;q14(cx);
inactive=*qptr(cx,49488);if(known==1){if(((u==44)&(value==0))|((u==45)&(value!=0))){*qptr(cx,49488)=1;}}
am=q47(cx,z+1);*qptr(cx,49488)=inactive;qcfmerge(cx,effects,0);
if(known==1){if(((u==44)&(value==0))|((u==45)&(value!=0))){value=u==45;}else{known=*qptr(cx,49552);value=*qptr(cx,49560)!=0;}}
if(qbooltruth(cx,am)==0){return 0;}
if(qboolpatch(cx,cp|((u==45)<<32),*qptr(cx,49224))==0){return 0;}
o=1;nz=0;
}else{
s=0;
{
s=q60(cx,o,1);
q61(cx,(4|(s<<8)),o);
}
q14(cx);
lz=nz;
nz=0;
effects=*qptr(cx,69752);*qptr(cx,69752)=0;am=q47(cx,(z+1));qcfmerge(cx,effects,1);
{
q62(cx,(6|(s<<8)),o);
packed=o|(u<<32)|(lz<<40);
if((known==1)&(*qptr(cx,49552)==1)&(qtint(cx,o)==1)&(qtint(cx,am)==1)){
*qptr(cx,49568)=*qptr(cx,49560);*qptr(cx,49560)=value;value=qtconstbinary(cx,u,o,am);
}else{known=0;}
o=qbinary(cx,packed,am|(*qptr(cx,49368)<<32));
if(o==0){return 0;}
}
}
packed=o|(nz<<32);
}
*qptr(cx,49552)=known;*qptr(cx,49560)=value;
*qptr(cx,49368)=nz;
*qptr(cx,49320)=o;
return o;
}
int q48(int **cx) { int k = 0 ; int d = 0 ; int out = 0 ; int head = 0 ; int tail = 0 ; int node = 0 ; int params = 0 ; int i = 0 ; (*qptr(cx,69832)) = 0 ; (*qptr(cx,69840)) = 0 ; if ( (*qptr(cx,49184)) == 6 ) { return 0 ; } if ( (*qptr(cx,49184)) == 18 ) { q4(cx) ; if ( q1(cx) == 41 ) { q14(cx) ; return 0 ; } } while ( ( (*qptr(cx,49184)) != 6 ) & ( (*qptr(cx,49176)) == 0 ) ) { if ( (*qptr(cx,49184)) == 40 ) { if ( k == 0 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; if ( (*qptr(cx,49184)) != 40 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; if ( (*qptr(cx,49184)) != 40 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; if ( (*qptr(cx,49184)) != 6 ) { q3(cx, 12 ) ; return 0 ; } (*qptr(cx,69840)) = 1 ; } else { if ( ( (*qptr(cx,69800)) <= 0 ) | ( (*qptr(cx,69800)) <= k ) | ( ( 1 << 17 ) <= k ) | ( (*qptr(cx,69816)) < 176 ) | ( ( (*qptr(cx,69816)) - 176 ) / 96 <= k ) ) { q3(cx, 36 ) ; return k ; } out = qtalloc(cx, 16 ) ; if ( out == 0 ) { return 0 ; } d = qtspec(cx,0) ; d = qadecl(cx, d , 2 , out ) ; if ( qaarray(cx, d ) == 1 ) { d = q17(cx, qaelem(cx, d ) ) ; } if(qtbare(cx,d)==3){q3(cx,12);return k;}
if(qaplane(cx,d)!=d){if((*qptr(cx,68480)<2)|(qctype(cx,d)!=0)|(q24(cx,d)==0)){q3(cx,12);return k;}} node = qtalloc(cx, 40 ) ; if ( node == 0 ) { return 0 ; } (*qptr(cx,node + 8)) = d ; (*qptr(cx,node + 16)) = (*qptr(cx,out)) ; (*qptr(cx,node + 24)) = (*qptr(cx,out + 8)) ; if ( tail == 0 ) { head = node ; } else { (*qptr(cx,tail)) = node ; } tail = node ; k = k + 1 ; if ( (*qptr(cx,49184)) == 10 ) { q14(cx) ; if(*qptr(cx,49184)==6){q3(cx,12);return k;} } else { if ( (*qptr(cx,49184)) != 6 ) { q3(cx, 12 ) ; return k ; } } } } params = qtalloc(cx, k * 32 ) ; if ( params == 0 ) { return 0 ; } node = head ; while ( i < k ) { (*qptr(cx,params + i * 32)) = (*qptr(cx,node + 8)) ; (*qptr(cx,params + i * 32 + 8)) = (*qptr(cx,node + 16)) ; (*qptr(cx,params + i * 32 + 16)) = (*qptr(cx,node + 24)) ; node = (*qptr(cx,node)) ; i = i + 1 ; } (*qptr(cx,69832)) = params ; return k ; }
int q49(int **cx,int bv){
{
q35(cx,(46<<26));
q35(cx,(56<<26));
return 0;
}
q35(cx,q32(32,14,13,8));
q35(cx,q32(32,5,13,0));
q35(cx,q32(16,15,13,16));
q35(cx,q33(10,13,5,0));
q35(cx,(56<<26));
return 0;
}
int q50(int **cx,int compound) { int result = 0 ; if( qcfcharge(cx ,  0 ) == 0 ) { return 0 ; } result = qcfstatement(cx,compound) ; (*qptr(cx,69664)) = (*qptr(cx,69664)) - 1 ; return result ; }
int qnamed(int **cx,int action,int first){
int row=(*qptr(cx,69728));int hasgoto=0;
int pos=(*qptr(cx,49200));
int len=(*qptr(cx,49208));
int i=0;
int same=0;
int edge=0;
int skip=0;
int limit=(*qptr(cx,49224));
int site=0;
int target=0;
int src=0;
int dst=0;
int path=0;
int item=0;
int rev=0;
int next=0;
int slot=0;
int placeholder=(48<<26)|(15<<22);
if(action!=2){
 if(qcfcharge(cx,4)==0){return 0;}
 while((row!=0)&(same==0)){
  if(qcfcharge(cx,4)==0){return 0;}
  if((*qptr(cx,row+16))==len){
   same=1;i=0;
   while((i<len)&(same==1)){
    if(qcfcharge(cx,4)==0){return 0;}
    if(q0(cx,(*qptr(cx,row+8))+i)!=q0(cx,pos+i)){same=0;}
    i=i+1;
   }
  }
  if(same==0){row=(*qptr(cx,row));}
 }
 if(row==0){
  if(qcfcharge(cx,2)==0){return 0;}
  row=qtalloc(cx,48);if(row==0){return 0;}
  (*qptr(cx,row))=(*qptr(cx,69728));(*qptr(cx,row+8))=pos;(*qptr(cx,row+16))=len;(*qptr(cx,69728))=row;
 }
 if(action==0){
  if((*qptr(cx,row+24))!=0){q3(cx,9);return 0;}
  (*qptr(cx,row+24))=limit;(*qptr(cx,row+32))=(*qptr(cx,69720));
 }else{
  if((*qptr(cx,68456))-limit<36){qoutneed(cx,36);return 0;}
  edge=qcflink(cx,(*qptr(cx,row+40)));if((*qptr(cx,49176))!=0){return 0;}
  (*qptr(cx,row+40))=edge;
 }
 return 1;
}
while((row!=0)&((*qptr(cx,49176))==0)){
 if(qcfcharge(cx,4)==0){return 0;}
 target=(*qptr(cx,row+24));
 if(target==0){q3(cx,9);return 0;}
 if((target<=first)|(limit<target)|((target&3)!=0)){q3(cx,35);return 0;}
 edge=(*qptr(cx,row+40));
 while((edge!=0)&((*qptr(cx,49176))==0)){
  if(qcfcharge(cx,4)==0){return 0;}
  hasgoto=1;site=(*qptr(cx,edge+8));src=(*qptr(cx,edge+16));dst=(*qptr(cx,row+32));
  if((site<=first)|(limit-4<site)|((site&3)!=0)){q3(cx,35);return 0;}
  if(qiget(cx,site)!=placeholder){q3(cx,35);return 0;}
  if(src==dst){qcfpatch(cx,site,target);}
  else{
   if(skip==0){
    if((*qptr(cx,68456))-(*qptr(cx,49224))<12){qoutneed(cx,12);return 0;}
    skip=qcfbranch(cx,15);
   }
   if(qcfcharge(cx,4)==0){return 0;}
   qcfpatch(cx,site,(*qptr(cx,49224)));
   path=0;
   while((src!=dst)&((*qptr(cx,49176))==0)){
    if(qcfcharge(cx,4)==0){return 0;}
    if((src==0)|((dst!=0)&(dst<src))){
     (*qptr(cx,dst+16))=path;path=dst;dst=(*qptr(cx,dst));
    }else{
     item=(*qptr(cx,src+8));
     while((item!=0)&((*qptr(cx,49176))==0)){
      if(qcfcharge(cx,4)==0){return 0;}
      if((*qptr(cx,68456))-(*qptr(cx,49224))<28){qoutneed(cx,28);return 0;}
      slot=(*qptr(cx,item+8));qcfalive(cx,slot,5);item=(*qptr(cx,item));
     }
     src=(*qptr(cx,src));
    }
   }
   while((path!=0)&((*qptr(cx,49176))==0)){
    if(qcfcharge(cx,4)==0){return 0;}
    item=(*qptr(cx,path+8));rev=0;
    while(item!=0){
     if(qcfcharge(cx,4)==0){return 0;}
     next=(*qptr(cx,item));(*qptr(cx,item))=rev;rev=item;item=next;
    }
    while((rev!=0)&((*qptr(cx,49176))==0)){
     if(qcfcharge(cx,4)==0){return 0;}
     if((*qptr(cx,68456))-(*qptr(cx,49224))<28){qoutneed(cx,28);return 0;}
     slot=(*qptr(cx,rev+8));qcfalive(cx,slot,4);
     next=(*qptr(cx,rev));(*qptr(cx,rev))=item;item=rev;rev=next;
    }
    path=(*qptr(cx,path+16));
   }
   if(qcfcharge(cx,4)==0){return 0;}
   if((*qptr(cx,68456))-(*qptr(cx,49224))<12){qoutneed(cx,12);return 0;}
   qcfjump(cx,target);
  }
  edge=(*qptr(cx,edge));
 }
 row=(*qptr(cx,row));
}
if((skip!=0)&((*qptr(cx,49176))==0)){
 if(qcfcharge(cx,4)==0){return 0;}
 if(qiget(cx,skip)!=placeholder){q3(cx,35);return 0;}
 qcfpatch(cx,skip,(*qptr(cx,49224)));
}
(*qptr(cx,69728))=0;
return hasgoto;
}
int q52(int **cx,int fi,int k){
int scope=*qptr(cx,49520);*qptr(cx,49528)=*qptr(cx,49528)+1;

int c6=0;
int c=0;
int ns=0;
int nl=0;
int d=0;
int s=0;
int c5=0;
int reg=0;
int ay=0;
int record=0;
c6=0;
c=0;
ns=0;
nl=0;
d=0;
s=0;
c5=0;
reg=0;
ay=0;
record=0;
c6=(qdir(cx,0)+(fi*80));*qptr(cx,69888)=c6;
*qptr(cx,49288)=0;
*qptr(cx,49296)=0;
{
*qptr(cx,68504)=0;
*qptr(cx,68512)=0;
*qptr(cx,68520)=0;
}
c=0;
while(((c<k)&(*qptr(cx,49176)==0))){
ns=*qptr(cx,*qptr(cx,69832)+c*32+8);
nl=*qptr(cx,*qptr(cx,69832)+c*32+16);
d=*qptr(cx,*qptr(cx,69832)+c*32+0);
s=q43(cx,((ns<<8)|nl),(d|(1<<32)));
*qptr(cx,*qptr(cx,69832)+c*32+24)=s;
c=(c+1);
}
c5=*qptr(cx,49224);
{
q35(cx,(44<<26));
}
c=0;reg=0;
while(c<k){d=*qptr(cx,*qptr(cx,69832)+c*32);q35(cx,q32(51,4,0,c));if(qaplane(cx,d)!=d){qapcopy(cx,d,*qptr(cx,*qptr(cx,69832)+c*32+24));}
else{q61(cx,4|((*qptr(cx,*qptr(cx,69832)+c*32+24))<<8),d);}c=c+1;}
(*qptr(cx,69728))=0;
ay=0;
while(((((*qptr(cx,49184)!=8)&(*qptr(cx,49184)!=0))&(*qptr(cx,49176)==0))&(*qptr(cx,49176)==0))){
ay=(ay|q50(cx,1));
}
if(((*qptr(cx,69728))!=0)&((*qptr(cx,49176))==0)){if(qnamed(cx,2,c5)!=0){if(ay==1){ay=0;}}}
q49(cx,0);
{
record=(qdir(cx,28)+(fi*64));
*qptr(cx,record)=(c5-112);
*qptr(cx,(record+8))=(*qptr(cx,49224)-112);
*qptr(cx,(record+16))=q16((*qptr(cx,49296)+16),16);
*qptr(cx,(record+24))=*qptr(cx,68512);
*qptr(cx,(record+32))=*qptr(cx,68504);
}
if((*qptr(cx,49184)!=8)){
q3(cx,4);
return 0;
}
q14(cx);
if((ay==0)&(*qptr(cx,49344)!=3)){
q3(cx,4);
return 0;
}
*qptr(cx,49520)=scope;*qptr(cx,49528)=*qptr(cx,49528)-1;
return 0;
}
int q53(int **cx,int w,int name,int spec){
int group=spec>>16;int ns=name>>8;int nl=name&255;int k=0;int c=0;int fi=0;int f=0;
int body=0;int pc=0;int oldresult=(*qptr(cx,49344));int oldcount=(*qptr(cx,49352));
int oldparams=(*qptr(cx,69832));int oldvar=(*qptr(cx,69840));
int fixes=0;int lits=0;int last=0;int pool=0;int sites=0;int calls=0;int refs=0;int globals=0;
spec=spec&65535;
if((100<=w)&(w<4196)){q3(cx,12);return 0;}
if(((group==0)&(*qptr(cx,49184)!=5))|(nl==0)){q3(cx,10);return 0;}
if(qcfcharge(cx,4)==0){return 0;}
*qptr(cx,49344)=w;
if(group!=0){
if(q18(cx,w)==0){q3(cx,12);return 0;}
if(qaarray(cx,q19(cx,w))==0){q3(cx,12);return 0;}
if(q24(cx,q19(cx,w))<=0){q3(cx,13);return 0;}
*qptr(cx,69832)=*qptr(cx,group+16);*qptr(cx,69840)=*qptr(cx,group+24)&1;k=(*qptr(cx,group+24))>>1;
}else{
q14(cx);k=q48(cx);
if(*qptr(cx,49176)!=0){return 0;}
if(*qptr(cx,49184)!=6){q3(cx,12);return 0;}
q14(cx);}
*qptr(cx,49352)=k;body=*qptr(cx,49184)==7;
if(body==0){
if(((*qptr(cx,49184))!=9)&((*qptr(cx,49184))!=10)){q3(cx,10);return 0;}}
else{
if(((*qptr(cx,49528))!=0)|((spec&512)!=0)){q3(cx,10);return 0;}
while(c<k){
if((*qptr(cx,*qptr(cx,69832)+c*32+8))==0){q3(cx,12);return 0;}
c=c+1;}
pc=(*qptr(cx,49224));}
fi=q40(cx,name,body|pc);
if((*qptr(cx,49176))!=0){return 0;}
if(qgfun(cx,fi,spec)==0){return 0;}
if(body==0){
(*qptr(cx,49344))=oldresult;(*qptr(cx,49352))=oldcount;(*qptr(cx,69832))=oldparams;(*qptr(cx,69840))=oldvar;
return 0;}
f=qdir(cx,0)+fi*80;
if(((*qptr(cx,f+72))&64)!=0){
fixes=(*qptr(cx,49248));lits=(*qptr(cx,49400));last=(*qptr(cx,49408));pool=(*qptr(cx,49416));
sites=(*qptr(cx,69848));calls=(*qptr(cx,69856));refs=(*qptr(cx,70024));globals=(*qptr(cx,70032));}
q14(cx);q52(cx,fi,k);(*qptr(cx,69888))=0;
if((*qptr(cx,49176))!=0){return 0;}
if(((*qptr(cx,f+72))&64)!=0){
(*qptr(cx,49224))=pc;(*qptr(cx,49248))=fixes;(*qptr(cx,49400))=lits;(*qptr(cx,49408))=last;(*qptr(cx,49416))=pool;
(*qptr(cx,69848))=sites;(*qptr(cx,69856))=calls;(*qptr(cx,70024))=refs;(*qptr(cx,70032))=globals;}
return 1;}

int q54(int **cx ) { int d = 0 ;
 int bx = 0 ;
 int by = 0 ;
 int bz = 0 ;
 int ca = 0 ;
 int cb = 0 ;
 int cc = 0 ;
 int w = 0 ;
 int cd = 0 ;
 int cf = 0 ;
 int builtin = 0 ;
 int isalias = 0 ;
 int base = 0 ;
 int out = 0 ;
 int storage = 0 ;
 int group=0;int chain=0;
 if(*qptr(cx, 49184 ) == 16 ) { isalias = 1 ;
 q14(cx ) ;
 }
 base = qtspec(cx,1);
 storage = *qptr(cx,49544);
 if((isalias==1)&(storage!=0)){q3(cx,10);return 0;}
 if(*qptr(cx, 49176 ) != 0 ) { return 0 ;
 }
 if(*qptr(cx, 49184 ) == 9 ) { if((isalias == 1)|((storage&256)!=0)) { q3(cx , 10 ) ;
 return 0 ;
 }
 q14(cx ) ;
 return 0 ;
 }
 if(isalias == 1 ) { while(*qptr(cx, 49176 ) == 0 ) { out = qtalloc(cx , 16 ) ;
 if(out == 0 ) { return 0 ;
 }
 d = qadecl(cx , base , 0 , out ) ;
 q21(cx , *qptr(cx, out ) , *qptr(cx, ( out + 8 ) ) , d ) ;
 if(*qptr(cx, 49184 ) == 9 ) { q14(cx ) ;
 return 0 ;
 }
 if(*qptr(cx, 49184 ) != 10 ) { q3(cx , 10 ) ;
 return 0 ;
 }
 q14(cx ) ;
 }
 }
 out = qtalloc(cx , 16 ) ;
 if(out == 0 ) { return 0 ;
 }
 group=0;chain=qachain(cx,3,out);if(*qptr(cx,49176)!=0){return 0;}
if(chain!=0){if(*qptr(cx,chain+8)==4){group=chain;chain=*qptr(cx,chain);}}
w=qaapply(cx,base,chain);if(*qptr(cx,49176)!=0){return 0;}
if(*qptr(cx,49184)==111){
if((((storage!=0)&(storage!=65)))|(w!=3)|(*qptr(cx,(out+8))!=0)){q3(cx,9);return 0;}
q14(cx);if(*qptr(cx,49184)!=5){q3(cx,10);return 0;}q14(cx);
if(*qptr(cx,49184)==18){q14(cx);}if(*qptr(cx,49184)!=6){q3(cx,12);return 0;}
q14(cx);if(*qptr(cx,49184)!=9){q3(cx,10);return 0;}q14(cx);return 0;}
 if((*qptr(cx,49184)==108)|(*qptr(cx,49184)==110)){
builtin=*qptr(cx,49184);
 if(((storage!=0)&(storage!=65))|(w!=65539)){q3(cx,9);return 0;}
 q14(cx);if(*qptr(cx,49184)!=5){q3(cx,10);return 0;}q14(cx);d=q48(cx);
 if((d!=2)|(*qptr(cx,69840)!=0)|(*qptr(cx,49176)!=0)){q3(cx,12);return 0;}
 if(((builtin==108)&(*qptr(cx,*qptr(cx,69832))!=65539))|((builtin==110)&(*qptr(cx,*qptr(cx,69832))!=12))|(*qptr(cx,*qptr(cx,69832)+32)!=12)|(*qptr(cx,49184)!=6)){q3(cx,12);return 0;}
 q14(cx);if(*qptr(cx,49184)!=9){q3(cx,10);return 0;}q14(cx);return 0;}
 if(( *qptr(cx, 49184 ) == 37 ) | ( *qptr(cx, 49184 ) == 38 ) ) { builtin = *qptr(cx, 49184 ) ;
 if((storage&256)!=0){q3(cx,10);return 0;}
 if(( *qptr(cx, 68480 ) < 2 ) | ( ( builtin == 37 ) & ( w != 65539 ) ) | ( ( builtin == 38 ) & ( w != 3 ) ) ) { q3(cx , 9 ) ;
 return 0 ;
 }
 q14(cx ) ;
 if(*qptr(cx, 49184 ) != 5 ) { q3(cx , 10 ) ;
 return 0 ;
 }
 q14(cx ) ;
 d = q48(cx ) ;
 if(( d != 1 ) | ( ( builtin == 37 ) & ( *qptr(cx,*qptr(cx,69832)) != 1 ) ) | ( ( builtin == 38 ) & ( *qptr(cx,*qptr(cx,69832)) != 65539 ) ) | ( *qptr(cx, 49184 ) != 6 ) ) { q3(cx , 12 ) ;
 return 0 ;
 }
 q14(cx ) ;
 if(*qptr(cx, 49184 ) != 9 ) { q3(cx , 10 ) ;
 return 0 ;
 }
 q14(cx ) ;
 return 0 ;
 }
 cd=(*qptr(cx,out));cf=(*qptr(cx,out+8));
while((*qptr(cx,49176))==0){
if(cf==0){q3(cx,10);return 0;}
if((group!=0)|(*qptr(cx,49184)==5)){
if(q53(cx,w,(cd<<8)|cf,storage|(group<<16))==1){return 0;}}
else{
if((storage&256)!=0){q3(cx,10);return 0;}
qgdecl(cx,(cd<<8)|cf,w,storage&255);}
if((*qptr(cx,49176))!=0){return 0;}
if((*qptr(cx,49184))==9){q14(cx);return 0;}
if((*qptr(cx,49184))!=10){q3(cx,10);return 0;}
storage=storage|512;q14(cx);
out=qtalloc(cx,16);if(out==0){return 0;}group=0;chain=qachain(cx,3,out);if(*qptr(cx,49176)!=0){return 0;}
if(chain!=0){if(*qptr(cx,chain+8)==4){group=chain;chain=*qptr(cx,chain);}}
w=qaapply(cx,base,chain);if(*qptr(cx,49176)!=0){return 0;}cd=(*qptr(cx,out));cf=(*qptr(cx,out+8));}
return 0;}
int q55(int **cx,int i){
int c=0;
if(*qptr(cx,49176)!=0){return 0;}
c=0;
c=*qptr(cx,49224);
if(((*qptr(cx,68456)-c)<8)){
q3(cx,17);
return 0;
}
*qptr(cx,((qdir(cx,32)+0)+c))=i;
*qptr(cx,49224)=(c+8);
return 0;
}
int q56(int **cx,int fi){
int i=0;
int p=0;
int c6=0;
i=0;
p=0;
c6=0;
i=0;
p=0;
while(((p<fi)&(*qptr(cx,49176)==0))){
c6=(qdir(cx,0)+(p*80));
if((*qptr(cx,(c6+24))!=0)){
i=(i+1);
}
p=(p+1);
}
return i;
}
int q57(int **cx, int d ) { int tag = qttag(cx, d ) ; int depth = qtdepth(cx, d ) ; if(63 < depth ) { return 0 ; } if((depth==0)&(16<=tag)&(tag<=19)){return 1;}if(( tag == 3 ) | ( qtint(cx, tag ) == 1 ) ) { return 1 ; } if(( depth != 0 ) & ( 100 <= tag ) & ( tag < 4196 ) ) { return 1 ; } return 0 ; }

int q58(int **cx, int fi ) { int c6 = 0 ; int a2 = 0 ; int ln = 0 ; int n = 0 ; int wd = 0 ; int c = 0 ; int at = 0 ; int e = 0 ; int rt = 0 ; int qi = 0 ; int p = 0 ; c6 = qdir(cx,0) + fi * 80 ; a2 = (*qptr(cx,c6)) ; ln = (*qptr(cx,c6 + 8)) ; q55(cx, ln ) ; n = 0 ; while ( n < 8 ) { wd = 0 ; c = 0 ; while ( c < 8 ) { at = n * 8 + c ; if ( at < ln ) { wd = wd | ( q0(cx, a2 + at ) << ( c * 8 ) ) ; } c = c + 1 ; } q55(cx, wd ) ; n = n + 1 ; } e = (*qptr(cx,c6 + 24)) ; rt = (*qptr(cx,c6 + 32)) ; if ( q57(cx, rt ) == 0 ) { q3(cx, 16 ) ; return 0 ; } qi = 0 ; while ( qi < (*qptr(cx,c6 + 40)) ) { if((qaplane(cx,qparam(cx,c6,qi))==qparam(cx,c6,qi))&(q57(cx,qparam(cx,c6,qi))==0)) { q3(cx, 16 ) ; return 0 ; } qi = qi + 1 ; } if(e==1){q55(cx,qgbindfn(cx,fi));}else{q55(cx,2);}q55(cx,1+2*(e==3)); if ( e == 1 ) { q55(cx, 1 ) ; q55(cx, (*qptr(cx,c6 + 16)) - 112 ) ; } else { q55(cx, 0 ) ; q55(cx, 0 ) ; } q55(cx, (*qptr(cx,c6 + 56)) ) ; q55(cx, qsgwire(cx, rt ) ) ; q55(cx, (*qptr(cx,c6 + 40)) ) ; p = 0 ; while ( ( p < 8 ) | ( p < (*qptr(cx,c6 + 40)) ) ) { if ( p < (*qptr(cx,c6 + 40)) ) { q55(cx, qsgwire(cx, qparam(cx, c6 , p ) ) ) ; } else { q55(cx, 0 ) ; } p = p + 1 ; } return 0 ; }

int q59(int **cx){
int typed=0;
int nc=0;
int p=0;
int b=0;
int fx=0;
int t=0;
int ce=0;
int ls=0;
int litlen=0;
int fi=0;
int fn=0;
int rec=0;
int index=0;
int local=0;
int previous=0;
int next=0;
int count=0;
int so=0;
int f=0;
int sc=0;
int t2=0;
int ro=0;
int g=0;
int b2=0;
int f2=0;
int t3=0;
int cg=0;
int mg=0;
int frames=0;
int ordinal=0;
nc=0;
p=0;
b=0;
fx=0;
t=0;
ce=0;
litlen=0;
fi=0;
fn=0;
rec=0;
index=0;
local=0;
so=0;
f=0;
sc=0;
t2=0;
ro=0;
g=0;
b2=0;
f2=0;
t3=0;
cg=0;
mg=0;
frames=0;
ordinal=0;
qgfinish(cx);if(*qptr(cx,49176)!=0){return 0;}
nc=*qptr(cx,49248);
p=0;
while(((p<nc)&(*qptr(cx,49176)==0))){
b=(qdir(cx,4)+(p*16));
fx=*qptr(cx,(b+8));
t=(qdir(cx,0)+(fx*80));
if((*qptr(cx,(t+24))==1)){
q36(cx,*qptr(cx,b),*qptr(cx,(t+16)));
}
else {
if((*qptr(cx,(t+24))!=2)){
q3(cx,7);
return 0;
}
}
p=(p+1);
}
ce=*qptr(cx,49224);
if((ce<=112)&(*qptr(cx,70112)==0)&(*qptr(cx,70040)==0)){
q3(cx,15);
return 0;
}
ls=ce;if((ls&7)!=0){if(*qptr(cx,68456)-ls<4){q3(cx,17);return 0;}qiset(cx,ls,0);ls=ls+4;*qptr(cx,49224)=ls;}
litlen=0;
{
fi=0;
while(((fi<*qptr(cx,49240))&(*qptr(cx,49176)==0))){
fn=(qdir(cx,0)+(fi*80));
if((*qptr(cx,(fn+24))==1)){
frames=(frames+1);
}
fi=(fi+1);
}
q55(cx,(12343|(20529<<16)));
q55(cx,7);
q55(cx,(ce-112));
q55(cx,frames);
fi=0;
while(((fi<*qptr(cx,49240))&(*qptr(cx,49176)==0))){
fn=(qdir(cx,0)+(fi*80));
if((*qptr(cx,(fn+24))==1)){
rec=(qdir(cx,28)+(fi*64));
if((1<<26)<=ordinal){q3(cx,35);return 0;}qipatch(cx,112+*qptr(cx,rec),((44<<26)|ordinal));
q55(cx,*qptr(cx,rec));
q55(cx,*qptr(cx,(rec+8)));
q55(cx,*qptr(cx,(rec+16)));
count=*qptr(cx,(rec+24));
q55(cx,count);
local=*qptr(cx,(rec+32));
previous=0;
index=count;
while(((0<index)&(*qptr(cx,49176)==0))){
if(local==0){q3(cx,19);return 0;}
if(*qptr(cx,local)!=(index-1)){q3(cx,19);return 0;}
next=*qptr(cx,(local+8));
*qptr(cx,(local+8))=previous;
previous=local;
local=next;
index=index-1;
}
if(*qptr(cx,49176)!=0){return 0;}
if(local!=0){q3(cx,19);return 0;}
*qptr(cx,(rec+32))=previous;
local=previous;
index=0;
while(((index<count)&(*qptr(cx,49176)==0))){
q55(cx,(*qptr(cx,(rec+16))+*qptr(cx,(local+16))));
q55(cx,*qptr(cx,(local+24)));
q55(cx,*qptr(cx,(local+32)));
q55(cx,*qptr(cx,(local+40)));
local=*qptr(cx,(local+8));
index=(index+1);
}
ordinal=(ordinal+1);
}
fi=(fi+1);
}
if(*qptr(cx,49416)==0){q55(cx,0);}qlpool(cx);
qgmanifest(cx,q56(cx,*qptr(cx,49240)));
qcmemit(cx,ce-112,q56(cx,*qptr(cx,49240))+*qptr(cx,70112));
litlen=(*qptr(cx,49224)-ls);
}
so=*qptr(cx,49224);
f=*qptr(cx,49240);
sc=0;
p=0;
while(((p<f)&(*qptr(cx,49176)==0))){
t2=(qdir(cx,0)+(p*80));
if((*qptr(cx,(t2+24))!=0)){
q58(cx,p);
sc=(sc+1);
}
p=(p+1);
}
qgsymbols(cx);sc=sc+*qptr(cx,70112);
ro=*qptr(cx,49224);
g=0;
p=0;
while(((p<nc)&(*qptr(cx,49176)==0))){
b2=(qdir(cx,4)+(p*16));
f2=*qptr(cx,(b2+8));
t3=(qdir(cx,0)+(f2*80));
if((*qptr(cx,(t3+24))==2)){
q55(cx,1);
q55(cx,(*qptr(cx,b2)-112));
q55(cx,4);
q55(cx,1+((qiget(cx,*qptr(cx,b2)))>>26==47));
q55(cx,q56(cx,f2));
q55(cx,0);
g=(g+1);
}
p=(p+1);
}
typed=q65(cx,sc);
cg=*qptr(cx,49224);
mg=((((((65|(78<<8))|(75<<16))|(65<<24))|(79<<32))|(77<<40))|(49<<48));
*qptr(cx,(qdir(cx,32)+0))=mg;
*qptr(cx,(qdir(cx,32)+8))=6;
*qptr(cx,(qdir(cx,32)+16))=112;
*qptr(cx,(qdir(cx,32)+24))=cg;
*qptr(cx,(qdir(cx,32)+32))=112;
*qptr(cx,(qdir(cx,32)+40))=(ce-112);
*qptr(cx,(qdir(cx,32)+48))=4;
*qptr(cx,(qdir(cx,32)+56))=ls;
*qptr(cx,(qdir(cx,32)+64))=litlen;
*qptr(cx,(qdir(cx,32)+72))=8;
*qptr(cx,(qdir(cx,32)+80))=so;
*qptr(cx,(qdir(cx,32)+88))=sc;
*qptr(cx,(qdir(cx,32)+96))=ro;
*qptr(cx,(qdir(cx,32)+104))=g;
return 0;
}
int q63(int **cx){
int known=0;int cv=0;
int j=*qptr(cx,49184);
int o=0;
int nz=0;
int ns=0;
int nl=0;
int vi=0;
int value=0;
if((j==86)|(j==87)){q14(cx);o=q47(cx,267);return qcfupdate(cx,o,21+(j==87),0);}
if(j==106){cv=qcountparse(cx);q37(cx,cv);o=12;known=1;}
else if(j==56){if(*qptr(cx,49576)!=0){o=qamake(cx,2,*qptr(cx,*qptr(cx,49408)+8));}else{o=qlemit(cx,*qptr(cx,49408));}o=o|(1<<33);q14(cx);}
else if(j==23){o=qlsizeof(cx);known=1;cv=*qptr(cx,49560);}
else if((j==21)|(j==22)|(j==73)|(j==74)){
q14(cx);o=q47(cx,11);
if(*qptr(cx,49176)!=0){return 0;}
if((qtint(cx,o)==0)&((j!=73)|(q18(cx,o)==0))){q3(cx,9);return 0;}
nz=(j==22)&*qptr(cx,49368);known=*qptr(cx,49552);cv=*qptr(cx,49560);
if(known==1){if(j==22){cv=qtfold(cx,22|(qtpromote(cx,o)<<8),0,cv);}if(j==74){cv=(0-1)-cv;}if(j==73){cv=cv==0;}}
o=qtunary(cx,j,o);
}
else if(j==4){
value=*qptr(cx,49192);known=1;cv=value;o=*qptr(cx,49456);q14(cx);q37(cx,value);
if(value==0){q35(cx,q32(22,5,0,0));nz=1;}
}
else if(j==5){
q14(cx);if(qtstart(cx)==1){int d=q26(cx);if(*qptr(cx,49184)!=6){q3(cx,9);return 0;}q14(cx);
if(*qptr(cx,49184)==7){o=qsv(cx,d);known=0;nz=0;}else{
if(qctype(cx,d)!=0){if((*qptr(cx,49184)!=4)|(*qptr(cx,49192)!=0)|(*qptr(cx,49456)==5)|(q0(cx,*qptr(cx,49152)-1)==39)){q3(cx,9);return 0;}}
o=q47(cx,11);
if(qtbare(cx,d)==3){known=0;nz=0;cv=0;}else{
if(q18(cx,d)==1){
if(q18(cx,o)==1){
if((qctype(cx,d)!=0)|(qctype(cx,o)!=0)){q3(cx,9);return 0;}
}else{
if(((qtbare(cx,d)!=q17(cx,3))&(qctype(cx,d)==0))|(qtint(cx,o)==0)){q3(cx,9);return 0;}
if(q42(cx,d,o)==0){q3(cx,9);return 0;}
}
known=0;nz=(qtbare(cx,d)==q17(cx,3))&(qtint(cx,o)==1)&(*qptr(cx,49368)==1);
}else{
if(qtint(cx,d)==0){q3(cx,9);return 0;}
if(qtint(cx,o)==0){if((qtbare(cx,d)!=5)|(q18(cx,o)==0)){q3(cx,9);return 0;}qbooltruth(cx,o);known=0;}
else{qtconvert(cx,d);known=*qptr(cx,49552);cv=qtconstconvert(cx,*qptr(cx,49560),d);}}
}
o=qtbare(cx,d);}}
else{o=q47(cx,256);known=*qptr(cx,49552);cv=*qptr(cx,49560);nz=(o>>32)&1;
if(*qptr(cx,49184)!=6){q3(cx,4);return 0;}
q14(cx);}
}
else if(j==3){
ns=*qptr(cx,49200);nl=*qptr(cx,49208);q14(cx);
if(*qptr(cx,49184)==5){
*qptr(cx,49152)=ns;q14(cx);o=q66(cx);
}
else{
vi=q44(cx,ns,nl);
if(0<=vi){o=q45(cx,vi);}
else{vi=qglookup(cx,ns,nl);if(vi!=0){o=qgexpr(cx,vi);}else{vi=q30(cx,ns,nl);if(*qptr(cx,49496)==0){vi=qivisible(cx,ns,nl);if(vi<0){q3(cx,9);return 0;}o=qfvalue(cx,vi);}else{q37(cx,vi);o=1;known=1;cv=vi;}}}
}
}
else{o=q66(cx);}
while(((*qptr(cx,49184)==5)|(*qptr(cx,49184)==13)|(*qptr(cx,49184)==39)|(*qptr(cx,49184)==40)|(*qptr(cx,49184)==86)|(*qptr(cx,49184)==87))&(*qptr(cx,49176)==0)){
if((*qptr(cx,49184)==86)|(*qptr(cx,49184)==87)){j=*qptr(cx,49184);q14(cx);o=qcfupdate(cx,o,21+(j==87),1);known=0;nz=0;}else{
known=0;nz=0;if(*qptr(cx,49184)==5){o=qvalue(cx,o);if(qctype(cx,o)==0){q3(cx,12);return 0;}int target=qcfsave(cx,o);o=qcall(cx,o,0-1,target);}else{o=q64(cx,o);}}
}
*qptr(cx,49552)=known;*qptr(cx,49560)=cv;return o|(nz<<32);
}
int qckkind(int **cx,int d){
d=qtbare(cx,d);return (d==1)|((6<=d)&(d<=14));
}
int qckparse(int **cx,int op){
int at=0;int d=0;int a=0;int b=0;int dst=0;int av=0;int effects=0;
int same=0;int smaller=0;int join=0;int bad=0;int bad2=0;
int zero=0;int zero2=0;int good=0;int done=0;int n=0;int raw=1;
if(*qptr(cx,68480)<2){q3(cx,9);return 0;}
q14(cx);if(qcfexpect(cx,5)==0){return 0;}
effects=*qptr(cx,69752);*qptr(cx,69752)=0;at=q47(cx,1);qcfmerge(cx,effects,1);
if((*qptr(cx,49176)!=0)|(q18(cx,at)==0)){q3(cx,9);return 0;}
d=q19(cx,at);
if((qckkind(cx,d)==0)|((qtqual(cx,d)&1)!=0)){q3(cx,9);return 0;}
dst=qcfsave(cx,at);
if(qcfexpect(cx,10)==0){return 0;}
effects=*qptr(cx,69752);*qptr(cx,69752)=0;a=q47(cx,1);qcfmerge(cx,effects,1);
if((qckkind(cx,a)==0)|(*qptr(cx,49176)!=0)){q3(cx,9);return 0;}
av=qcfsave(cx,1);
if(qcfexpect(cx,10)==0){return 0;}
effects=*qptr(cx,69752);*qptr(cx,69752)=0;b=q47(cx,1);qcfmerge(cx,effects,1);
if((qckkind(cx,b)==0)|(*qptr(cx,49176)!=0)){q3(cx,9);return 0;}
if(qcfexpect(cx,6)==0){return 0;}
if(*qptr(cx,49424)!=0){return 5;}
qcfload(cx,6,1,av);
if(op==1){raw=2;}if(op==2){raw=11;}
q35(cx,q33(raw,2,6,4));
q35(cx,q32(22,10,0,63));
q35(cx,q32(22,0,0,0));q35(cx,q32(22,1,0,0));
if(qtunsigned(cx,a)==0){q35(cx,q33(7,0,6,10));}
if(qtunsigned(cx,b)==0){q35(cx,q33(7,1,4,10));}
q35(cx,q32(22,10,0,0));
q35(cx,q33(2,12,10,0));q35(cx,q33(5,6,6,12));q35(cx,q33(1,6,6,0));
q35(cx,q33(2,12,10,1));q35(cx,q33(5,4,4,12));q35(cx,q33(1,4,4,1));
if(op==2){
q35(cx,q32(21,0,6,0));zero=qcfbranch(cx,0);
q35(cx,q32(21,0,4,0));zero2=qcfbranch(cx,0);
q35(cx,q33(5,0,0,1));
}else{
if(op==1){q35(cx,q32(20,1,1,1));}
q35(cx,q33(9,0,0,1));same=qcfbranch(cx,0);
q35(cx,q33(9,0,6,4));smaller=qcfbranch(cx,6);
q35(cx,q33(2,6,6,4));join=qcfbranch(cx,15);
qcfpatch(cx,smaller,*qptr(cx,49224));
q35(cx,q33(2,6,4,6));q35(cx,q33(10,0,1,0));
qcfpatch(cx,join,*qptr(cx,49224));q35(cx,q32(22,4,0,0));
qcfpatch(cx,same,*qptr(cx,49224));
}
n=qtbits(cx,d);
if(qtunsigned(cx,d)==1){
if(n==64){q35(cx,q32(22,11,0,0));}
else{q35(cx,q32(22,11,0,1));q35(cx,q32(22,10,0,n));q35(cx,q33(6,11,11,10));}
q35(cx,q32(17,11,11,1));q35(cx,q32(17,10,0,1));q35(cx,q33(3,11,11,10));
}else{
q35(cx,q32(22,11,0,1));q35(cx,q32(22,10,0,n-1));q35(cx,q33(6,11,11,10));
q35(cx,q32(22,10,0,1));q35(cx,q33(2,10,10,0));q35(cx,q33(2,11,11,10));
}
if(op==2){q35(cx,q33(14,11,11,4));}
q35(cx,q33(9,0,6,11));bad=qcfbranch(cx,9);
if(op!=2){q35(cx,q33(2,11,11,6));q35(cx,q33(9,0,4,11));bad2=qcfbranch(cx,9);}
good=*qptr(cx,49224);q35(cx,q32(22,4,0,0));done=qcfbranch(cx,15);
qcfpatch(cx,bad,*qptr(cx,49224));if(op!=2){qcfpatch(cx,bad2,*qptr(cx,49224));}
q35(cx,q32(22,4,0,1));qcfpatch(cx,done,*qptr(cx,49224));
if(op==2){qcfpatch(cx,zero,good);qcfpatch(cx,zero2,good);}
qcfload(cx,6,at,dst);q35(cx,q33(43,2,6,0)+qtwidth(cx,d));
return 5;
}
int qneparse(int **cx){
int at=0;int i=0;int t=0;int t0=0;int t1=0;int t2=0;int t3=0;int t4=0;int t5=0;int out=0;int effects=0;
if(*qptr(cx,68480)<2){q3(cx,9);return 0;}
q14(cx);if(qcfexpect(cx,5)==0){return 0;}
while(i<5){
effects=*qptr(cx,69752);*qptr(cx,69752)=0;at=q47(cx,1);qcfmerge(cx,effects,1);
if((qtint(cx,at)==0)|(*qptr(cx,49176)!=0)){q3(cx,9);return 0;}
t=q60(cx,1,1);q61(cx,(4|(t<<8)),1);
if(i==0){t0=t;}if(i==1){t1=t;}if(i==2){t2=t;}if(i==3){t3=t;}if(i==4){t4=t;}i=i+1;if(qcfexpect(cx,10)==0){return 0;}}
effects=*qptr(cx,69752);*qptr(cx,69752)=0;at=q47(cx,1);qcfmerge(cx,effects,1);
if((q18(cx,at)!=1)|(*qptr(cx,49176)!=0)){q3(cx,9);return 0;}
if((qtbare(cx,q19(cx,at))!=12)|((qtqual(cx,q19(cx,at))&1)!=0)){q3(cx,9);return 0;}
out=q60(cx,q17(cx,3),1);q61(cx,(4|(out<<8)),q17(cx,3));if(qcfexpect(cx,6)==0){return 0;}
if(*qptr(cx,49424)!=0){return 1;}t5=q60(cx,1,1);
q62(cx,(2|(out<<8)),q17(cx,3));q35(cx,q32(22,0,0,30));q35(cx,q32(22,1,0,48));q35(cx,q32(22,4,0,1));q35(cx,q32(22,5,0,0));q35(cx,(57<<26));
q62(cx,(1|(t0<<8)),1);q62(cx,(2|(t1<<8)),1);q62(cx,(3|(t2<<8)),1);q62(cx,(4|(t3<<8)),1);q62(cx,(5|(t4<<8)),1);q35(cx,q32(22,0,0,38));q35(cx,(57<<26));
q61(cx,(0|(t0<<8)),1);q61(cx,(1|(t1<<8)),1);q61(cx,(2|(t2<<8)),1);q61(cx,(3|(t3<<8)),1);q61(cx,(4|(t4<<8)),1);q61(cx,(5|(t5<<8)),1);
q62(cx,(6|(out<<8)),q17(cx,3));q62(cx,(4|(t0<<8)),1);q35(cx,q33(43,4,6,0)+3);q35(cx,q32(22,12,0,8));q35(cx,q33(39,6,6,12));
q62(cx,(4|(t1<<8)),1);q35(cx,q33(43,4,6,0)+3);q35(cx,q32(22,12,0,8));q35(cx,q33(39,6,6,12));
q62(cx,(4|(t2<<8)),1);q35(cx,q33(43,4,6,0)+3);q35(cx,q32(22,12,0,8));q35(cx,q33(39,6,6,12));
q62(cx,(4|(t3<<8)),1);q35(cx,q33(43,4,6,0)+3);q35(cx,q32(22,12,0,8));q35(cx,q33(39,6,6,12));
q62(cx,(4|(t4<<8)),1);q35(cx,q33(43,4,6,0)+3);q35(cx,q32(22,12,0,8));q35(cx,q33(39,6,6,12));
q62(cx,(4|(t5<<8)),1);q35(cx,q33(43,4,6,0)+3);
q62(cx,(4|(t0<<8)),1);return 1;
}
int q66(int **cx){
int effects=0;int j=0;
int o=0;
int ns=0;
int nl=0;
int vi=0;
int a=0;
int d=0;
int s=0;
int dt=0;
int i=0;
int sz=0;
int t0=0;
int t1=0;
int t2=0;
int t3=0;
int t4=0;
int t5=0;
int t6=0;
int t7=0;
int at=0;
int t=0;
int ai=0;
int fi=0;
int c6=0;
int k=0;
int ap=0;
int cp=0;
j=0;
o=0;
ns=0;
nl=0;
vi=0;
a=0;
d=0;
s=0;
dt=0;
i=0;
sz=0;
t0=0;
t1=0;
t2=0;
t3=0;
at=0;
t=0;
ai=0;
fi=0;
c6=0;
k=0;
ap=0;
cp=0;
j=*qptr(cx,49184);
if(j==105){return qneparse(cx);}if((102<=j)&(j<=104)){return qckparse(cx,j-102);}
if(((53<=j)&(j<=55))|(j==98)|(j==99)|(j==100)|(j==101)){return qstring(cx,j);}
if((j==48)|(j==49)){o=qfile(cx,j);}else{
if(((j==37)|(j==38)|(j==108)|(j==110)|(j==111))){
q14(cx);
if((*qptr(cx,49184)!=5)){
q3(cx,4);
return 0;
}
q14(cx);
if(j==111){
if(*qptr(cx,49184)!=6){q3(cx,12);return 0;}q14(cx);
q35(cx,q32(22,0,0,41));q35(cx,q32(22,1,0,0));q35(cx,q32(22,2,0,0));
q35(cx,q32(22,3,0,0));q35(cx,q32(22,4,0,0));q35(cx,q32(22,5,0,0));
q35(cx,57<<26);o=3;
}else{
at=q47(cx,1);
if(j==110){
if(qtint(cx,at)==0){q3(cx,9);return 0;}
t0=q60(cx,12,1);if(*qptr(cx,49176)!=0){return 0;}q61(cx,4|(t0<<8),12);
if(*qptr(cx,49184)!=10){q3(cx,12);return 0;}q14(cx);
effects=*qptr(cx,69752);*qptr(cx,69752)=0;at=q47(cx,1);qcfmerge(cx,effects,1);
if(qtint(cx,at)==0){q3(cx,9);return 0;}
q62(cx,6|(t0<<8),12);q35(cx,q32(22,1,0,0));
q35(cx,q32(21,0,4,0));t1=qcfbranch(cx,0);
q35(cx,q32(22,10,0,0));q35(cx,q32(17,10,10,1));
q35(cx,q32(22,11,0,1));q35(cx,q33(7,10,10,11));
q35(cx,q33(14,10,10,4));q35(cx,q33(9,0,6,10));t2=qcfbranch(cx,9);
q35(cx,q33(11,1,6,4));qcfpatch(cx,t1,*qptr(cx,49224));qcfpatch(cx,t2,*qptr(cx,49224));
q35(cx,q32(22,2,0,0));q35(cx,q32(22,3,0,0));
}else{
if(j==108){
if(q42(cx,65539,at)==0){q3(cx,9);return 0;}
t0=q60(cx,65539,1);if(*qptr(cx,49176)!=0){return 0;}
q61(cx,4|(t0<<8),65539);
if(*qptr(cx,49184)!=10){q3(cx,12);return 0;}q14(cx);
at=q47(cx,1);if(qtint(cx,at)==0){q3(cx,9);return 0;}
q35(cx,q33(10,1,4,0));q62(cx,2|(t0<<8),65539);
}else{
if((j==37)){
if(((qtint(cx,at)==0))){
q3(cx,9);
return 0;
}
q35(cx,q33(10,1,4,0));
q35(cx,q32(22,2,0,0));
q35(cx,q32(22,3,0,0));
}
else {
if((((q18(cx,at)==1)==0)&((qtint(cx,at)==0)|(*qptr(cx,49368)!=1)))){
q3(cx,9);
return 0;
}
if(qtint(cx,at)==1){q35(cx,q32(22,5,0,0));}
q35(cx,q33(38,2,4,0));
q35(cx,q32(22,1,0,0));
}}}
if((*qptr(cx,49184)!=6)){
q3(cx,12);
return 0;
}
q14(cx);
if(j==108){q35(cx,q32(22,0,0,39));}else{q35(cx,q32(22,0,0,21+(j==38)));}
q35(cx,q32(22,4,0,0));
q35(cx,q32(22,5,0,0));
q35(cx,(57<<26));
if((j==37)|(j==108)|(j==110)){
q35(cx,q33(38,4,0,0));
o=(65536+3);
}
else {
o=3;
}
}
}
else {
o=0;
ns=0;
nl=0;
vi=0;
a=0;
d=0;
if((j==12)){
q14(cx);dt=q47(cx,267);if((dt&(1<<47))!=0){q3(cx,9);return 0;}
if((((dt>>33)&1))!=1){if(qctype(cx,dt&4294967295)==0){q3(cx,9);return 0;}return dt&4294967295;}
d=dt&4294967295;
if(4294901760<=d){q3(cx,16);return 0;}
o=d+65536;
}
else {
if((j==11)){
q14(cx);dt=q47(cx,11);
if(dt<65536){q3(cx,9);return 0;}
dt=q19(cx,dt);
if((q24(cx,dt)==0)&(qctype(cx,dt)==0)){q3(cx,9);return 0;}
o=dt|(1<<33);
}
else {
if((j==4)){q3(cx,4);return 0;}
else {
if((j==23)){
q14(cx);
if((*qptr(cx,49184)!=5)){
q3(cx,4);
return 0;
}
q14(cx);
dt=q26(cx);
i=1;
if((*qptr(cx,49184)==13)){
q14(cx);
if((*qptr(cx,49184)!=4)){
q3(cx,4);
return 0;
}
i=*qptr(cx,49192);
q14(cx);
if((*qptr(cx,49184)!=14)){
q3(cx,4);
return 0;
}
q14(cx);
}
if((*qptr(cx,49184)!=6)){
q3(cx,4);
return 0;
}
q14(cx);
sz=q24(cx,dt);
if((((sz==0)|(i<=0))|(qsglimit(cx,2)<i))){
q3(cx,9);
return 0;
}
q37(cx,(sz*i));
o=1;
}
else {
if((j==34)|(j==35)|(j==36)|(j==41)|(j==42)|(j==43)){
{
}
q14(cx);
if((*qptr(cx,49184)!=5)){
q3(cx,4);
return 0;
}
q14(cx);
if(j==43){
if(*qptr(cx,49184)!=6){q3(cx,12);return 0;}
q14(cx);
q35(cx,q32(22,0,0,25));q35(cx,q32(22,1,0,0));
q35(cx,q32(22,4,0,0));q35(cx,q32(22,5,0,0));
q35(cx,(57<<26));q35(cx,q33(10,4,0,0));o=1;
}
else if(j!=34){
at=q47(cx,1);
if((at!=(65536+2))){
q3(cx,9);
return 0;
}
t0=q60(cx,at,1);
q61(cx,(4|(t0<<8)),at);
if((*qptr(cx,49184)!=10)){
q3(cx,12);
return 0;
}
q14(cx);
at=q47(cx,1);
if(((qtint(cx,at)==0))){
q3(cx,9);
return 0;
}
t1=q60(cx,1,1);
q61(cx,(4|(t1<<8)),1);
if((*qptr(cx,49184)!=6)){
q3(cx,12);
return 0;
}
q14(cx);
q62(cx,(2|(t0<<8)),(65536+2));
q62(cx,(4|(t1<<8)),1);
q35(cx,q32(22,0,0,(1+(j==36)*19+(j==41)*22+(j==42)*23)));
q35(cx,q32(22,1,0,0));
q35(cx,q32(22,5,0,0));
q35(cx,(57<<26));
q35(cx,q33(10,4,0,0));
o=1;
}
else {
ap=0;
t0=0;
t1=0;
t2=0;
t3=0;
while(((ap<4)&(*qptr(cx,49176)==0))){
at=q47(cx,1);
if(((qtint(cx,at)==0))){
q3(cx,9);
return 0;
}
{
t=q60(cx,1,1);
q61(cx,(4|(t<<8)),1);
if((ap==0)){
t0=t;
}
if((ap==1)){
t1=t;
}
if((ap==2)){
t2=t;
}
if((ap==3)){
t3=t;
}
}
ap=(ap+1);
if((ap<4)){
if((*qptr(cx,49184)!=10)){
q3(cx,12);
return 0;
}
q14(cx);
}
}
if((*qptr(cx,49184)!=6)){
q3(cx,12);
return 0;
}
q14(cx);
ai=0;
while(((ai<4)&(*qptr(cx,49176)==0))){
{
t=t0;
if((ai==1)){
t=t1;
}
if((ai==2)){
t=t2;
}
if((ai==3)){
t=t3;
}
q62(cx,(ai|(t<<8)),1);
}
ai=(ai+1);
}
{
}
q35(cx,(57<<26));
q35(cx,q33(10,4,0,0));
o=1;
}
}
else {
if((j==3)){
ns=*qptr(cx,49200);
nl=*qptr(cx,49208);
q14(cx);
if((*qptr(cx,49184)==5)){
if(qvaname(cx,ns,nl)!=0){return qva(cx,qvaname(cx,ns,nl));}
k=qcsiname(cx,ns,nl);
if(k!=0){ns=ns+11;nl=nl-11;}
fi=qivisible(cx,ns,nl);
if(fi<0){if(k!=0){q3(cx,9);return 0;}vi=q44(cx,ns,nl);if(vi<0){vi=qglookup(cx,ns,nl);if(vi==0){q3(cx,7);return 0;}at=qgexpr(cx,vi);}else{at=q45(cx,vi);}
d=qvalue(cx,at);if(qctype(cx,d)==0){q3(cx,12);return 0;}t=q60(cx,d,1);q61(cx,4|(t<<8),d);o=qcall(cx,d,0-1,t);
}else{c6=qdir(cx,0)+fi*80;o=qcall(cx,q17(cx,*qptr(cx,c6+64)),fi,0-1-k);}
}
else {
vi=q44(cx,ns,nl);
if((0<=vi)){
o=q45(cx,vi);
}
else {
vi=q30(cx,ns,nl);
if((0<=vi)){
q37(cx,vi);
o=1;
}
else {
q3(cx,9);
return 0;
}
}
}
}
else {
if((j==5)){q3(cx,4);return 0;}
else {
q3(cx,4);
return 0;
}
}
}
}
}
}
}
}
}
return o;
}

int q64(int **cx,int packed){
int qual=0;int temporary=0;int parent=0;int selected=0;

int d=packed&4294967295;
int token=0;
int sb=0;
int field=0;
int count=0;
int index=0;
int found=0;
int name=0;
int length=0;
int offset=0;
int size=0;
int width=0;
int array=0;
while(((*qptr(cx,49184)==13)|(*qptr(cx,49184)==39)|(*qptr(cx,49184)==40))&(*qptr(cx,49176)==0)){
token=*qptr(cx,49184);
if(token==13){packed=qindex(cx,packed);d=packed&4294967295;}
else{
if(token==39){
d=qvalue(cx,packed);
if(q18(cx,d)==0){q3(cx,9);return 0;}
d=q19(cx,d);
}
qual=qtqual(cx,d);d=qtbare(cx,d);
if((d<100)|(4196<=d)){q3(cx,9);return 0;}
if((token==40)&(((((packed>>33)&1))&1)!=1)){temporary=1;}
sb=qdir(cx,16)+(d-100)*48;
size=q24(cx,d);
if(size==0){q3(cx,9);return 0;}
q14(cx);
if(*qptr(cx,49184)!=3){q3(cx,4);return 0;}
name=*qptr(cx,49200);length=*qptr(cx,49208);
count=*qptr(cx,(sb+24));index=0;found=0;
while(index<count){
field=qdir(cx,20)+(*qptr(cx,(sb+16))+index)*40;
if(q15(cx,(name<<8)|length,(*qptr(cx,field)<<8)|*qptr(cx,(field+8)))==1){found=field;}
index=index+1;
}
if(found==0){q3(cx,9);return 0;}
parent=d;selected=(found-qdir(cx,20)-*qptr(cx,sb+16)*40)/40;d=qtwith(cx,*qptr(cx,(found+16)),qual);offset=*qptr(cx,(found+24));array=*qptr(cx,(found+32));
width=q24(cx,d)*(array&((1<<30)-1));if((array&(1<<31))!=0){width=q24(cx,d);}
if((width<=0)|(offset<0)|(size<offset)|(size-offset<width)){q3(cx,9);return 0;}
if(quunion(cx,parent)==1){quview(cx,parent,selected);}else{qsgview(cx,offset,width);}
q14(cx);
if((array&(1<<31))!=0){packed=d|(1<<33)|((8192|(array&8191))<<34);if(temporary==1){return qvalue(cx,packed);}return packed;}
if(1<array){d=qamake(cx,d,array&((1<<30)-1));}packed=d|(1<<33);
}
}
if(temporary==1){if((*qptr(cx,49576)!=0)&(qaarray(cx,d)==1)){return d;}return qvalue(cx,packed);}return packed;
}

int q65(int **cx,int sc){
int ti=0;
int tj=0;
int tk=0;
int tr=0;
int td=0;
int tref=0;
int tag=0;
int name=0;
int len=0;
int byte=0;
int payload=0;
int changed=0;
int trailer=0;
int typecount=0;
int fi=0;
int f=0;
int rec=0;
int t2=0;
int count=0;int version=6;
f=*qptr(cx,49240);
typecount=0;changed=1;qgtypes(cx,0);
fi=0;while(fi<f){rec=qdir(cx,0)+fi*80;
if(*qptr(cx,rec+24)!=0){tr=qdir(cx,16)+(*qptr(cx,rec+64)-100)*48;*qptr(cx,tr+40)=*qptr(cx,tr+40)|(1<<32);tk=0;while(tk<=*qptr(cx,rec+40)){
tref=*qptr(cx,rec+32);if(0<tk){tref=qparam(cx,rec,tk-1);}
tag=qttag(cx,tref);
if((100<=tag)&(tag<4196)){tr=qdir(cx,16)+(tag-100)*48;*qptr(cx,tr+40)=*qptr(cx,tr+40)|(1<<32);}
tk=tk+1;}}
fi=fi+1;}
tr=*qptr(cx,69848);while(tr!=0){tag=qttag(cx,*qptr(cx,tr+16));if((100<=tag)&(tag<4196)){t2=qdir(cx,16)+(tag-100)*48;*qptr(cx,t2+40)=*qptr(cx,t2+40)|(1<<32);}
tref=*qptr(cx,tr+24);while(tref!=0){tag=qttag(cx,*qptr(cx,tref+8));if((100<=tag)&(tag<4196)){t2=qdir(cx,16)+(tag-100)*48;*qptr(cx,t2+40)=*qptr(cx,t2+40)|(1<<32);}tref=*qptr(cx,tref);}tr=*qptr(cx,tr);}
while(changed!=0){changed=0;fi=0;
while(fi<*qptr(cx,49272)){rec=qdir(cx,16)+fi*48;
if((*qptr(cx,rec+40)&(1<<32))!=0){tk=0;
while(tk<*qptr(cx,rec+24)){
tr=qdir(cx,20)+(*qptr(cx,rec+16)+tk)*40;tag=qttag(cx,*qptr(cx,tr+16));
if((100<=tag)&(tag<4196)){tr=qdir(cx,16)+(tag-100)*48;
if((*qptr(cx,tr+40)&(1<<32))==0){*qptr(cx,tr+40)=*qptr(cx,tr+40)|(1<<32);changed=1;}}
tk=tk+1;}}
fi=fi+1;}}
fi=0;while(fi<*qptr(cx,49272)){
if((*qptr(cx,qdir(cx,16)+fi*48+40)&(1<<32))!=0){typecount=typecount+1;if((*qptr(cx,qdir(cx,16)+fi*48+40)&(1<<37))!=0){version=7;}}fi=fi+1;}
if(0<sc){
trailer=*qptr(cx,49224);
q55(cx,(65|(78<<8)|(75<<16)|(65<<24)|(84<<32)|(89<<40)|(49<<48)));q55(cx,version);q55(cx,0);q55(cx,typecount);q55(cx,sc);
fi=0;while(fi<*qptr(cx,49272)){
rec=qdir(cx,16)+fi*48;
if((*qptr(cx,rec+40)&(1<<32))!=0){
qaname(cx,fi+100);

count=*qptr(cx,rec+24);q55(cx,(0<count)&((qaarray(cx,fi+100)==0)|(0<*qptr(cx,rec+32))));q55(cx,*qptr(cx,rec+32));
if(count==0){q55(cx,0);}else{q55(cx,*qptr(cx,rec+40)&65535);}
q55(cx,count);
if(qctype(cx,fi+100)!=0){q55(cx,((*qptr(cx,rec+40))>>36)&1);q55(cx,5);}
else{if(count==0){q55(cx,0);}else{q55(cx,((*qptr(cx,rec+40))>>16)&65535);}q55(cx,(*qptr(cx,rec+8)==0)+qaarray(cx,fi+100)+3*((*qptr(cx,rec+40)&(1<<34))!=0));}
tk=0;while(tk<count){t2=qdir(cx,20)+(*qptr(cx,rec+16)+tk)*40;
if(qctype(cx,fi+100)!=0){payload=112;ti=0;while(ti<7){byte=(tk>>(ti*4))&15;byte=48+byte;if(57<byte){byte=byte+7;}payload=payload|(byte<<((ti+1)*8));ti=ti+1;}q55(cx,payload);ti=1;while(ti<8){q55(cx,0);ti=ti+1;}}
else{if(qaarray(cx,fi+100)==1){q55(cx,101|(108<<8)|(101<<16)|(109<<24)|(101<<32)|(110<<40)|(116<<48));ti=1;while(ti<8){q55(cx,0);ti=ti+1;}}
else{name=*qptr(cx,t2);len=*qptr(cx,t2+8);
ti=0;while(ti<8){payload=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){payload=payload|(q0(cx,name+byte)<<(tj*8));}tj=tj+1;}
q55(cx,payload);ti=ti+1;}
}

}
qtref(cx,*qptr(cx,t2+16));
q55(cx,*qptr(cx,t2+24));q55(cx,*qptr(cx,t2+32)&((1<<31)|((1<<30)-1)));tk=tk+1;}}
fi=fi+1;}
fi=0;while(fi<f){rec=qdir(cx,0)+fi*80;
if(*qptr(cx,rec+24)!=0){name=*qptr(cx,rec);len=*qptr(cx,rec+8);
ti=0;while(ti<8){payload=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){payload=payload|(q0(cx,name+byte)<<(tj*8));}tj=tj+1;}
q55(cx,payload);ti=ti+1;}

if(*qptr(cx,rec+24)==1){q55(cx,qgbindfn(cx,fi)|((*qptr(cx,rec+56))<<2));}else{q55(cx,2|((*qptr(cx,rec+56))<<2));}q55(cx,*qptr(cx,rec+40));tk=0;
while((tk<9)|(tk<=*qptr(cx,rec+40))){tref=0;
if(tk==0){tref=*qptr(cx,rec+32);}else{if(tk<=*qptr(cx,rec+40)){tref=qparam(cx,rec,tk-1);}}
qtref(cx,qtbare(cx,tref));
tk=tk+1;}}
fi=fi+1;}
qgtypes(cx,1);qpatch(cx,trailer+16,*qptr(cx,49224)-trailer);
}
return 0<sc;
}


int qsgview(int **cx,int offset,int length){
q35(cx,q33(38,2,4,0));
q37(cx,offset);q35(cx,q33(10,12,4,0));q37(cx,length);q35(cx,q33(10,6,4,0));
q35(cx,q33(10,4,12,0));q35(cx,q32(22,5,0,0));q35(cx,q32(22,7,0,0));
q35(cx,q32(22,1,0,1));q35(cx,q32(22,0,0,33));q35(cx,(57<<26));q35(cx,q33(38,4,0,0));return 0;
}
int qsgfield(int **cx,int d,int index){
int rec=qdir(cx,16)+(d-100)*48;
if((d<100)|(4196<=d)|(index<0)|(*qptr(cx,rec+24)<=index)|(q24(cx,d)==0)){q3(cx,9);return 0;}
return qdir(cx,20)+(*qptr(cx,rec+16)+index)*40;
}
int qsgfind(int **cx,int d,int name){
int i = 0 ;
 int rec = 0 ;
 int count = 0 ;
 if(( d < 100 ) | ( 4196 <= d ) | ( qaarray(cx,d) == 1 )) { q3(cx,9) ;
 return 0 ;
 } count = *qptr(cx,qdir(cx,16) + ( d - 100 ) * 48 + 24) ;
 while(( i < count ) & ( *qptr(cx,49176) == 0 )) { rec = qsgfield(cx,d,i) ;
 if(q15(cx,((name >> 8)<<8)|(name & 255),((*qptr(cx,rec))<<8)|(*qptr(cx,rec + 8))) == 1) { return i ;
 } i = i + 1 ;
 } q3(cx,9) ;
 return 0 ;
 }


int quchoice(int **cx,int r,int d,int offset){if(r==0){return 0;}int n=(*qptr(cx,r+128));while(n!=0){if(((*qptr(cx,n+8))==d)&((*qptr(cx,n+16))==offset)){return (*qptr(cx,n+24));}n=(*qptr(cx,n));}return 0;}
int quchoose(int **cx,int r,int packed,int offset){int d=packed&((1<<32)-1);int member=packed>>32;int n=(*qptr(cx,r+128));int found=0;while(n!=0){if(((*qptr(cx,n+8))==d)&((*qptr(cx,n+16))==offset)){found=n;}n=(*qptr(cx,n));}if(found==0){found=qtalloc(cx,32);if(found==0){return 0;}(*qptr(cx,found))=(*qptr(cx,r+128));(*qptr(cx,r+128))=found;(*qptr(cx,found+8))=d;(*qptr(cx,found+16))=offset;}(*qptr(cx,found+24))=member;return 0;}
int quinit(int **cx,int slot,int packed,int offset){int d=packed&((1<<32)-1);int index=packed>>32;int field=qsgfield(cx,d,index);int temp=0;q62(cx,4|(slot<<8),q17(cx,3));qsgview(cx,offset,q24(cx,d));quview(cx,d,index);temp=q60(cx,q17(cx,3),1);q61(cx,4|(temp<<8),q17(cx,3));qsgcopy(cx,temp,(*qptr(cx,field+16))|((*qptr(cx,field+32))<<32),0-1);return temp;}

int quunion(int **cx,int d){d=qtbare(cx,d);if((d<100)|(4196<=d)){return 0;}return ((*qptr(cx,qdir(cx,16)+(d-100)*48+40))&(1<<34))!=0;}
int quhas(int **cx,int d){int i=0;int f=0;d=qtbare(cx,d);if(q18(cx,d)==1){return 0;}if(quunion(cx,d)==1){return 1;}if((d<100)|(4196<=d)){return 0;}while(i<(*qptr(cx,qdir(cx,16)+(d-100)*48+24))){f=qsgfield(cx,d,i);if(quhas(cx,(*qptr(cx,f+16)))==1){return 1;}i=i+1;}return 0;}
int qukind(int **cx,int rec,int kind){if(rec!=0){*qptr(cx,rec+40+(*qptr(cx,49432)-1)*24)=kind;}return 0;}
int qurow(int **cx,int rec,int offset,int length){int at=0;if(qsglimit(cx,3)<=(*qptr(cx,49432))){q3(cx,13);return 0;}if(rec!=0){at=rec+24+(*qptr(cx,49432))*24;(*qptr(cx,at))=offset;(*qptr(cx,at+8))=length;(*qptr(cx,at+16))=0;}(*qptr(cx,49432))=(*qptr(cx,49432))+1;return 0;}
int qucis(int **cx,int d,int pair){
int a=qsgfield(cx,d,pair&65535);int b=qsgfield(cx,d,pair>>16);int i=0;int na=0;int nb=0;int size=0;int x=0;int y=0;int e=0;int off=0;int end=0;int j=0;int finish=0;
a=qtbare(cx,*qptr(cx,a+16));b=qtbare(cx,*qptr(cx,b+16));if((a<100)|(4196<=a)|(b<100)|(4196<=b)|(quunion(cx,a)==1)|(quunion(cx,b)==1)|(qaarray(cx,a)==1)|(qaarray(cx,b)==1)){return 0;}
na=*qptr(cx,qdir(cx,16)+(a-100)*48+24);nb=*qptr(cx,qdir(cx,16)+(b-100)*48+24);
while((i<na)&(i<nb)){
x=qsgfield(cx,a,i);y=qsgfield(cx,b,i);
if((*qptr(cx,x+24)!=*qptr(cx,y+24))|(*qptr(cx,x+32)!=*qptr(cx,y+32))|(qacompat(cx,*qptr(cx,x+16),*qptr(cx,y+16))==0)|(q25(cx,*qptr(cx,x+16))!=q25(cx,*qptr(cx,y+16)))){return size;}
e=*qptr(cx,x+32);if((e&(1<<31))==0){size=*qptr(cx,x+24)+q24(cx,*qptr(cx,x+16))*(e&((1<<30)-1));i=i+1;}
else{if((e&127)==0){i=i+1;}else{
off=*qptr(cx,x+24);end=off+q24(cx,*qptr(cx,x+16));j=i;finish=0;
while((j<na)&(j<nb)&(finish==0)){
x=qsgfield(cx,a,j);y=qsgfield(cx,b,j);
if(((*qptr(cx,x+32)&(1<<31))==0)|((*qptr(cx,x+32)&127)==0)|(*qptr(cx,x+24)!=off)){finish=1;}
else{if((*qptr(cx,y+24)!=off)|(*qptr(cx,x+32)!=*qptr(cx,y+32))|(qacompat(cx,*qptr(cx,x+16),*qptr(cx,y+16))==0)|((*qptr(cx,x+8)==0)!=(*qptr(cx,y+8)==0))){return size;}j=j+1;}}
if(j<na){x=qsgfield(cx,a,j);if(((*qptr(cx,x+32)&(1<<31))!=0)&((*qptr(cx,x+32)&127)!=0)&(*qptr(cx,x+24)==off)){return size;}}
if(j<nb){y=qsgfield(cx,b,j);if(((*qptr(cx,y+32)&(1<<31))!=0)&((*qptr(cx,y+32)&127)!=0)&(*qptr(cx,y+24)==off)){return size;}}
size=end;i=j;
}}
}return size;}
int qushape(int **cx,int packed,int offset,int rec){
int d=qtbare(cx,packed&((1<<32)-1));int e=(packed>>32)&((1<<30)-1);int i=0;int j=0;int k=0;int n=0;int f=0;int size=q24(cx,d);int u=0;int prefix=0;
*qptr(cx,49448)=(*qptr(cx,49448))+1;if((qsglimit(cx,4)<(*qptr(cx,49448)))|(size<=0)|(e<=0)|(qsglimit(cx,2)<e)){q3(cx,13);return 0;}
if(qaarray(cx,d)==1){while((i<e)&(*qptr(cx,49176)==0)){qushape(cx,qaelem(cx,d)|(qacount(cx,d)<<32),offset+i*size,rec);i=i+1;}}
else{if((100<=d)&(d<4196)){n=(*qptr(cx,qdir(cx,16)+(d-100)*48+24));u=quunion(cx,d);
while((i<e)&(*qptr(cx,49176)==0)){if(u==1){qurow(cx,rec,offset+i*size,size);qukind(cx,rec,2+(quchoice(cx,*qptr(cx,70128),d,offset+i*size)<<8));}j=0;
while((j<n)&(*qptr(cx,49176)==0)){f=qsgfield(cx,d,j);if(u==1){qurow(cx,rec,offset+i*size,(q24(cx,(*qptr(cx,f+16)))*((*qptr(cx,f+32))&((1<<30)-1))));qukind(cx,rec,3);}
if((*qptr(cx,f+32)&(1<<31))!=0){qbfrow(cx,f,offset+i*size+*qptr(cx,f+24),rec);}else{qushape(cx,(*qptr(cx,f+16))|((*qptr(cx,f+32))<<32),offset+i*size+(*qptr(cx,f+24)),rec);}if(u==1){qurow(cx,rec,0,0);qukind(cx,rec,4);}j=j+1;}
if(u==1){j=0;while(j<n){k=j+1;while(k<n){prefix=qucis(cx,d,j|(k<<16));if(0<prefix){qurow(cx,rec,j,k);qukind(cx,rec,6+(prefix<<8));}k=k+1;}j=j+1;}qurow(cx,rec,0,0);qukind(cx,rec,5);}i=i+1;}
}else{n=1;if(q18(cx,d)==1){n=e;}while((i<n)&(*qptr(cx,49176)==0)){f=size*e;if(q18(cx,d)==1){f=16;}qurow(cx,rec,offset+i*size,f);qukind(cx,rec,q18(cx,d)==1);i=i+1;}}}*qptr(cx,49448)=(*qptr(cx,49448))-1;return 0;}
int quview(int **cx,int d,int member){int slot=q60(cx,q17(cx,3),1);int rec=0;q61(cx,4|(slot<<8),q17(cx,3));rec=qsgdesc(cx,d,1);if((*qptr(cx,49176))!=0){return 0;}qlemit(cx,rec);q35(cx,q33(38,6,4,0));q62(cx,2|(slot<<8),q17(cx,3));q37(cx,member);q35(cx,q32(22,5,0,0));q35(cx,q32(22,1,0,6));q35(cx,q32(22,0,0,33));q35(cx,57<<26);q35(cx,q33(38,4,0,0));return 0;}

int qsgshape(int **cx,int packed,int offset,int rec){
int d=qtbare(cx,packed&((1<<32)-1));int e=(packed>>32)&((1<<30)-1);
int i=0;int j=0;int n=0;int field=0;int size=q24(cx,d);int at=0;
*qptr(cx,49448)=*qptr(cx,49448)+1;
if((qsglimit(cx,4)<*qptr(cx,49448))|(size<=0)|(e<=0)|(qsglimit(cx,2)<e)){q3(cx,13);return 0;}
if((100<=d)&(d<4196)){
n=*qptr(cx,qdir(cx,16)+(d-100)*48+24);
while((i<e)&(*qptr(cx,49176)==0)){
j=0;while((j<n)&(*qptr(cx,49176)==0)){
field=qsgfield(cx,d,j);
if((*qptr(cx,field+32)&(1<<31))!=0){qbfrow(cx,field,offset+i*size+*qptr(cx,field+24),rec);}else{qsgshape(cx,*qptr(cx,field+16)|((*qptr(cx,field+32))<<32),offset+i*size+*qptr(cx,field+24),rec);}j=j+1;
}i=i+1;}
}else{
n=1;if(q18(cx,d)==1){n=e;}
while((i<n)&(*qptr(cx,49176)==0)){
if(qsglimit(cx,3)<=*qptr(cx,49432)){q3(cx,13);return 0;}
if(rec!=0){
at=rec+24+*qptr(cx,49432)*24;*qptr(cx,at)=offset+i*size;
*qptr(cx,at+8)=size*e;if(q18(cx,d)==1){*qptr(cx,at+8)=16;}*qptr(cx,at+16)=q18(cx,d)==1;
}*qptr(cx,49432)=*qptr(cx,49432)+1;i=i+1;
}
}*qptr(cx,49448)=*qptr(cx,49448)-1;return 0;
}
int qsgdesc(int **cx,int d,int e){
int count=0;int length=0;int size=0;int rec=0;int i=0;
*qptr(cx,49432)=0;*qptr(cx,49448)=0;if(quhas(cx,d)==1){qushape(cx,d|(e<<32),0,0);}else{qsgshape(cx,d|(e<<32),0,0);}count=*qptr(cx,49432);
if(*qptr(cx,49176)!=0){return 0;}
length=25+count*24;size=32+q16(length,8);
if(65535<length){q3(cx,8);return 0;}
if(*qptr(cx,68456)-*qptr(cx,49224)<size+8){qoutneed(cx,size+8);return 0;}
*qptr(cx,68456)=*qptr(cx,68456)-size;rec=qdir(cx,32)+*qptr(cx,68456);
while(i<size){*qptr(cx,rec+i)=0;i=i+8;}
*qptr(cx,rec)=*qptr(cx,49400);*qptr(cx,rec+8)=length;*qptr(cx,rec+16)=0-1;*qptr(cx,49400)=rec;
*qptr(cx,49432)=0;*qptr(cx,49448)=0;if(quhas(cx,d)==1){qushape(cx,d|(e<<32),0,rec+32);}else{qsgshape(cx,d|(e<<32),0,rec+32);}
*qptr(cx,rec+32)=135;if(quhas(cx,d)==1){*qptr(cx,rec+32)=142;}*qptr(cx,rec+40)=q24(cx,d)*(e&((1<<30)-1));*qptr(cx,rec+48)=count;
return rec;
}
int qaplane(int **cx,int d){
int bare=qtbare(cx,d);
if((100<=bare)&(bare<4196)){return 65539;}return d;}
int qapcopy(int **cx,int d,int slot){
int src=0;int dst=0;
d=qtbare(cx,d);
src=q60(cx,65539,1);if(*qptr(cx,49176)!=0){return 0;}
q61(cx,4|(src<<8),65539);
if(slot<0){slot=q60(cx,d,1);if(*qptr(cx,49176)!=0){return 0;}}
q35(cx,q32(45,2,0,slot));q37(cx,q24(cx,d));q35(cx,q32(22,6,0,0));
q35(cx,q32(22,1,0,0));q35(cx,q32(22,0,0,33));q35(cx,57<<26);
q35(cx,q32(45,4,0,slot));dst=q60(cx,65539,1);if(*qptr(cx,49176)!=0){return 0;}
q61(cx,4|(dst<<8),65539);qsgcopy(cx,dst,d|(1<<32),src);
return dst;}
int qsgcopy(int **cx,int slot,int packed,int source){
int d=packed&((1<<32)-1);int e=packed>>32;int rec=qsgdesc(cx,d,e);
if(*qptr(cx,49176)!=0){return 0;}
qlemit(cx,rec);q35(cx,q33(38,6,4,0));q62(cx,2|(slot<<8),65539);
if(source<0){q35(cx,q32(22,4,0,0));q35(cx,q32(22,5,0,0));}
else{q62(cx,4|(source<<8),65539);}
q35(cx,q32(22,1,0,2+(0<=source)));q35(cx,q32(22,0,0,33));q35(cx,(57<<26));return 0;
}
int qsgassign(int **cx,int destination,int d){
if(qaarray(cx,d)==1){q3(cx,9);return 0;}
int source=0;int type=q47(cx,1);
if((type!=d)|(*qptr(cx,49176)!=0)){q3(cx,9);return 0;}
source=q60(cx,65539,1);q61(cx,4|(source<<8),65539);
return qsgcopy(cx,destination,d|(1<<32),source);
}
int qsgput(int **cx,int slot,int d,int offset){
qtconvert(cx,d);

int temp=q60(cx,d,1);
q61(cx,4|(temp<<8),d);q37(cx,offset);q35(cx,q33(10,12,4,0));q62(cx,6|(slot<<8),q17(cx,3));
q35(cx,q33(39,6,6,12));q62(cx,4|(temp<<8),d);
if(q18(cx,d)==1){q35(cx,q32(41,4,6,0));}
else{q35(cx,q33(43,4,6,0)+qtwidth(cx,d));}
return 0;
}
int qsginit(int **cx,int slot,int packed,int offset){int d=qtbare(cx,packed&((1<<32)-1));
int e=packed>>32;
int index=0;
int count=0;
int field=0;
int cd=0;
int ce=0;
int at=0;
int type=0;
int temp=0;
int brace=0;
int i=0;
int rec=0;
int byte=0;
int target=0;int value=0;
if(((packed>>63)&1)!=0){brace=*qptr(cx,49184)==7;if(brace==1){q14(cx);}
q62(cx,4|(slot<<8),q17(cx,3));qsgview(cx,offset,q24(cx,d));temp=qcfsave(cx,q17(cx,d));type=q47(cx,1);if(q42(cx,d,type)==0){q3(cx,9);return 0;}qbfstore(cx,d|(1<<33)|((8192|((packed>>32)&8191))<<34),temp);
if(brace==1){if(*qptr(cx,49184)==10){q14(cx);}if(*qptr(cx,49184)!=8){q3(cx,10);return 0;}q14(cx);}return 0;}

if((e==1)&(qaarray(cx,d)==1)){e=qacount(cx,d)+(1<<30);
d=qaelem(cx,d);
}*qptr(cx,49440)=*qptr(cx,49440)+1;
if(qsglimit(cx,4)<*qptr(cx,49440)){q3(cx,13);
return 0;
}if(((1<<30)<=e)&(*qptr(cx,49184)==7)){brace=1;q14(cx);}
if(((1<<30)<=e)&(qbslit(cx,d,brace)==1)){rec=*qptr(cx,49408);
count=*qptr(cx,rec+8);
if((e&((1<<30)-1))<count-1){q3(cx,9);
return 0;
}i=0;
while((i<count)&(i<(e&((1<<30)-1)))&(*qptr(cx,49176)==0)){byte=((*qptr(cx,rec+32+(i&(0-8))))>>((i&7)*8))&255;
q37(cx,byte);
qsgput(cx,slot,2,offset+i);
i=i+1;
}q14(cx);
if(brace==1){if(*qptr(cx,49184)==10){q14(cx);}if(*qptr(cx,49184)!=8){q3(cx,10);return 0;}q14(cx);}

*qptr(cx,49440)=*qptr(cx,49440)-1;
return 0;
}if((e==1)&((d<100)|(4196<=d))){brace=*qptr(cx,49184)==7;
if(brace==1){q14(cx);
}type=q47(cx,1);
if(q42(cx,d,type)==0){q3(cx,9);
return 0;
}qsgput(cx,slot,d,offset);
if(brace==1){if(*qptr(cx,49184)==10){q14(cx);
}if(*qptr(cx,49184)!=8){q3(cx,10);
return 0;
}q14(cx);
}*qptr(cx,49440)=*qptr(cx,49440)-1;
return 0;
}if((e==1)&(*qptr(cx,49184)!=7)){q62(cx,4|(slot<<8),q17(cx,3));
qsgview(cx,offset,q24(cx,d));
temp=q60(cx,q17(cx,3),1);
q61(cx,4|(temp<<8),q17(cx,3));
qsgassign(cx,temp,d);
*qptr(cx,49440)=*qptr(cx,49440)-1;
return 0;
}if(brace==0){if(*qptr(cx,49184)!=7){q3(cx,10);
return 0;
}q14(cx);
}
count=e&((1<<30)-1);
if(e==1){count=*qptr(cx,qdir(cx,16)+(d-100)*48+24);
}while((*qptr(cx,49184)!=8)&(*qptr(cx,49176)==0)){cd=d;
ce=e;
at=offset;
target=slot;
if((*qptr(cx,49184)==40)|(*qptr(cx,49184)==13)){i=0;
while(((*qptr(cx,49184)==40)|(*qptr(cx,49184)==13))&(*qptr(cx,49176)==0)){if((ce==1)&(qaarray(cx,cd)==1)){ce=qacount(cx,cd)+(1<<30);
cd=qaelem(cx,cd);
}if(*qptr(cx,49184)==40){if(ce!=1){q3(cx,9);
return 0;
}q14(cx);
if(*qptr(cx,49184)!=3){q3(cx,10);
return 0;
}temp=qsgfind(cx,cd,((*qptr(cx,49200))<<8)|*qptr(cx,49208));
field=qsgfield(cx,cd,temp);
if(i==0){index=temp;
}if(quunion(cx,cd)==1){target=quinit(cx,target,cd|(temp<<32),at);
at=0;
}at=at+*qptr(cx,field+24);
cd=*qptr(cx,field+16);
ce=*qptr(cx,field+32);
q14(cx);
}else{if((ce<(1<<30))|((ce&(1<<31))!=0)){q3(cx,9);
return 0;
}q14(cx);
if(*qptr(cx,49184)!=4){q3(cx,10);
return 0;
}temp=*qptr(cx,49192);
if((temp<0)|((ce&((1<<30)-1))<=temp)){q3(cx,13);
return 0;
}if(i==0){index=temp;
}at=at+temp*q24(cx,cd);
ce=1;
q14(cx);
if(*qptr(cx,49184)!=14){q3(cx,10);
return 0;
}q14(cx);
}i=i+1;
}if(*qptr(cx,49184)!=20){q3(cx,10);
return 0;
}q14(cx);
}else{if(e==1){i=0;while((index<count)&(i==0)){field=qsgfield(cx,d,index);if(*qptr(cx,field+8)!=0){i=1;}else{index=index+1;}}}if(count<=index){q3(cx,13);
return 0;
}if(e==1){field=qsgfield(cx,d,index);
if(quunion(cx,d)==1){target=quinit(cx,slot,d|(index<<32),offset);
at=0;
}cd=*qptr(cx,field+16);
ce=*qptr(cx,field+32);
at=at+*qptr(cx,field+24);
}else{ce=1;
at=at+index*q24(cx,d);
}}qsginit(cx,target,cd|(ce<<32),at);
index=index+1;
if((e==1)&(quunion(cx,d)==1)){if(*qptr(cx,49184)==10){q14(cx);
}if(*qptr(cx,49184)!=8){q3(cx,10);
return 0;
}}if(*qptr(cx,49184)!=10){if(*qptr(cx,49184)!=8){q3(cx,10);
return 0;
}}else{q14(cx);
}}if(*qptr(cx,49184)!=8){q3(cx,10);
return 0;
}q14(cx);
*qptr(cx,49440)=*qptr(cx,49440)-1;
return 0;
}
int qsv(int **cx,int d){
int i=0;int f=0;int t=0;int n=0;int slot=0;int temp=0;
if((*qptr(cx,68480)!=2)|(d<100)|(4196<=d)){q3(cx,9);return 0;}
if((qctype(cx,d)!=0)|(quunion(cx,d)!=0)|(q24(cx,d)<=0)){q3(cx,9);return 0;}
n=*qptr(cx,qdir(cx,16)+(d-100)*48+24);
while(i<n){
if(qcfcharge(cx,4)==0){return 0;}
f=qsgfield(cx,d,i);if(*qptr(cx,49176)!=0){return 0;}t=*qptr(cx,f+16);
if((*qptr(cx,f+32)!=1)|((qtint(cx,t)==0)&(q18(cx,t)==0))){q3(cx,9);return 0;}
i=i+1;
}
slot=q60(cx,d,1);if(*qptr(cx,49176)!=0){return 0;}
qsgdecl(cx,slot,d|(1<<32));if(*qptr(cx,49176)!=0){return 0;}
q35(cx,q32(45,4,0,slot));temp=q60(cx,65539,1);if(*qptr(cx,49176)!=0){return 0;}
q61(cx,4|(temp<<8),65539);
qsgcopy(cx,temp,d|(1<<32),0-1);if(*qptr(cx,49176)!=0){return 0;}
qsginit(cx,temp,d|(1<<32),0);if(*qptr(cx,49176)!=0){return 0;}
q35(cx,q32(45,4,0,slot));return d;
}
int qsgdecl(int **cx,int slot,int packed){
int d=packed&((1<<32)-1);int e=packed>>32;
int temp=0;int size=q24(cx,d)*(e&((1<<30)-1));
if(*qptr(cx,68480)!=2){q3(cx,9);return 0;}
q35(cx,q32(45,2,0,slot));q37(cx,size);q35(cx,q32(22,6,0,0));q35(cx,q32(22,1,0,0));q35(cx,q32(22,0,0,33));q35(cx,(57<<26));
if(*qptr(cx,49184)==20){
q14(cx);q35(cx,q32(45,4,0,slot));temp=q60(cx,65539,1);q61(cx,4|(temp<<8),65539);
if((*qptr(cx,49184)==7)|(((1<<30)<=e)&(qbslit(cx,d,0)==1))|((qaarray(cx,d)==1)&(qbslit(cx,qaelem(cx,d),0)==1))){
qsgcopy(cx,temp,d|(e<<32),0-1);*qptr(cx,49440)=0;qsginit(cx,temp,d|(e<<32),0);
}else{if(e!=1){q3(cx,9);return 0;}qsgassign(cx,temp,d);}
}
return 0;
}


int qsglimit(int **cx,int i){
int *h=*(cx+34);
return *(h+128+i);
}

int qsgscale(int **cx,int size){
q35(cx,q33(10,10,12,0));q37(cx,size);q35(cx,q33(11,12,10,4));
q35(cx,q33(12,0,12,4));q35(cx,q33(9,0,0,10));q35(cx,(48<<26)|3);
q35(cx,q32(22,0,0,0));q35(cx,q33(39,4,0,12));
q35(cx,q33(39,4,6,12));return 0;
}

/* TC137 canonical qualifiers are allocated from the charged output arena.
   IDs occupy the unused 16-bit base-type space; nesting remains compositional. */
int qtalloc(int **cx, int bytes ) { int at = *qptr(cx,68456) - q16(bytes , 8 ) ; int i = 0 ; if(( at < 0 ) | ( at < *qptr(cx,49224) + 8 ) ) { qoutneed(cx, q16(bytes,8)+8 ) ; return 0 ; } *qptr(cx,68456) = at ; at = qdir(cx, 32 ) + at ; while(i < bytes ) { *qptr(cx,at + i) = 0 ; i = i + 8 ; } return at ; }
int qtnode(int **cx, int d ) { int at = *qptr(cx,49504) ; if(( d < 16384 ) | ( 65535 < d ) ) { return 0 ; } while(at != 0 ) { if(*qptr(cx,at + 8) == d ) { return at ; } at = *qptr(cx,at) ; } q3(cx, 10 ) ; return 0 ; }
int qtbare(int **cx, int d ) { int at = qtnode(cx, d ) ; if(at != 0 ) { return *qptr(cx,at + 16) ; } return d ; }
int qtqual(int **cx, int d ) { int at = qtnode(cx, d ) ; if(at != 0 ) { return *qptr(cx,at + 24) ; } return 0 ; }
int qtwith(int **cx,int d,int quals){
int at = *qptr(cx,49504) ;
 int base = qtbare(cx,d) ;
 int q = qtqual(cx,d) | quals ;
 if(q == 0) { return d ;
 } if(qaarray(cx,base) == 1) { return qamake(cx,qtwith(cx,qaelem(cx,base),q),qacount(cx,base)) ;
 } while(at != 0) { if(( *qptr(cx,at + 16) == base ) & ( *qptr(cx,at + 24) == q )) { return *qptr(cx,at + 8) ;
 } at = *qptr(cx,at) ;
 } if(49151 <= *qptr(cx,49512)) { q3(cx,8) ;
 return 0 ;
 } at = qtalloc(cx,32) ;
 if(at == 0) { return 0 ;
 } *qptr(cx,at) = *qptr(cx,49504) ;
 *qptr(cx,at + 8) = 16384 + *qptr(cx,49512) ;
 *qptr(cx,at + 16) = base ;
 *qptr(cx,at + 24) = q ;
 *qptr(cx,49512) = *qptr(cx,49512) + 1 ;
 *qptr(cx,49504) = at ;
 return *qptr(cx,at + 8) ;
 }
int qtint(int **cx, int d ) { d = qtbare(cx, d ) ; return(d == 1 ) | ( d == 2 ) | ( ( 5 <= d ) & ( d <= 15 ) ) ; }
int qtunsigned(int **cx, int d ) { d = qtbare(cx, d ) ; return(d == 2 ) | ( d == 5 ) | ( d == 7 ) | ( d == 9 ) | ( d == 10 ) | ( d == 12 ) | ( d == 14 ) ; }
int qtrank(int **cx, int d ) { d = qtbare(cx, d ) ; if(d == 5 ) { return 0 ; } if(( d == 2 ) | ( d == 6 ) | ( d == 7 ) ) { return 1 ; } if(( d == 8 ) | ( d == 9 ) ) { return 2 ; } if(( d == 1 ) | ( d == 10 ) | (d == 15)) { return 3 ; } if(( d == 11 ) | ( d == 12 ) ) { return 4 ; } return 5 ; }
int qtbits(int **cx, int d ) { int rank = qtrank(cx, d ) ; if(rank == 0 ) { return 1 ; } if(rank == 1 ) { return 8 ; } if(rank == 2 ) { return 16 ; } return 64 ; }
int qtpromote(int **cx, int d ) { d = qtbare(cx, d ) ; if((qtrank(cx, d ) < 3)|(d==15)) { return 1 ; } return d ; }
int qtcommon(int **cx, int a , int b ) { int rank = 0 ; int u = 0 ; a = qtpromote(cx, a ) ; b = qtpromote(cx, b ) ; rank = qtrank(cx, a ) ; if(rank < qtrank(cx, b ) ) { rank = qtrank(cx, b ) ; } u = qtunsigned(cx, a ) | qtunsigned(cx, b ) ; if(rank == 3 ) { if(u == 1 ) { return 10 ; } return 1 ; } return 11 + ( rank - 4 ) * 2 + u ; }
int qtwidth(int **cx, int d ) { int n = q24(cx, d ) ;if(n==4){return 2;} if(n == 1 ) { return 0 ; } if(n == 2 ) { return 1 ; } return 3 ; }
int qtconvert(int **cx, int d ) { int n = 0 ; int jump = 0 ; if(qtint(cx, d ) == 0 ) { return 0 ; } d = qtbare(cx, d ) ; n = qtbits(cx, d ) ; if(n == 1 ) { q35(cx, q32(21 , 0 , 4 , 0 ) ) ; q35(cx, q32(22 , 4 , 0 , 0 ) ) ; q35(cx, ( 48 << 26 ) | 2 ) ; q35(cx, q32(22 , 4 , 0 , 1 ) ) ; return 0 ; } if(n < 64 ) { q35(cx, q32(22 , 12 , 0 , 64 - n ) ) ; q35(cx, q33(6 , 4 , 4 , 12 ) ) ; jump = 8 ; if(qtunsigned(cx, d ) == 1 ) { jump = 7 ; } q35(cx, q33(jump , 4 , 4 , 12 ) ) ; } return 0 ; }
int qtconstant(int **cx, int value , int d ) { int n = qtbits(cx, d ) ; int mask = 0 ; if(n == 1 ) { return value != 0 ; } if(n == 64 ) { return value ; } mask = ( 1 << n ) - 1 ; value = value & mask ; if(( qtunsigned(cx, d ) == 0 ) & ( ( 1 << ( n - 1 ) ) <= value ) ) { value = value - ( 1 << n ) ; } return value ; }
int qtult(int **cx, int a , int b ) { if(( a >> 1 ) != ( b >> 1 ) ) { return(a >> 1 ) < ( b >> 1 ) ; } return(a & 1 ) < ( b & 1 ) ; }
int qtudiv(int **cx, int a , int b ) { int q = 0 ; int r = 0 ; if(b == 0 ) { q3(cx, 33 ) ; return 0 ; } if(b < 0 ) { return 1 - qtult(cx, a , b ) ; } q = ( a >> 1 ) / b ; r = ( a >> 1 ) % b ; q = q + q ; r = r + r + ( a & 1 ) ; if(qtult(cx, r , b ) == 0 ) { q = q + 1 ; } return q ; }
int qtprec(int **cx, int token ) { if(token == 45 ) { return 1 ; } if(token == 44 ) { return 2 ; } if(token == 33 ) { return 3 ; } if(token == 75 ) { return 4 ; } if(token == 12 ) { return 5 ; } if(( token == 29 ) | ( token == 30 ) ) { return 6 ; } if(( token == 27 ) | ( token == 28 ) | ( token == 46 ) | ( token == 47 ) ) { return 7 ; } if(( token == 31 ) | ( token == 32 ) ) { return 8 ; } if(( token == 21 ) | ( token == 22 ) ) { return 9 ; } if(( token == 11 ) | ( token == 51 ) | ( token == 52 ) ) { return 10 ; } return 0 ; }
/* Literal accumulation compares against UINT64_MAX/base before multiplying. */
int qtnumber(int **cx) { int value = 0 ; int base = 10 ; int c = q1(cx) ; int digit = 0 ; int count = 0 ; int prev = 0 ; int limit = 1844674407370955161 ; int last = 5 ; int u = 0 ; int l = 0 ; int lc = 0 ; int d = 1 ; if(c == 48 ) { base = 8 ; limit = ( 1 << 61 ) - 1 ; last = 7 ; if(( q0(cx, *qptr(cx,49152) + 1 ) == 120 ) | ( q0(cx, *qptr(cx,49152) + 1 ) == 88 ) ) { base = 16 ; limit = ( 1 << 60 ) - 1 ; last = 15 ; q2(cx) ; q2(cx) ; } else { if(( q0(cx, *qptr(cx,49152) + 1 ) == 98 ) | ( q0(cx, *qptr(cx,49152) + 1 ) == 66 ) ) { base = 2 ; limit = ( 1 << 63 ) - 1 ; last = 1 ; q2(cx) ; q2(cx) ; } } } c = q1(cx) ; digit = q9(c ) ; while(( 0 <= digit ) | ( c == 39 ) ) { if(c == 39 ) { if(prev == 0 ) { q3(cx, 3 ) ; return 0 ; } prev = 0 ; q2(cx) ; } else { if(( base <= digit ) | ( qtult(cx, limit , value ) == 1 ) | ( ( value == limit ) & ( last < digit ) ) ) { q3(cx, 3 ) ; return 0 ; } value = value * base + digit ; count = count + 1 ; prev = 1 ; q2(cx) ; } c = q1(cx) ; digit = q9(c ) ; } if(( count == 0 ) | ( prev == 0 ) ) { q3(cx, 3 ) ; return 0 ; } if(( c == 85 ) | ( c == 117 ) ) { u = 1 ; q2(cx) ; c = q1(cx) ; } if(( c == 76 ) | ( c == 108 ) ) { lc = c ; l = 1 ; q2(cx) ; c = q1(cx) ; if(c == lc ) { l = 2 ; q2(cx) ; c = q1(cx) ; } } if(( c == 85 ) | ( c == 117 ) ) { if(u != 0 ) { q3(cx, 3 ) ; return 0 ; } u = 1 ; q2(cx) ; c = q1(cx) ; } if(( q6(c ) == 1 ) | ( c == 46 ) | ( c == 39 ) ) { q3(cx, 3 ) ; return 0 ; } if(value < 0 ) { if(( base == 10 ) & ( u == 0 ) ) { q3(cx, 3 ) ; return 0 ; } u = 1 ; } if(l == 0 ) { d = 1 ; if(u == 1 ) { d = 10 ; } } else { d = 9 + l * 2 + u ; } *qptr(cx,49456) = d ; *qptr(cx,49192) = value ; *qptr(cx,49184) = 4 ; return 0 ; }
/* Scalar operations use R5/R4. No bytewise or software-division runtime loop. */
int qtarith(int **cx, int op , int a , int b ) { int d = qtcommon(cx, a , b ) ; int u = qtunsigned(cx, d ) ; int code = 0 ; int cond = 0 ; int construction = *qptr(cx,68480) == 1 ; if(( qtint(cx, a ) == 0 ) | ( qtint(cx, b ) == 0 ) ) { q3(cx, 9 ) ; return 0 ; } if(( op == 31 ) | ( op == 32 ) ) { d = qtpromote(cx, a ) ; u = qtunsigned(cx, d ) ; } if(op == 21 ) { code = 24 ; if(( u == 1 ) | ( construction == 1 ) ) { code = 1 ; } } if(op == 22 ) { code = 25 ; if(( u == 1 ) | ( construction == 1 ) ) { code = 2 ; } } if(op == 11 ) { code = 26 ; if(( u == 1 ) | ( construction == 1 ) ) { code = 11 ; } } if(op == 51 ) { code = 12 + u * 2 ; } if(op == 52 ) { code = 13 + u * 2 ; } if(op == 31 ) { code = 27 + u ; if(construction == 1 ) { code = 6 ; } } if(op == 32 ) { code = 29 + u ; if(construction == 1 ) { code = 7 ; } } if(op == 12 ) { code = 3 ; } if(op == 33 ) { code = 4 ; } if(op == 75 ) { code = 5 ; } if(code != 0 ) { q35(cx, q33(code , 4 , 5 , 4 ) ) ; return d ; } if(( op == 27 ) | ( op == 28 ) | ( op == 29 ) | ( op == 30 ) | ( op == 46 ) | ( op == 47 ) ) { if(u == 1 ) { q35(cx, q32(22 , 12 , 0 , 1 ) ) ; q35(cx, q32(22 , 10 , 0 , 63 ) ) ; q35(cx, q33(6 , 12 , 12 , 10 ) ) ; q35(cx, q33(5 , 5 , 5 , 12 ) ) ; q35(cx, q33(5 , 4 , 4 , 12 ) ) ; } q35(cx, q33(9 , 0 , 5 , 4 ) ) ; q35(cx, q32(22 , 4 , 0 , 0 ) ) ; if(op == 27 ) { cond = 3 ; } if(op == 28 ) { cond = 5 ; } if(op == 29 ) { cond = 1 ; } if(op == 30 ) { cond = 0 ; } if(op == 46 ) { cond = 4 ; } if(op == 47 ) { cond = 2 ; } q35(cx, ( 48 << 26 ) | ( cond << 22 ) | 2 ) ; q35(cx, q32(22 , 4 , 0 , 1 ) ) ; return 1 ; } q3(cx, 9 ) ; return 0 ; }
int qtunary(int **cx, int op , int d ) { int code = 25 ; if((op==73)&(q18(cx,d)==1)){qbooltruth(cx,d);q35(cx,q32(22,5,0,1));q35(cx,q33(5,4,4,5));return 1;} if(qtint(cx, d ) == 0 ) { q3(cx, 9 ) ; return 0 ; } d = qtpromote(cx, d ) ; if(op == 21 ) { return d ; } if(op == 22 ) { if(( qtunsigned(cx, d ) == 1 ) | ( *qptr(cx,68480) == 1 ) ) { code = 2 ; } q35(cx, q32(22 , 5 , 0 , 0 ) ) ; q35(cx, q33(code , 4 , 5 , 4 ) ) ; return d ; } if(op == 73 ) { qbooltruth(cx, d ) ; q35(cx, q32(22 , 5 , 0 , 1 ) ) ; q35(cx, q33(5 , 4 , 4 , 5 ) ) ; return 1 ; } if(op == 74 ) { q35(cx, q32(22 , 5 , 0 , 0 - 1 ) ) ; q35(cx, q33(5 , 4 , 4 , 5 ) ) ; return d ; } q3(cx, 9 ) ; return 0 ; }

int qtlookup(int **cx, int ns , int nl , int tags ) { int at = *qptr(cx,49520) ; int kind = 0 ; while(at != 0 ) { kind = *qptr(cx,at + 24) ; if(( ( (kind==4)|(kind==5)|(kind==7) ) == tags ) & ( q15(cx,(ns<<8)|nl,(*qptr(cx,at+8)<<8)|*qptr(cx,at+16)) == 1 ) ) { return at ; } at = *qptr(cx,at) ; } return 0 ; }
int qtbind(int **cx, int name , int kind , int value ) { int at = qtlookup(cx, name >> 8 , name & 255 , ((kind==4)|(kind==5)|(kind==7)) ) ; int ns = name >> 8 ; int nl = name & 255 ;
if((*qptr(cx,49528)==0)&((kind==1)|(kind==3))){
int fi=q38(cx,ns,nl);if(fi>=0){if((*qptr(cx,qdir(cx,0)+fi*80+72)&16)!=0){q3(cx,10);return 0;}}}
if(at != 0 ) { if(( *qptr(cx,at + 40) == *qptr(cx,49528) ) ) { if(( kind == 1 ) & ( *qptr(cx,at + 24) == 1 ) & ( *qptr(cx,at + 32) == value ) ) { return 0 ; } q3(cx, 10 ) ; return 0 ; } } at = qtalloc(cx, 48 ) ; if(at == 0 ) { return 0 ; } *qptr(cx,at) = *qptr(cx,49520) ; *qptr(cx,at + 8) = ns ; *qptr(cx,at + 16) = nl ; *qptr(cx,at + 24) = kind ; *qptr(cx,at + 32) = value ; *qptr(cx,at + 40) = *qptr(cx,49528) ; *qptr(cx,49520) = at ; return 0 ; }
int qtfold(int **cx, int packed , int a , int b ) { int op = packed & 255 ; int type = packed >> 8 ; int u = qtunsigned(cx, type ) ; int r = 0 ; int bad = 0 ; int max = ( 1 << 63 ) - 1 ; int min = 1 << 63 ; if(op == 21 ) { r = a + b ; if(( u == 0 ) & ( ( ( a < 0 ) == ( b < 0 ) ) & ( ( r < 0 ) != ( a < 0 ) ) ) ) { bad = 1 ; } } if(op == 22 ) { r = a - b ; if(( u == 0 ) & ( ( ( a < 0 ) != ( b < 0 ) ) & ( ( r < 0 ) != ( a < 0 ) ) ) ) { bad = 1 ; } } if(op == 11 ) { r = a * b ; if(u == 0 ) { if(( ( a == min ) & ( b == 0 - 1 ) ) | ( ( b == min ) & ( a == 0 - 1 ) ) ) { bad = 1 ; } else { if(b != 0 ) { if(r / b != a ) { bad = 1 ; } } } } } if(( op == 51 ) | ( op == 52 ) ) { if(( b == 0 ) | ( ( u == 0 ) & ( a == min ) & ( b == 0 - 1 ) ) ) { bad = 1 ; } else { if(u == 1 ) { r = qtudiv(cx, a , b ) ; if(op == 52 ) { r = a - r * b ; } } else { if(op == 51 ) { r = a / b ; } else { r = a % b ; } } } } if(( op == 31 ) | ( op == 32 ) ) { if(( b < 0 ) | ( 63 < b ) ) { bad = 1 ; } else { if(op == 31 ) { r = a << b ; if(( u == 0 ) & ( ( a < 0 ) | ( max >> b < a ) ) ) { bad = 1 ; } } else { r = a >> b ; if(( u == 0 ) & ( a < 0 ) & ( b != 0 ) ) { r = r | ( ( 0 - 1 ) << ( 64 - b ) ) ; } } } } if(op == 12 ) { r = a & b ; } if(op == 33 ) { r = a | b ; } if(op == 75 ) { r = a ^ b ; } if(op == 29 ) { r = a == b ; } if(op == 30 ) { r = a != b ; } if(( op == 27 ) | ( op == 28 ) | ( op == 46 ) | ( op == 47 ) ) { if(u == 1 ) { r = qtult(cx, a , b ) ; } else { r = a < b ; } if(op == 28 ) { r = r | ( a == b ) ; } if(op == 46 ) { r = ( r == 0 ) & ( a != b ) ; } if(op == 47 ) { r = r == 0 ; } } if(op == 44 ) { r = ( a != 0 ) & ( b != 0 ) ; } if(op == 45 ) { r = ( a != 0 ) | ( b != 0 ) ; } if((bad==1)&(*qptr(cx,49488)==0)&(*qptr(cx,49424)==0) ) { q3(cx, 33 ) ; } return r ; }
/* TC151: speculative, unevaluated type query. Keep sticky errors and
   cumulative work/peak accounting; unwind private code, descriptors,
   frame slots, literal and call-site records before lexing the next token. */
int qcountparse(int **cx){
int measure=*qptr(cx,49184)==23;int d=0;int count=0;int out=0;
if(*qptr(cx,49176)!=0){return 0;}
int ac0=*qptr(cx,49224);
int ac1=*qptr(cx,68456);
int ac2=*qptr(cx,49296);
int ac3=*qptr(cx,68504);
int ac4=*qptr(cx,68512);
int ac5=*qptr(cx,49400);
int ac6=*qptr(cx,49408);
int ac7=*qptr(cx,49416);
int ac8=*qptr(cx,49424);
int ac9=*qptr(cx,49432);
int ac10=*qptr(cx,49440);
int ac11=*qptr(cx,49448);
int ac12=*qptr(cx,49272);
int ac13=*qptr(cx,49280);
int ac14=*qptr(cx,49504);
int ac15=*qptr(cx,49512);
int ac16=*qptr(cx,49520);
int ac17=*qptr(cx,49528);
int ac18=*qptr(cx,49536);
int ac19=*qptr(cx,49544);
int ac20=*qptr(cx,49480);
int ac21=*qptr(cx,49488);
int ac22=*qptr(cx,49496);
int ac23=*qptr(cx,49552);
int ac24=*qptr(cx,49560);
int ac25=*qptr(cx,49568);
int ac26=*qptr(cx,49368);
int ac27=*qptr(cx,49320);
int ac28=*qptr(cx,69672);
int ac29=*qptr(cx,69752);
int ac30=*qptr(cx,69832);
int ac31=*qptr(cx,69840);
int ac32=*qptr(cx,69848);
int ac33=*qptr(cx,69856);
int ac34=*qptr(cx,69864);
int ac35=*qptr(cx,69872);
int ac36=*qptr(cx,49576);
*qptr(cx,49424)=*qptr(cx,49424)+1;*qptr(cx,49576)=1+measure;*qptr(cx,69752)=0;*qptr(cx,49488)=0;
q14(cx);if(*qptr(cx,49184)!=5){q3(cx,12);}
q14(cx);
if(qtstart(cx)==1){
out=qtalloc(cx,16);
if(out!=0){d=qtspec(cx,0);d=qadecl(cx,d,1,out);if(*qptr(cx,out+8)!=0){q3(cx,10);}}
}else{d=q47(cx,256+measure);if((measure==1)&((d&(1<<47))!=0)){q3(cx,9);}d=d&((1<<32)-1);}
if(*qptr(cx,49176)==0){
if(measure==1){count=q24(cx,d);if((*qptr(cx,49184)!=6)|(count<=0)){q3(cx,33);}}
else{
if((*qptr(cx,49184)!=6)|(qaarray(cx,d)==0)){q3(cx,9);}
else{count=qacount(cx,d);if((count<=0)|(qsglimit(cx,2)<count)|(q24(cx,d)<=0)){q3(cx,13);}}
}}
*qptr(cx,49224)=ac0;
*qptr(cx,68456)=ac1;
*qptr(cx,49296)=ac2;
*qptr(cx,68504)=ac3;
*qptr(cx,68512)=ac4;
*qptr(cx,49400)=ac5;
*qptr(cx,49408)=ac6;
*qptr(cx,49416)=ac7;
*qptr(cx,49424)=ac8;
*qptr(cx,49432)=ac9;
*qptr(cx,49440)=ac10;
*qptr(cx,49448)=ac11;
*qptr(cx,49272)=ac12;
*qptr(cx,49280)=ac13;
*qptr(cx,49504)=ac14;
*qptr(cx,49512)=ac15;
*qptr(cx,49520)=ac16;
*qptr(cx,49528)=ac17;
*qptr(cx,49536)=ac18;
*qptr(cx,49544)=ac19;
*qptr(cx,49480)=ac20;
*qptr(cx,49488)=ac21;
*qptr(cx,49496)=ac22;
*qptr(cx,49552)=ac23;
*qptr(cx,49560)=ac24;
*qptr(cx,49568)=ac25;
*qptr(cx,49368)=ac26;
*qptr(cx,49320)=ac27;
*qptr(cx,69672)=ac28;
*qptr(cx,69752)=ac29;
*qptr(cx,69832)=ac30;
*qptr(cx,69840)=ac31;
*qptr(cx,69848)=ac32;
*qptr(cx,69856)=ac33;
*qptr(cx,69864)=ac34;
*qptr(cx,69872)=ac35;
*qptr(cx,49576)=ac36;
if(*qptr(cx,49176)!=0){return 0;}
q14(cx);return count;
}

int qcfice(int **cx, int floor ) { int j = *qptr(cx,49184) ; int a = 0 ; int b = 0 ; int type = 1 ; int right = 1 ; int op = 0 ; int prec = 0 ; int inactive = 0 ; if(j == 106){a=qcountparse(cx);type=12;} else if(j == 4 ) { a = *qptr(cx,49192) ; type = *qptr(cx,49456) ; q14(cx) ; } else { if(j == 3 ) { a = q30(cx, *qptr(cx,49200) , *qptr(cx,49208) ) ; if(*qptr(cx,49496) == 0 ) { q3(cx, 33 ) ; return 0 ; } q14(cx) ; } else { if(j == 5 ) { q14(cx) ; if(qtstart(cx) == 1 ) { type = q26(cx) ; if(( qtint(cx, type ) == 0 ) | ( *qptr(cx,49184) != 6 ) ) { q3(cx, 33 ) ; return 0 ; } q14(cx) ; a = qtice(cx, 11 ) ; a = qtconstconvert(cx, a , type ) ; } else { a = qtice(cx, 1 ) ; type = *qptr(cx,49480) ; if(*qptr(cx,49184) != 6 ) { q3(cx, 33 ) ; return 0 ; } q14(cx) ; } } else { if(( j == 21 ) | ( j == 22 ) | ( j == 73 ) | ( j == 74 ) ) { q14(cx) ; a = qtice(cx, 11 ) ; type = qtpromote(cx, *qptr(cx,49480) ) ; if(j == 22 ) { a = qtfold(cx, 22 | ( type << 8 ) , 0 , a ) ; } if(j == 74 ) { a = ( 0 - 1 ) - a ; } if(j == 73 ) { a = a == 0 ; type = 1 ; } } else { if(j==23){
a=qszlit(cx);if(*qptr(cx,49176)!=0){return 0;}
if(a==0){q4(cx);if(q1(cx)==40){a=qcountparse(cx);}else{
q14(cx);if(*qptr(cx,49184)==23){qtice(cx,11);type=*qptr(cx,49480);}else{if(*qptr(cx,49184)!=4){q3(cx,33);return 0;}type=*qptr(cx,49456);q14(cx);}
a=q24(cx,type);if(a<=0){q3(cx,33);return 0;}}}
type=12;} else { q3(cx, 33 ) ; return 0 ; } } } } } while(*qptr(cx,49176) == 0 ) { op = *qptr(cx,49184) ; prec = qtprec(cx, op ) ; if(( prec == 0 ) | ( prec < floor ) ) { *qptr(cx,49480) = type ; return a ; } q14(cx) ; inactive = *qptr(cx,49488) ; if(( ( op == 44 ) & ( a == 0 ) ) | ( ( op == 45 ) & ( a != 0 ) ) ) { *qptr(cx,49488) = 1 ; } b = qtice(cx, prec + 1 ) ; right = *qptr(cx,49480) ; *qptr(cx,49488) = inactive ; if(( op == 31 ) | ( op == 32 ) ) { type = qtpromote(cx, type ) ; } else { type = qtcommon(cx, type , right ) ; } a = qtfold(cx, op | ( type << 8 ) , a , b ) ; if(( op == 27 ) | ( op == 28 ) | ( op == 29 ) | ( op == 30 ) | ( op == 46 ) | ( op == 47 ) | ( op == 44 ) | ( op == 45 ) ) { type = 1 ; } } *qptr(cx,49480) = type ; return a ; }
int qtstart(int **cx) { int j = *qptr(cx,49184) ; if(j==107){return 1;} if(( j == 1 ) | (j==97) | ( j == 19 ) | ( j == 18 ) | ( j == 15 ) | ( j == 17 ) | ( ( 57 <= j ) & ( j <= 67 ) ) ) { return 1 ; } if(j == 3 ) { return q20(cx, *qptr(cx,49200) , *qptr(cx,49208) ) > 0 ; } return 0 ; }
int qtspec(int **cx,int allowed){int inl=0;int j=0; int sign = 0 ; int shorts = 0 ; int longs = 0 ; int plain = 0 ; int qual = 0 ; int storage = 0 ; int d = 0 ; int ns = 0 ; int nl = 0 ; int tag = 0 ; int seen = 0 ; while(*qptr(cx,49176) == 0 ) { j = *qptr(cx,49184) ;
if(j==107){if(allowed==0){q3(cx,10);return 0;}inl=256;q14(cx);}
else{if(( j == 62 ) | ( j == 63 ) ) { qual = qual | ( 1 << ( j - 62 ) ) ; q14(cx) ; } else { if(( 64 <= j ) & ( j <= 67 ) ) { if((storage != 0)|(*qptr(cx,49576)!=0) ) { q3(cx, 10 ) ; return 0 ; } storage = j ; q14(cx) ; } else { if(( j == 57 ) | ( j == 58 ) ) { if(sign != 0 ) { q3(cx, 10 ) ; return 0 ; } sign = j - 56 ; seen = 1 ; q14(cx) ; } else { if(j == 59 ) { if(shorts != 0 ) { q3(cx, 10 ) ; return 0 ; } shorts = 1 ; seen = 1 ; q14(cx) ; } else { if(j == 60 ) { longs = longs + 1 ; seen = 1 ; q14(cx) ; } else { if(( j == 1 ) | ( j == 19 ) | ( j == 18 ) | ( j == 61 ) ) { if(( plain != 0 ) | ( d != 0 ) ) { q3(cx, 10 ) ; return 0 ; } plain = j ; seen = 1 ; q14(cx) ; } else { if((j==15)|(j==17)|(j==97) ) { if(( seen != 0 ) | ( d != 0 ) ) { q3(cx, 10 ) ; return 0 ; } q14(cx) ; ns = *qptr(cx,49200) ; nl = *qptr(cx,49208) ; tag = 0 - 1 ; if(*qptr(cx,49184) == 3 ) { q14(cx) ; tag = qtlookup(cx, ns , nl , 1 ) ; } else { ns = *qptr(cx,49152) ; nl = 0 ; } if((*qptr(cx,49576)!=0)&((*qptr(cx,49184)==7)|(tag<=0))&((*qptr(cx,49576)!=2)|(nl!=0)|(j!=15)|(*qptr(cx,49184)!=7))){q3(cx,10);return 0;} if((j==15)|(j==97)) { if(*qptr(cx,49184) == 7 ) { tag = q28(cx, ns,nl,j==97) ; d = 100 + tag ; } else { if(tag == 0 ) { tag = q23(cx, ns,nl,j==97) ; d = 100 + tag ; } else { if(*qptr(cx,tag + 24) != (4+(j==97)*3) ) { q3(cx, 10 ) ; return 0 ; } d = 100 + *qptr(cx,tag + 32) ; } } } else { if(*qptr(cx,49184) == 7 ) { q31(cx, ns , nl ) ; d = 15 ; } else { if(tag == 0 ) { q3(cx, 10 ) ; return 0 ; } if(*qptr(cx,tag + 24) != 5 ) { q3(cx, 10 ) ; return 0 ; } d = 15 ; } } seen = 1 ; } else { if(( j == 3 ) & ( seen == 0 ) & ( d == 0 ) ) { d = q20(cx, *qptr(cx,49200) , *qptr(cx,49208) ) ; if(d <= 0 ) { q3(cx, 10 ) ; return 0 ; } seen = 1 ; q14(cx) ; } else { j = 0 ; } } } } } } } } if(j == 0 ) { if(( seen == 0 ) | ( 2 < longs ) | ( ( shorts != 0 ) & ( longs != 0 ) ) ) { q3(cx, 10 ) ; return 0 ; } if(d == 0 ) { if(( plain == 18 ) | ( plain == 61 ) | ( plain == 19 ) ) { if(( shorts != 0 ) | ( longs != 0 ) | ( ( plain != 19 ) & ( sign != 0 ) ) ) { q3(cx, 10 ) ; return 0 ; } if(plain == 18 ) { d = 3 ; } if(plain == 61 ) { d = 5 ; } if(plain == 19 ) { d = 2 ; if(sign != 0 ) { d = 5 + sign ; } } } else { d = 1 ; if(sign == 2 ) { d = 10 ; } if(shorts == 1 ) { d = 8 + ( sign == 2 ) ; } if(longs != 0 ) { d = 9 + longs * 2 + ( sign == 2 ) ; } } } else { if(( sign != 0 ) | ( shorts != 0 ) | ( longs != 0 ) | ( plain != 0 ) ) { q3(cx, 10 ) ; return 0 ; } } *qptr(cx,49544)=storage|inl;return qtwith(cx,d,qual);}}}
return 0;}
int qtdeclarator(int **cx, int base ) { int qual = 0 ; while(( *qptr(cx,49184) == 11 ) & ( *qptr(cx,49176) == 0 ) ) { q14(cx) ; base = q17(cx, base ) ; qual = 0 ; while(( *qptr(cx,49184) == 62 ) | ( *qptr(cx,49184) == 63 ) ) { qual = qual | ( 1 << ( *qptr(cx,49184) - 62 ) ) ; q14(cx) ; } base = qtwith(cx, base , qual ) ; } return base ; }

int qtlocal(int **cx,int isalias){
int base=0;int d=0;int ns=0;int nl=0;int slot=0;int type=0;int out=0;int count=0;int storage=0;
if(isalias==1){q14(cx);}base=qtspec(cx,1);
storage=(*qptr(cx,49544));if((isalias==1)&(storage!=0)){q3(cx,10);return 0;}
if((*qptr(cx,49184))==9){if((storage&256)!=0){q3(cx,10);return 0;}q14(cx);return 0;}
while((*qptr(cx,49176))==0){
out=qtalloc(cx,16);if(out==0){return 0;}d=qadecl(cx,base,0,out);ns=(*qptr(cx,out));nl=(*qptr(cx,out+8));
if((*qptr(cx,49176))!=0){return 0;}
if(isalias==1){q21(cx,ns,nl,d);}
else{if((*qptr(cx,49184))==5){q53(cx,d,(ns<<8)|nl,storage);}
else{
if((storage&256)!=0){q3(cx,10);return 0;}
if((storage==64)|(storage==65)){qgdecl(cx,(ns<<8)|nl,d,storage);}else{
if((qaarray(cx,d)==1)&(qacount(cx,d)==0)){count=qainfer(cx,qaelem(cx,d));d=qamake(cx,qaelem(cx,d),count);if((*qptr(cx,49176))!=0){return 0;}}
slot=q43(cx,(ns<<8)|nl,d|(1<<32));if((*qptr(cx,49176))!=0){return 0;}
if((100<=qtbare(cx,d))&(qtbare(cx,d)<4196)){if(2<=(*qptr(cx,68480))){qsgdecl(cx,slot,qtbare(cx,d)|(1<<32));}else{if((*qptr(cx,49184))==20){q3(cx,9);return 0;}}}
else{if((*qptr(cx,49184))==20){q14(cx);type=q47(cx,1);if(q42(cx,d,type)==0){q3(cx,9);return 0;}q46(cx,slot,d);}}
}}}
if((*qptr(cx,49176))!=0){return 0;}
if((*qptr(cx,49184))==9){q14(cx);return 0;}if((*qptr(cx,49184))!=10){q3(cx,10);return 0;}q14(cx);
}return 0;}

int q5(int n){
int b6=0;
if((65<=n)&(n<=90)){
b6=1;}
if((97<=n)&(n<=122)){
b6=1;}
if(n==95){
b6=1;}
return b6;}
int q6(int n){
int b6=q5(n);
if((48<=n)&(n<=57)){
b6=1;}
return b6;}

int qtdepth(int **cx, int d ) { int n = 0 ; while(q18(cx, d ) == 1 ) { n = n + 1 ; if(63 < n ) { q3(cx, 16 ) ; return 0 ; } d = q19(cx, d ) ; } return n ; } int qttag(int **cx, int d ) { int n = 0 ; while(q18(cx, d ) == 1 ) { n = n + 1 ; if(63 < n ) { q3(cx, 16 ) ; return 0 ; } d = q19(cx, d ) ; } d=qtbare(cx,d);if(d==15){return 1;}return d; } int qtquals(int **cx, int d , int part ) { int n = 0 ; int result = 0 ; int q = 0 ; while(n < 64 ) { q = qtqual(cx, d ) ; if(( n >> 5 ) == part ) { result = result | ( q << ( ( n & 31 ) * 2 ) ) ; } if(q18(cx, d ) == 0 ) { return result ; } d = q19(cx, d ) ; n = n + 1 ; } q3(cx, 16 ) ; return 0 ; } int qtref(int **cx,int d){
int tag = qttag(cx,d) ;
 int depth = qtdepth(cx,d) ;
 int rec = 0 ;
 int name = 0 ;
 int len = 0 ;
 int i = 0 ;
 int j = 0 ;
 int byte = 0 ;
 int payload = 0 ;
 if(( 100 <= tag ) & ( tag < 4196 )) { q55(cx,4) ;
 q55(cx,depth) ;
 qaname(cx,tag) ;
 } else { q55(cx,tag) ;
 q55(cx,depth) ;
 while(i < 8) { q55(cx,0) ;
 i = i + 1 ;
 } } q55(cx,qtquals(cx,d,0)) ;
 q55(cx,qtquals(cx,d,1)) ;
 return 0 ;
 }
int qsgwire(int **cx, int d ) { int tag = qttag(cx, d ) ; if(( 100 <= tag ) & ( tag < 4196 ) ) { tag = 4 ; } return qtdepth(cx, d ) * 1000 + tag ; }
int qtregconvert(int **cx, int reg , int d ) {
if((reg!=4)&(qtbare(cx,d)==5)){
q35(cx,q32(21,0,reg,0));q35(cx,q32(22,reg,0,0));q35(cx,(48<<26)|2);q35(cx,q32(22,reg,0,1));return 0;}
 if(( qtint(cx, d ) == 0 ) | ( qtbits(cx, d ) == 64 ) ) { return 0 ; } if(reg != 4 ) { q35(cx, q33(10 , 11 , 4 , 0 ) ) ; q35(cx, q33(10 , 4 , reg , 0 ) ) ; } qtconvert(cx, d ) ; if(reg != 4 ) { q35(cx, q33(10 , reg , 4 , 0 ) ) ; q35(cx, q33(10 , 4 , 11 , 0 ) ) ; } return 0 ; } int qtrawop(int **cx, int d , int write ) { int size = q24(cx, d ) ; if(size == 1 ) { return 36 + write ; } if(size == 2 ) { return 23 + write * 8 ; } return 32 + write ; }
int qtconstconvert(int **cx, int value , int d ) { int bits = qtbits(cx, d ) ; if(qtbare(cx,d)==5){return value!=0;} if(bits < 64 ) { value = value & ( ( 1 << bits ) - 1 ) ; if(( qtunsigned(cx, d ) == 0 ) & ( ( value >> ( bits - 1 ) ) != 0 ) ) { value = value | ( ( 0 - 1 ) << bits ) ; } } return value ; }

int qtconstbinary(int **cx, int op , int a , int b ) { int d = qtcommon(cx, a , b ) ; if(( op == 31 ) | ( op == 32 ) ) { d = qtpromote(cx, a ) ; } return qtfold(cx, op | ( d << 8 ) , *qptr(cx,49560) , *qptr(cx,49568) ) ; }

int q17(int **cx, int d ) { if(( 65535 << 16 ) <= d ) { q3(cx, 16 ) ; return 0 ; } return d + 65536 ; }
int q18(int **cx, int d ) { d = qtbare(cx, d ) ; if(( ( 1 << 28 ) < d ) & ( d < ( ( 1 << 28 ) + 65536 ) ) ) { return 0 ; } return 65536 <= d ; }
int q19(int **cx, int d ) { return qtbare(cx, d ) - 65536 ; }

int qcfword(int **cx,  int token ) { if( token == 76 ) { return 21 ; } if( token == 77 ) { return 22 ; } if( token == 78 ) { return 11 ; } if( token == 79 ) { return 51 ; } if( token == 80 ) { return 52 ; } if( token == 81 ) { return 31 ; } if( token == 82 ) { return 32 ; } if( token == 83 ) { return 12 ; } if( token == 84 ) { return 75 ; } if( token == 85 ) { return 33 ; } return 0 ; }
int qcfcharge(int **cx,  int kind ) { int at = 69664 + kind * 8 ; int cap = (*qptr(cx,69600 + kind * 8)) ; if( ( cap <= 0 ) | ( (*qptr(cx,at)) >= cap ) ) { q3(cx ,  34 ) ; return 0 ; } (*qptr(cx,at)) = (*qptr(cx,at)) + 1 ; if( kind < 2 ) { if( (*qptr(cx,69736 + kind * 8)) < (*qptr(cx,at)) ) { (*qptr(cx,69736 + kind * 8)) = (*qptr(cx,at)) ; } } return 1 ; }
int qcfbranch(int **cx,  int cond ) { int at = (*qptr(cx,49224)) ; if( qcfcharge(cx ,  3 ) == 0 ) { return at ; } q35(cx ,  ( 48 << 26 ) | ( cond << 22 ) ) ; return at ; }
int qcfpatch(int **cx,int at,int target){
int delta=target-at;int insn=0;int end=*qptr(cx,49224);
if(*qptr(cx,49176)!=0){return 0;}
if((at<112)|(end<116)|((at&3)!=0)|(end-4<at)|(*qptr(cx,68456)<end)|(*qptr(cx,68472)<end)|(target<112)|(end<target)|((delta&3)!=0)|((0-(1<<23))>delta)|((1<<23)-4<delta)){q3(cx,35);return 0;}
insn=qiget(cx,at);insn=(insn&((63<<26)|(15<<22)))|((delta>>2)&((1<<22)-1));
return qipatch(cx,at,insn);
}
int qcfjump(int **cx,  int target ) { int at = qcfbranch(cx ,  15 ) ; return qcfpatch(cx ,  at , target ) ; }
int qcfsave(int **cx,  int d ) { int slot = 0 ; if( ( 100 <= qtbare(cx ,  d ) ) & ( qtbare(cx ,  d ) < 4196 ) ) { d = q17(cx ,  3 ) ; } if( 2 <= (*qptr(cx,68480)) ) { slot = q60(cx ,  d , 1 ) ; q61(cx,( 4 )|(( slot )<<8), d ) ; return slot ; } (*qptr(cx,49296)) = (*qptr(cx,49296)) + 8 ; if( qsglimit(cx ,  1 ) < (*qptr(cx,49296)) ) { q3(cx ,  13 ) ; return 0 ; } slot = 0 - (*qptr(cx,49296)) ; q35(cx ,  q32( 33 , 4 , 13 , slot ) ) ; return slot ; }
int qcfload(int **cx,  int reg , int d , int slot ) { if( ( 100 <= qtbare(cx ,  d ) ) & ( qtbare(cx ,  d ) < 4196 ) ) { d = q17(cx ,  3 ) ; } if( 2 <= (*qptr(cx,68480)) ) { q62(cx,( reg )|(( slot )<<8), d ) ; return 0 ; } q35(cx ,  q32( 32 , reg , 13 , slot ) ) ; return 0 ; }
int qcfstore(int **cx,  int d , int slot ) { qtconvert(cx ,  d ) ; qcfload(cx ,  6 , q17(cx ,  d ) , slot ) ; if( 2 <= (*qptr(cx,68480)) ) { if( q18(cx ,  d ) == 1 ) { q35(cx ,  q32( 41 , 4 , 6 , 0 ) ) ; } else { q35(cx ,  q33( 43 , 4 , 6 , 0 ) + qtwidth(cx ,  d ) ) ; } } else { q35(cx ,  q32( qtrawop(cx ,  d , 1 ) , 4 , 6 , 0 ) ) ; } return qtbare(cx ,  d ) ; }
int qcfcalc(int **cx,  int op , int left , int right ) { int size = 0 ; int checked = 0 ; if( q18(cx ,  left ) == 1 ) { if( ( ( op != 21 ) & ( op != 22 ) ) | ( qtint(cx ,  right ) == 0 ) ) { q3(cx ,  9 ) ; return 0 ; } size = q24(cx ,  q19(cx ,  left ) ) ; if( size <= 0 ) { q3(cx ,  9 ) ; return 0 ; } q35(cx ,  q33( 10 , 12 , 4 , 0 ) ) ; if( qtunsigned(cx ,  right ) == 1 ) { q35(cx ,  q32( 21 , 0 , 12 , 0 ) ) ; checked = qcfbranch(cx ,  3 ) ; q35(cx ,  q32( 22 , 0 , 0 , 0 ) ) ; q35(cx ,  q33( 39 , 4 , 0 , 12 ) ) ; qcfpatch(cx ,  checked , (*qptr(cx,49224)) ) ; } if( op == 22 ) { q35(cx ,  q32( 22 , 4 , 0 , 0 ) ) ; q35(cx ,  q33( 25 , 12 , 4 , 12 ) ) ; } qsgscale(cx ,  size ) ; return qtbare(cx ,  left ) ; } q35(cx ,  q33( 10 , 5 , 6 , 0 ) ) ; return qtarith(cx ,  op , left , right ) ; }
int qcfupdate(int **cx,int packed,int op,int post){
int d=packed&((1<<32)-1);int dst=0;int old=0;int value=0;
if(((((packed>>33)&1))!=1)|((qtqual(cx,d)&1)!=0)|((qtint(cx,d)==0)&(q18(cx,d)==0))){q3(cx,9);return 0;}
qcfaccess(cx,((packed>>48)&65535),1);dst=qcfsave(cx,q17(cx,d));if((packed&(1<<47))!=0){q37(cx,1);d=qbfapply(cx,packed,dst,op,1|(post<<32));*qptr(cx,49552)=0;*qptr(cx,49368)=0;return d;}qvalue(cx,packed);old=qcfsave(cx,d);
q37(cx,1);qcfload(cx,6,d,old);qcfcalc(cx,op,d,1);
if(post==1){value=qcfsave(cx,d);qcfload(cx,4,d,old);old=qcfsave(cx,d);qcfload(cx,4,d,value);}

qcfstore(cx,d,dst);if(post==1){qcfload(cx,4,d,old);}*qptr(cx,49552)=0;*qptr(cx,49368)=0;return qtbare(cx,d);
}
int qcfcommon(int **cx,  int left , int right ) { int a = left & ( ( 1 << 32 ) - 1 ) ; int b = right & ( ( 1 << 32 ) - 1 ) ; int aq = 0 ; int bq = 0 ; int base = 0 ; if( ( qtint(cx ,  a ) == 1 ) & ( qtint(cx ,  b ) == 1 ) ) { return qtcommon(cx ,  a , b ) ; } if( ( q18(cx ,  a ) == 1 ) & ( ( right >> 32 ) & 1 ) ) { return a ; } if( ( q18(cx ,  b ) == 1 ) & ( ( left >> 32 ) & 1 ) ) { return b ; } if( ( q18(cx ,  a ) == 1 ) & ( q18(cx ,  b ) == 1 ) ) {
if((qctype(cx,a)!=0)|(qctype(cx,b)!=0)){if(qacompat(cx,a,b)==0){q3(cx,9);return 0;}return a;}
aq = q19(cx ,  a ) ; bq = q19(cx ,  b ) ; base = qtbare(cx ,  aq ) ; if( ( base != qtbare(cx ,  bq ) ) & ( base != 3 ) & ( qtbare(cx ,  bq ) != 3 ) ) { q3(cx ,  9 ) ; return 0 ; } if( qtbare(cx ,  bq ) == 3 ) { base = 3 ; } return q17(cx ,  qtwith(cx ,  base , qtqual(cx ,  aq ) | qtqual(cx ,  bq ) ) ) ; } if( ( qtbare(cx ,  a ) == qtbare(cx ,  b ) ) & ( ( qtbare(cx ,  a ) == 3 ) | ( ( 100 <= qtbare(cx ,  a ) ) & ( qtbare(cx ,  a ) < 4196 ) ) ) ) { return qtbare(cx ,  a ) ; } q3(cx ,  9 ) ; return 0 ; }
int qcfsnapshot(int **cx,  int d ) { int source = 0 ; int destination = 0 ; int slot = 0 ; if( ( 100 <= qtbare(cx ,  d ) ) & ( qtbare(cx ,  d ) < 4196 ) ) { source = qcfsave(cx ,  q17(cx ,  3 ) ) ; slot = q60(cx ,  d , 1 ) ; q35(cx ,  q32( 45 , 4 , 0 , slot ) ) ; destination = qcfsave(cx ,  q17(cx ,  3 ) ) ; qsgcopy(cx ,  destination , d | ( 1 << 32 ) , source ) ; qcfload(cx ,  4 , q17(cx ,  3 ) , destination ) ; } return qcfsave(cx ,  d ) ; }
int qcfconditional(int **cx,  int packed ) { int a = 0 ; int b = 0 ; int sa = 0 ; int sb = 0 ; int z = 0 ; int aj = 0 ; int bj = 0 ; int end = 0 ; int type = 0 ; int inactive = (*qptr(cx,49488)) ; int known = (*qptr(cx,49552)) ; int value = (*qptr(cx,49560)) ; int ak = 0 ; int av = 0 ; int bk = 0 ; int bv = 0 ; int effects = 0 ; int trueeffects = 0 ; qbooltruth(cx ,  qvalue(cx ,  packed ) ) ; q35(cx ,  q32( 21 , 0 , 4 , 0 ) ) ; z = qcfbranch(cx ,  0 ) ; effects = (*qptr(cx,69752)) ; (*qptr(cx,69752)) = 0 ; q14(cx) ; if( ( known == 1 ) & ( value == 0 ) ) { (*qptr(cx,49488)) = 1 ; } a = q47(cx ,  0 ) ; a = a | ( ( (*qptr(cx,49368)) ) << 32 ) ; ak = (*qptr(cx,49552)) ; av = (*qptr(cx,49560)) ; if( ( a & ( ( 1 << 32 ) - 1 ) ) != 3 ) { sa = qcfsnapshot(cx ,  a & ( ( 1 << 32 ) - 1 ) ) ; } aj = qcfbranch(cx ,  15 ) ; trueeffects = (*qptr(cx,69752)) ; (*qptr(cx,69752)) = 0 ; if( (*qptr(cx,49184)) != 89 ) { q3(cx ,  4 ) ; return 0 ; } q14(cx) ; qcfpatch(cx ,  z , (*qptr(cx,49224)) ) ; (*qptr(cx,49488)) = inactive ; if( ( known == 1 ) & ( value != 0 ) ) { (*qptr(cx,49488)) = 1 ; } b = qcfparse(cx ,  2 ) ; b = qvalue(cx ,  b ) | ( b & ( 1 << 32 ) ) ; bk = (*qptr(cx,49552)) ; bv = (*qptr(cx,49560)) ; if( ( b & ( ( 1 << 32 ) - 1 ) ) != 3 ) { sb = qcfsnapshot(cx ,  b & ( ( 1 << 32 ) - 1 ) ) ; } bj = qcfbranch(cx ,  15 ) ; (*qptr(cx,49488)) = inactive ; qcfmerge(cx ,  trueeffects , 0 ) ; qcfmerge(cx ,  effects , 0 ) ; type = qcfcommon(cx ,  a , b ) ; qcfpatch(cx ,  aj , (*qptr(cx,49224)) ) ; if( type != 3 ) { qcfload(cx ,  4 , a & ( ( 1 << 32 ) - 1 ) , sa ) ; qtconvert(cx ,  type ) ; if( ( q18(cx ,  type ) == 1 ) & ( q18(cx ,  a & ( ( 1 << 32 ) - 1 ) ) == 0 ) ) { q35(cx ,  q32( 22 , 5 , 0 , 0 ) ) ; } } end = qcfbranch(cx ,  15 ) ; qcfpatch(cx ,  bj , (*qptr(cx,49224)) ) ; if( type != 3 ) { qcfload(cx ,  4 , b & ( ( 1 << 32 ) - 1 ) , sb ) ; qtconvert(cx ,  type ) ; if( ( q18(cx ,  type ) == 1 ) & ( q18(cx ,  b & ( ( 1 << 32 ) - 1 ) ) == 0 ) ) { q35(cx ,  q32( 22 , 5 , 0 , 0 ) ) ; } } qcfpatch(cx ,  end , (*qptr(cx,49224)) ) ; (*qptr(cx,49552)) = known & ak & bk ; (*qptr(cx,49560)) = bv ; if( value != 0 ) { (*qptr(cx,49560)) = av ; } (*qptr(cx,49368)) = ( (*qptr(cx,49552)) == 1 ) & ( (*qptr(cx,49560)) == 0 ) & ( qtint(cx ,  type ) == 1 ) ; return type | ( ( (*qptr(cx,49368)) ) << 32 ) ; }
int qcfexpr(int **cx,int floor){
int packed=qcfbinary(cx,257);int d=0;int dst=0;int old=0;int right=0;int op=0;int type=0;int temp=0;int effects=0;int identity=0;
if(*qptr(cx,49176)!=0){return 0;}
if((*qptr(cx,49184)==88)&(floor<=2)){packed=qcfconditional(cx,packed);}
if((floor<=1)&((*qptr(cx,49184)==20)|((76<=*qptr(cx,49184))&(*qptr(cx,49184)<=85)))){
op=*qptr(cx,49184);identity=((packed>>48)&65535);d=packed&((1<<32)-1);
if(((((packed>>33)&1))!=1)|((qtqual(cx,d)&1)!=0)){q3(cx,9);return 0;}
dst=qcfsave(cx,q17(cx,d));
if((op!=20)&((packed&(1<<47))==0)){if((qtint(cx,d)==0)&(q18(cx,d)==0)){q3(cx,9);return 0;}qvalue(cx,packed);old=qcfsave(cx,d);}
effects=*qptr(cx,69752);*qptr(cx,69752)=0;q14(cx);right=q47(cx,1);
if(qcfwritten(cx,identity)==1){q3(cx,37);return 0;}qcfmerge(cx,effects,1);qcfaccess(cx,identity,1);
if((packed&(1<<47))!=0){if(op==20){if(q42(cx,d,right)==0){q3(cx,9);return 0;}}else{if(qtint(cx,right)==0){q3(cx,9);return 0;}}if(op!=20){d=qbfapply(cx,packed,dst,qcfword(cx,op),right);}else{d=qbfstore(cx,packed,dst);}}else{if(op==20){
if(q42(cx,d,right)==0){q3(cx,9);return 0;}
if((100<=qtbare(cx,d))&(qtbare(cx,d)<4196)){
temp=qcfsave(cx,right);qsgcopy(cx,dst,qtbare(cx,d)|(1<<32),temp);qcfload(cx,4,q17(cx,d),dst);
}else{qcfstore(cx,d,dst);}
}else{qcfload(cx,6,d,old);type=qcfcalc(cx,qcfword(cx,op),d,right);if(q42(cx,d,type)==0){q3(cx,9);return 0;}qcfstore(cx,d,dst);}
}packed=qtbare(cx,d);*qptr(cx,49552)=0;*qptr(cx,49368)=0;
}
while((floor==0)&(*qptr(cx,49184)==10)&(*qptr(cx,49176)==0)){qvalue(cx,packed);effects=*qptr(cx,69752);*qptr(cx,69752)=0;q14(cx);packed=qcfparse(cx,1);packed=qvalue(cx,packed);qcfmerge(cx,effects,0);*qptr(cx,49552)=0;*qptr(cx,49368)=0;}
return packed;
}
int qcfparse(int **cx,  int floor ) { int result = 0 ; if( qcfcharge(cx ,  1 ) == 0 ) { return 0 ; } result = qcfexpr(cx ,  floor ) ; (*qptr(cx,69672)) = (*qptr(cx,69672)) - 1 ; return result ; }
int q47(int **cx,  int bu ) { int result = 0 ; int floor = bu & 255 ; if( (*qptr(cx,69672)) == 0 ) { (*qptr(cx,69752)) = 0 ; } if( qcfcharge(cx ,  1 ) == 0 ) { return 0 ; } if( floor <= 1 ) { result = qcfexpr(cx ,  floor ) ; if( ( bu & 256 ) == 0 ) { result = qvalue(cx ,  result ) ; } } else { result = qcfbinary(cx ,  bu ) ; } (*qptr(cx,69672)) = (*qptr(cx,69672)) - 1 ; return result ; }
int qcflink(int **cx,  int head ) { int at = qtalloc(cx ,  24 ) ; if( at == 0 ) { return head ; } (*qptr(cx,at)) = head ; (*qptr(cx,at + 16)) = (*qptr(cx,69720)) ; (*qptr(cx,at + 8)) = qcfbranch(cx ,  15 ) ; return at ; }
int qcffinish(int **cx,  int head , int target , int scope ) { int skip = 0 ; if( head == 0 ) { return 0 ; } skip = qcfbranch(cx ,  15 ) ; while( ( head != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { qcfpatch(cx ,  (*qptr(cx,head + 8)) , (*qptr(cx,49224)) ) ; qcfleave(cx ,  (*qptr(cx,head + 16)) , scope , 5 ) ; qcfjump(cx ,  target ) ; head = (*qptr(cx,head)) ; } qcfpatch(cx ,  skip , (*qptr(cx,49224)) ) ; return 0 ; }
int qcfexpect(int **cx,  int token ) { if( (*qptr(cx,49184)) != token ) { q3(cx ,  4 ) ; return 0 ; } q14(cx) ; return 1 ; }
int qcfcondition(int **cx) { int type = q47(cx ,  0 ) ; return qbooltruth(cx ,  type ) ; }
int qcfcontrol(int **cx,  int kind ) { int at = qtalloc(cx ,  80 ) ; if( at == 0 ) { return 0 ; } (*qptr(cx,at)) = (*qptr(cx,69704)) ; (*qptr(cx,at + 8)) = kind ; (*qptr(cx,at + 32)) = (*qptr(cx,49520)) ; (*qptr(cx,at + 64)) = 0 - 1 ; (*qptr(cx,at + 56)) = (*qptr(cx,69720)) ; (*qptr(cx,69704)) = at ; return at ; }
int qcfbreak(int **cx,  int token ) { int at = (*qptr(cx,69704)) ; int skip = 1 ; if( token == 94 ) { while( ( at != 0 ) & ( skip == 1 ) ) { if( (*qptr(cx,at + 8)) == 92 ) { at = (*qptr(cx,at)) ; } else { skip = 0 ; } } } if( at == 0 ) { q3(cx ,  36 ) ; return 0 ; } q14(cx) ; qcfexpect(cx ,  9 ) ; if( token == 93 ) { (*qptr(cx,at + 16)) = qcflink(cx ,  (*qptr(cx,at + 16)) ) ; } else { (*qptr(cx,at + 24)) = qcflink(cx ,  (*qptr(cx,at + 24)) ) ; } return 0 ; }
int qcfloop(int **cx,  int kind ) { int scope = (*qptr(cx,49520)) ; int at = 0 ; int test = 0 ; int step = 0 ; int body = 0 ; int stop = 0 ; int skip = 0 ; int exit = 0 ; (*qptr(cx,49528)) = (*qptr(cx,49528)) + 1 ; (*qptr(cx,68520)) = (*qptr(cx,68520)) + 1 ; if( qcfblock(cx ,  1 ) == 0 ) { return 0 ; } q14(cx) ; if( kind == 90 ) { qcfexpect(cx ,  5 ) ; if( qtstart(cx) == 1 ) { qtlocal(cx ,  0 ) ; } else { if( (*qptr(cx,49184)) != 9 ) { q47(cx ,  0 ) ; } qcfexpect(cx ,  9 ) ; } } else { if( kind == 26 ) { qcfexpect(cx ,  5 ) ; } } at = qcfcontrol(cx ,  kind ) ; if( at == 0 ) { return 0 ; } if( kind != 91 ) { test = (*qptr(cx,49224)) ; if( ( kind == 26 ) | ( (*qptr(cx,49184)) != 9 ) ) { qcfcondition(cx) ; q35(cx ,  q32( 21 , 0 , 4 , 0 ) ) ; stop = qcfbranch(cx ,  0 ) ; } if( kind == 90 ) { qcfexpect(cx ,  9 ) ; skip = qcfbranch(cx ,  15 ) ; step = (*qptr(cx,49224)) ; if( (*qptr(cx,49184)) != 6 ) { q47(cx ,  0 ) ; } qcfexpect(cx ,  6 ) ; qcfjump(cx ,  test ) ; qcfpatch(cx ,  skip , (*qptr(cx,49224)) ) ; } else { qcfexpect(cx ,  6 ) ; step = test ; } body = (*qptr(cx,49224)) ; q50(cx,0) ; qcffinish(cx ,  (*qptr(cx,at + 24)) , step , (*qptr(cx,at + 56)) ) ; qcfjump(cx ,  step ) ; } else { body = (*qptr(cx,49224)) ; q50(cx,0) ; qcfexpect(cx ,  26 ) ; qcfexpect(cx ,  5 ) ; test = (*qptr(cx,49224)) ; qcffinish(cx ,  (*qptr(cx,at + 24)) , test , (*qptr(cx,at + 56)) ) ; qcfcondition(cx) ; qcfexpect(cx ,  6 ) ; qcfexpect(cx ,  9 ) ; q35(cx ,  q32( 21 , 0 , 4 , 0 ) ) ; skip = qcfbranch(cx ,  1 ) ; qcfpatch(cx ,  skip , body ) ; } exit = qcfbranch(cx ,  15 ) ; qcffinish(cx ,  (*qptr(cx,at + 16)) , exit , (*qptr(cx,at + 56)) ) ; qcfpatch(cx ,  exit , (*qptr(cx,49224)) ) ; if( stop != 0 ) { qcfpatch(cx ,  stop , (*qptr(cx,49224)) ) ; } (*qptr(cx,69704)) = (*qptr(cx,at)) ; qcfleave(cx ,  (*qptr(cx,69720)) , ( (*qptr(cx,(*qptr(cx,69720)))) ) , 5 ) ; (*qptr(cx,69720)) = ( (*qptr(cx,(*qptr(cx,69720)))) ) ; (*qptr(cx,49520)) = scope ; (*qptr(cx,49528)) = (*qptr(cx,49528)) - 1 ; (*qptr(cx,68520)) = (*qptr(cx,68520)) - 1 ;
return (kind==90)&(stop==0)&(*qptr(cx,at+16)==0);
}
int qcfswitch(int **cx) { int at = 0 ; int value = 0 ; int slot = 0 ; int skip = 0 ; int end = 0 ; int label = 0 ; int jump = 0 ; int depth = 0 ; int returned = 0 ; int parent = (*qptr(cx,69712)) ; q14(cx) ; qcfexpect(cx ,  5 ) ; value = q47(cx ,  0 ) ; if( qtint(cx ,  value ) == 0 ) { q3(cx ,  9 ) ; return 0 ; } value = qtpromote(cx ,  value ) ; slot = qcfsave(cx ,  value ) ; qcfexpect(cx ,  6 ) ; at = qcfcontrol(cx ,  92 ) ; if( at == 0 ) { return 0 ; } (*qptr(cx,at + 48)) = value ; (*qptr(cx,69712)) = at ; skip = qcfbranch(cx ,  15 ) ; returned = q50(cx,0) ; end = qcfbranch(cx ,  15 ) ; qcfpatch(cx ,  skip , (*qptr(cx,49224)) ) ; label = (*qptr(cx,at + 40)) ; while( ( label != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { q37(cx ,  (*qptr(cx,label + 8)) ) ; qcfload(cx ,  6 , value , slot ) ; q35(cx ,  q33( 9 , 0 , 6 , 4 ) ) ; jump = qcfbranch(cx ,  1 ) ; qcfleave(cx ,  (*qptr(cx,label + 24)) , (*qptr(cx,at + 56)) , 4 ) ; qcfjump(cx ,  (*qptr(cx,label + 16)) ) ; qcfpatch(cx ,  jump , (*qptr(cx,49224)) ) ; label = (*qptr(cx,label)) ; } if( 0 <= (*qptr(cx,at + 64)) ) { qcfleave(cx ,  (*qptr(cx,at + 72)) , (*qptr(cx,at + 56)) , 4 ) ; qcfjump(cx ,  (*qptr(cx,at + 64)) ) ; } jump = qcfbranch(cx ,  15 ) ; qcffinish(cx ,  (*qptr(cx,at + 16)) , jump , (*qptr(cx,at + 56)) ) ; qcfpatch(cx ,  jump , (*qptr(cx,49224)) ) ; qcfpatch(cx ,  end , (*qptr(cx,49224)) ) ; (*qptr(cx,69704)) = (*qptr(cx,at)) ; (*qptr(cx,69712)) = parent ; return 3*(returned==3); }
int qcfcase(int **cx,  int token,int compound) { int at = (*qptr(cx,69712)) ; int value = 0 ; int label = 0 ; int old = 0 ; if( at == 0 ) { q3(cx ,  36 ) ; return 0 ; } q14(cx) ; if( token == 95 ) { value = qtice(cx ,  1 ) ; value = qtconstconvert(cx ,  value , (*qptr(cx,at + 48)) ) ; old = (*qptr(cx,at + 40)) ; while( ( old != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { if( qcfcharge(cx ,  4 ) == 0 ) { return 0 ; } if( (*qptr(cx,old + 8)) == value ) { q3(cx ,  36 ) ; return 0 ; } old = (*qptr(cx,old)) ; } if( qcfcharge(cx ,  2 ) == 0 ) { return 0 ; } label = qtalloc(cx ,  32 ) ; if( label == 0 ) { return 0 ; } (*qptr(cx,label)) = (*qptr(cx,at + 40)) ; (*qptr(cx,label + 8)) = value ; (*qptr(cx,label + 16)) = (*qptr(cx,49224)) ; (*qptr(cx,label + 24)) = (*qptr(cx,69720)) ; (*qptr(cx,at + 40)) = label ; } else { if( 0 <= (*qptr(cx,at + 64)) ) { q3(cx ,  36 ) ; return 0 ; } (*qptr(cx,at + 64)) = (*qptr(cx,49224)) ; (*qptr(cx,at + 72)) = (*qptr(cx,69720)) ; } qcfexpect(cx ,  89 ) ; return q50(cx,compound) ; }
int qcfblock(int **cx,  int direct ) { int at = qtalloc(cx ,  24 ) ; if( at == 0 ) { return 0 ; } (*qptr(cx,at)) = (*qptr(cx,69720)) ; (*qptr(cx,at + 16)) = direct ; (*qptr(cx,69720)) = at ; return at ; }
int qcfdecl(int **cx,  int slot ) { int block = (*qptr(cx,69720)) ; int entry = 0 ; if( block == 0 ) { return 0 ; } entry = qtalloc(cx ,  16 ) ; if( entry == 0 ) { return 0 ; } (*qptr(cx,entry)) = (*qptr(cx,block + 8)) ; (*qptr(cx,entry + 8)) = slot ; (*qptr(cx,block + 8)) = entry ; if( (*qptr(cx,block + 16)) == 1 ) { qcfalive(cx ,  slot , 4 ) ; } return 0 ; }
int qcfleave(int **cx,  int block , int stop , int mode ) { int entry = 0 ; while( ( block != stop ) & ( block != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { entry = (*qptr(cx,block + 8)) ; while( ( entry != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { qcfalive(cx ,  (*qptr(cx,entry + 8)) , mode ) ; entry = (*qptr(cx,entry)) ; } block = (*qptr(cx,block)) ; } return 0 ; }
int qcfalive(int **cx,  int slot , int mode ) { if( 2 <= (*qptr(cx,68480)) ) { q35(cx ,  q32( 22 , 0 , 0 , 33 ) ) ; q35(cx ,  q32( 22 , 1 , 0 , mode ) ) ; q35(cx ,  q32( 22 , 2 , 0 , slot ) ) ; q35(cx ,  q32( 22 , 3 , 0 , 0 ) ) ; q35(cx ,  ( 57 <<26) ) ; } return 0 ; }
int qcfstatement(int **cx,int compound) { int j = (*qptr(cx,49184)) ; int scope = 0 ; int returned = 0 ; int type = 0 ; int stop = 0 ; int end = 0 ; int yes = 0 ; int no = 0 ; 
int labelled=0;int scan=1;
while((j==3)&(scan==1)&((*qptr(cx,49176))==0)){
 q4(cx);
 if(q1(cx)==58){
  if(qnamed(cx,0,0)==0){return 0;}
  q14(cx);qcfexpect(cx,89);j=(*qptr(cx,49184));labelled=1;
 }else{scan=0;}
}
if((*qptr(cx,49176))!=0){return 0;}
if(labelled==1){
 if((j==8)&(compound==1)){return 0;}
 if((compound==0)&((j==8)|(j==16)|(qtstart(cx)==1))){q3(cx,9);return 0;}
}
if(j==109){
 q14(cx);if((*qptr(cx,49184))!=3){q3(cx,9);return 0;}
 if(qnamed(cx,1,0)==0){return 0;}
 q14(cx);if((*qptr(cx,49184))!=9){q3(cx,9);return 0;}
 q14(cx);return 0;
}
if( j == 7 ) { scope = (*qptr(cx,49520)) ; (*qptr(cx,49528)) = (*qptr(cx,49528)) + 1 ; (*qptr(cx,68520)) = (*qptr(cx,68520)) + 1 ; if( qcfblock(cx ,  0 ) == 0 ) { return 0 ; } stop = qcfbranch(cx ,  15 ) ; yes = (*qptr(cx,49224)) ; q14(cx) ; while( ( (*qptr(cx,49184)) != 8 ) & ( (*qptr(cx,49184)) != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { returned = returned | q50(cx,1) ; } qcfexpect(cx ,  8 ) ; qcfleave(cx ,  (*qptr(cx,69720)) , ( (*qptr(cx,(*qptr(cx,69720)))) ) , 5 ) ; end = qcfbranch(cx ,  15 ) ; qcfpatch(cx ,  stop , (*qptr(cx,49224)) ) ; qcfleave(cx ,  (*qptr(cx,69720)) , ( (*qptr(cx,(*qptr(cx,69720)))) ) , 4 ) ; qcfjump(cx ,  yes ) ; qcfpatch(cx ,  end , (*qptr(cx,49224)) ) ; (*qptr(cx,69720)) = ( (*qptr(cx,(*qptr(cx,69720)))) ) ; (*qptr(cx,49520)) = scope ; (*qptr(cx,49528)) = (*qptr(cx,49528)) - 1 ; (*qptr(cx,68520)) = (*qptr(cx,68520)) - 1 ; return returned ; } if( ( j == 16 ) | ( qtstart(cx) == 1 ) ) { return qtlocal(cx ,  j == 16 ) ; } if( j == 9 ) { q14(cx) ; return 0 ; } if( j == 2 ) { q14(cx) ; if( (*qptr(cx,49344)) == 3 ) { if( (*qptr(cx,49184)) != 9 ) { q3(cx ,  9 ) ; return 0 ; } q35(cx ,  q32( 22 , 0 , 0 , 0 ) ) ; } else { type = q47(cx ,  0 ) ; if( q42(cx ,  (*qptr(cx,49344)) , type ) == 0 ) { q3(cx ,  9 ) ; return 0 ; } qtconvert(cx ,  (*qptr(cx,49344)) ) ; if( ( 2 <= (*qptr(cx,68480)) ) & ( q18(cx ,  (*qptr(cx,49344)) ) == 1 ) ) { q35(cx ,  q33( 38 , 0 , 4 , 0 ) ) ; } else { q35(cx ,  q33( 10 , 0 , 4 , 0 ) ) ; if(qtbare(cx,*qptr(cx,49344))==19){q35(cx,q33(10,1,5,0));} } } qcfexpect(cx ,  9 ) ; q49(cx ,  0 ) ; return 3 ; } if( j == 24 ) { q14(cx) ; qcfexpect(cx ,  5 ) ; qcfcondition(cx) ; qcfexpect(cx ,  6 ) ; q35(cx ,  q32( 21 , 0 , 4 , 0 ) ) ; stop = qcfbranch(cx ,  0 ) ; yes = q50(cx,0) ; if( (*qptr(cx,49184)) == 25 ) { end = qcfbranch(cx ,  15 ) ; qcfpatch(cx ,  stop , (*qptr(cx,49224)) ) ; q14(cx) ; no = q50(cx,0) ; qcfpatch(cx ,  end , (*qptr(cx,49224)) ) ; return yes & no ; } qcfpatch(cx ,  stop , (*qptr(cx,49224)) ) ; return 0 ; } if( ( j == 26 ) | ( j == 90 ) | ( j == 91 ) ) { return qcfloop(cx ,  j ) ; } if( j == 92 ) { return qcfswitch(cx) ; } if( ( j == 93 ) | ( j == 94 ) ) { return qcfbreak(cx ,  j ) ; } if( ( j == 95 ) | ( j == 96 ) ) { return qcfcase(cx,j,compound) ; } q47(cx ,  0 ) ; qcfexpect(cx ,  9 ) ; return 3*(j==111) ; }
int qtice(int **cx,  int floor ) { int a = 0 ; int type = 0 ; int b = 0 ; int c = 0 ; int left = 0 ; int right = 0 ; int inactive = 0 ; if( qcfcharge(cx ,  1 ) == 0 ) { return 0 ; } a = qcfice(cx ,  floor ) ; type = (*qptr(cx,49480)) ; if( ( floor == 1 ) & ( (*qptr(cx,49184)) == 88 ) ) { q14(cx) ; inactive = (*qptr(cx,49488)) ; if( a == 0 ) { (*qptr(cx,49488)) = 1 ; } b = qtice(cx ,  1 ) ; left = (*qptr(cx,49480)) ; qcfexpect(cx ,  89 ) ; (*qptr(cx,49488)) = inactive ; if( a != 0 ) { (*qptr(cx,49488)) = 1 ; } c = qtice(cx ,  1 ) ; right = (*qptr(cx,49480)) ; (*qptr(cx,49488)) = inactive ; type = qtcommon(cx ,  left , right ) ; if( a != 0 ) { a = qtconstconvert(cx ,  b , type ) ; } else { a = qtconstconvert(cx ,  c , type ) ; } } (*qptr(cx,49480)) = type ; (*qptr(cx,69672)) = (*qptr(cx,69672)) - 1 ; return a ; }
int qcfaccess(int **cx,  int identity , int write ) { int at = (*qptr(cx,69752)) ; int node = 0 ; if( ( identity == 0 ) | ( (*qptr(cx,49424)) != 0 ) | ( (*qptr(cx,49488)) != 0 ) ) { return 0 ; } while( at != 0 ) { if( qcfcharge(cx ,  4 ) == 0 ) { return 0 ; } if( (*qptr(cx,at + 8)) == identity ) { (*qptr(cx,at + 16)) = (*qptr(cx,at + 16)) | write ; return 0 ; } at = (*qptr(cx,at)) ; } node = qtalloc(cx ,  24 ) ; if( node == 0 ) { return 0 ; } (*qptr(cx,node)) = (*qptr(cx,69752)) ; (*qptr(cx,node + 8)) = identity ; (*qptr(cx,node + 16)) = write ; (*qptr(cx,69752)) = node ; return 0 ; }
int qcfmerge(int **cx,  int left , int check ) { int right = (*qptr(cx,69752)) ; int a = left ; int b = 0 ; if( check == 1 ) { while( ( a != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { b = right ; while( ( b != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { if( qcfcharge(cx ,  4 ) == 0 ) { return 0 ; } if( ( (*qptr(cx,a + 8)) == (*qptr(cx,b + 8)) ) & ( ( (*qptr(cx,a + 16)) | (*qptr(cx,b + 16)) ) != 0 ) ) { q3(cx ,  37 ) ; return 0 ; } b = (*qptr(cx,b)) ; } a = (*qptr(cx,a)) ; } } a = left ; while( ( a != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { qcfaccess(cx ,  (*qptr(cx,a + 8)) , (*qptr(cx,a + 16)) ) ; a = (*qptr(cx,a)) ; } return 0 ; }
int qcfwritten(int **cx,  int identity ) { int a = (*qptr(cx,69752)) ; if( identity == 0 ) { return 0 ; } while( a != 0 ) { if( qcfcharge(cx ,  4 ) == 0 ) { return 0 ; } if( ( (*qptr(cx,a + 8)) == identity ) & ( (*qptr(cx,a + 16)) != 0 ) ) { return 1 ; } a = (*qptr(cx,a)) ; } return 0 ; }

int qaarray(int **cx,int d){
d = qtbare(cx,d) ;
 if(( d < 100 ) | ( 4196 <= d )) { return 0 ;
 } return(*qptr(cx,qdir(cx,16) + ( d - 100 ) * 48 + 40) & ( 1 << 33 )) != 0 ;
 }

int qaelem(int **cx,int d){
if(qaarray(cx,d)==0){return 0;}
d = qtbare(cx,d) ;
 return *qptr(cx,qdir(cx,20) + ( *qptr(cx,qdir(cx,16) + ( d - 100 ) * 48 + 16) ) * 40 + 16) ;
 }

int qacount(int **cx,int d){
if(qaarray(cx,d)==0){return 0;}
d = qtbare(cx,d) ;
 return *qptr(cx,qdir(cx,20) + ( *qptr(cx,qdir(cx,16) + ( d - 100 ) * 48 + 16) ) * 40 + 32) & ((1<<30)-1) ;
 }

int qamake(int **cx,int d,int count){
int i = 0 ;
 int rec = 0 ;
 int field = 0 ;
 int size = q24(cx,d) ;
 int depth = 1 ;
 int base = qtbare(cx,d) ;
 if(( count < 0 ) | ( qsglimit(cx,2) < count ) | ( size <= 0 )) { q3(cx,13);return 0;}
 if(qsglimit(cx,0)/size<count){q3(cx,13);return 0;} if(( 100 <= base ) & ( base < 4196 )) { depth = 1 + ( ( *qptr(cx,qdir(cx,16) + ( base - 100 ) * 48 + 40) >> 16 ) & 65535 ) ;
 } if(qsglimit(cx,4) < depth) { q3(cx,13) ;
 return 0 ;
 } while(i < *qptr(cx,49272)) { rec = qdir(cx,16) + i * 48 ;
 if(( *qptr(cx,rec + 40) & ( 1 << 33 ) ) != 0) { field = qdir(cx,20) + *qptr(cx,rec + 16) * 40 ;
 if(( *qptr(cx,field + 16) == d ) & ( ( *qptr(cx,field + 32) & ((1<<30)-1) ) == count )) { return i + 100 ;
 } } i = i + 1 ;
 } if(qdir(cx,17)<=i){qtabneed(cx,4,i+1);return 0;}
 if(qdir(cx,21)<=*qptr(cx,49280)){qtabneed(cx,5,*qptr(cx,49280)+1);return 0;} rec = qdir(cx,16) + i * 48 ;
 field = qdir(cx,20) + *qptr(cx,49280) * 40 ;
 *qptr(cx,rec) = 0 ;
 *qptr(cx,rec + 8) = 0 ;
 *qptr(cx,rec + 16) = *qptr(cx,49280) ;
 *qptr(cx,rec + 24) = 1 ;
 *qptr(cx,rec + 32) = size * count ;
 *qptr(cx,rec + 40) = q25(cx,d) | ( depth << 16 ) | ( 1 << 33 ) ;
 *qptr(cx,field) = 0 ;
 *qptr(cx,field + 8) = 0 ;
 *qptr(cx,field + 16) = d ;
 *qptr(cx,field + 24) = 0 ;
 *qptr(cx,field + 32) = count + (1<<30) ;
 *qptr(cx,49272) = i + 1 ;
 *qptr(cx,49280) = *qptr(cx,49280) + 1 ;
 return i + 100 ;
 }

int qarehome(int **cx,int rec){
int count = *qptr(cx,rec + 24) ;
 int old = *qptr(cx,rec + 16) ;
 int start = *qptr(cx,49280) ;
 int i = 0 ;
 int j = 0 ;
 if(old + count == start) { return 0 ;
 } if(qdir(cx,21) - start < count) { qtabneed(cx,5,start+count);
 return 0 ;
 } while(i < count) { j = 0 ;
 while(j < 40) { *qptr(cx,qdir(cx,20) + ( start + i ) * 40 + j) = *qptr(cx,qdir(cx,20) + ( old + i ) * 40 + j) ;
 j = j + 8 ;
 } i = i + 1 ;
 } *qptr(cx,rec + 16) = start ;
 *qptr(cx,49280) = start + count ;
 return 0 ;
 }

int qachain(int **cx, int mode , int out ) { int opened=0; int params = 0 ; int total = 0 ; int vararg = 0 ; int oldparams = 0 ; int oldvar = 0 ; int pointers = 0 ; int head = 0 ; int tail = 0 ; int node = 0 ; int qual = 0 ; int count = 0 ; int olduneval=0;int oldinactive=0; if ( qcfcharge(cx, 1 ) == 0 ) { return 0 ; } while ( ( (*qptr(cx,49184)) == 11 ) & ( (*qptr(cx,49176)) == 0 ) ) { q14(cx) ; qual = 0 ; while ( ( (*qptr(cx,49184)) == 62 ) | ( (*qptr(cx,49184)) == 63 ) ) { qual = qual | ( 1 << ( (*qptr(cx,49184)) - 62 ) ) ; q14(cx) ; } node = qtalloc(cx, 24 ) ; if ( node == 0 ) { return 0 ; } (*qptr(cx,node)) = pointers ; (*qptr(cx,node + 8)) = 1 ; (*qptr(cx,node + 16)) = qual ; pointers = node ; } if ( (*qptr(cx,49184)) == 5 ) { q14(cx);
if(mode==2){opened=(*qptr(cx,49184)==6)|qtstart(cx);}
if(opened==0){head=qachain(cx,mode+(mode==3),out);if(*qptr(cx,49184)!=6){q3(cx,10);return 0;}q14(cx);} } else { if ( (*qptr(cx,49184)) == 3 ) { (*qptr(cx,out)) = (*qptr(cx,49200)) ; (*qptr(cx,out + 8)) = (*qptr(cx,49208)) ; q14(cx) ; } else { if ( mode == 0 ) { q3(cx, 10 ) ; return 0 ; } } }
if((mode==4)&(head==0)&(pointers!=0)&(*qptr(cx,out+8)!=0)&(*qptr(cx,49184)==5)){
oldparams=*qptr(cx,69832);oldvar=*qptr(cx,69840);q14(cx);total=q48(cx);
params=*qptr(cx,69832);vararg=*qptr(cx,69840);*qptr(cx,69832)=oldparams;*qptr(cx,69840)=oldvar;
if((*qptr(cx,49176)!=0)|(*qptr(cx,49184)!=6)){q3(cx,12);return 0;}
q14(cx);if(*qptr(cx,49184)!=6){q3(cx,10);return 0;}
node=qtalloc(cx,32);if(node==0){return 0;}
*qptr(cx,node+8)=4;*qptr(cx,node+16)=params;*qptr(cx,node+24)=total*2+vararg;head=node;
}
 tail = head ; if ( tail != 0 ) { while ( (*qptr(cx,tail)) != 0 ) { tail = (*qptr(cx,tail)) ; } } while ( ( (*qptr(cx,49184)) == 13 ) & ( (*qptr(cx,49176)) == 0 ) ) { q14(cx) ; count = 0 ; if ( (*qptr(cx,49184)) != 14 ) { olduneval=*qptr(cx,49424);oldinactive=*qptr(cx,49488);if(*qptr(cx,49576)!=0){*qptr(cx,49424)=0;*qptr(cx,49488)=0;}count = qtice(cx, 1 ) ;*qptr(cx,49424)=olduneval;*qptr(cx,49488)=oldinactive; if ( ( count <= 0 ) | ( qsglimit(cx, 2 ) < count ) ) { q3(cx, 13 ) ; return 0 ; } } if ( (*qptr(cx,49184)) != 14 ) { q3(cx, 10 ) ; return 0 ; } q14(cx) ; node = qtalloc(cx, 24 ) ; if ( node == 0 ) { return 0 ; } (*qptr(cx,node + 8)) = 2 ; (*qptr(cx,node + 16)) = count ; if ( tail == 0 ) { head = node ; } else { (*qptr(cx,tail)) = node ; } tail = node ; } if((opened==1)|((*qptr(cx,49184)==5)&((head!=0)|(mode==2)))){
if(head==0){
node=qtalloc(cx,24);if(node==0){return 0;}*qptr(cx,node+8)=1;head=node;tail=node;}
oldparams=*qptr(cx,69832);oldvar=*qptr(cx,69840);if(opened==0){q14(cx);}total=q48(cx); params = (*qptr(cx,69832)) ; vararg = (*qptr(cx,69840)) ; (*qptr(cx,69832)) = oldparams ; (*qptr(cx,69840)) = oldvar ; if ( (*qptr(cx,49184)) != 6 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; node = qtalloc(cx, 40 ) ; if ( node == 0 ) { return 0 ; } (*qptr(cx,node + 8)) = 3 ; (*qptr(cx,node + 16)) = params ; (*qptr(cx,node + 24)) = total * 2 + vararg ; if ( tail == 0 ) { head = node ; } else { (*qptr(cx,tail)) = node ; } tail = node ; } if ( tail == 0 ) { head = pointers ; } else { (*qptr(cx,tail)) = pointers ; } (*qptr(cx,69672)) = (*qptr(cx,69672)) - 1 ; return head ; }

int qaapply(int **cx, int base , int head ) { int d = base ; if ( head == 0 ) { return d ; } if ( qcfcharge(cx, 1 ) == 0 ) { return 0 ; } d = qaapply(cx, base , (*qptr(cx,head)) ) ; if ( (*qptr(cx,49176)) != 0 ) { return 0 ; } if ( (*qptr(cx,head + 8)) == 1 ) { d = qtwith(cx, q17(cx, d ) , (*qptr(cx,head + 16)) ) ; } else { if ( (*qptr(cx,head + 8)) == 3 ) { d = qfnmake(cx, d , (*qptr(cx,head + 16)) , (*qptr(cx,head + 24)) ) ; } else { d = qamake(cx, d , (*qptr(cx,head + 16)) ) ; } } (*qptr(cx,69672)) = (*qptr(cx,69672)) - 1 ; return d ; }

int qadecl(int **cx,int base,int mode,int out){
int head = qachain(cx,mode,out) ;
 if(*qptr(cx,49176) != 0) { return 0 ;
 } return qaapply(cx,base,head) ;
 }

int qaname(int **cx,int d){
int rec = qdir(cx,16) + ( d - 100 ) * 48 ;
 int name = *qptr(cx,rec) ;
 int len = *qptr(cx,rec + 8) ;
 int i = 0 ;
 int j = 0 ;
 int byte = 0 ;
 int payload = 0 ;
 if(len == 0) { payload = 64 ;
 i = 0 ;
 while(i < 7) { byte = ( d >> ( i * 4 ) ) & 15 ;
 byte = 48 + byte ;
 if(57 < byte) { byte = byte + 7 ;
 } payload = payload | ( byte << ( ( i + 1 ) * 8 ) ) ;
 i = i + 1 ;
 } q55(cx,payload) ;
 i = 1 ;
 while(i < 8) { q55(cx,0) ;
 i = i + 1 ;
 } return 0 ;
 } while(i < 8) { payload = 0 ;
 j = 0 ;
 while(j < 8) { byte = i * 8 + j ;
 if(byte < len) { payload = payload | ( q0(cx,name + byte) << ( j * 8 ) ) ;
 } j = j + 1 ;
 } q55(cx,payload) ;
 i = i + 1 ;
 } return 0 ;
 }

int qacompat(int **cx, int to , int from ) { if ( ( qtqual(cx, from ) & ( 3 - qtqual(cx, to ) ) ) != 0 ) { return 0 ; } if ( qtbare(cx, to ) == qtbare(cx, from ) ) { return 1 ; } if(((qtbare(cx,to)==15)&(qtbare(cx,from)==1))|((qtbare(cx,to)==1)&(qtbare(cx,from)==15))){return 1;} if ( ( qctype(cx, to ) != 0 ) | ( qctype(cx, from ) != 0 ) ) { if ( ( q18(cx, to ) != q18(cx, from ) ) | ( qctype(cx, to ) == 0 ) | ( qctype(cx, from ) == 0 ) ) { return 0 ; } int a = qdir(cx, 16 ) + ( qctype(cx, to ) - 100 ) * 48 ; int b = qdir(cx, 16 ) + ( qctype(cx, from ) - 100 ) * 48 ; int i = 0 ; if ( ( (*qptr(cx,a + 24)) != (*qptr(cx,b + 24)) ) | ( ( (*qptr(cx,a + 40)) & ( 1 << 36 ) ) != ( (*qptr(cx,b + 40)) & ( 1 << 36 ) ) ) ) { return 0 ; } if ( qcfcharge(cx, 1 ) == 0 ) { return 0 ; } while ( i < (*qptr(cx,a + 24)) ) { if ( qacompat(cx, (*qptr(cx,qdir(cx, 20 ) + ( (*qptr(cx,a + 16)) + i ) * 40 + 16)) , (*qptr(cx,qdir(cx, 20 ) + ( (*qptr(cx,b + 16)) + i ) * 40 + 16)) ) == 0 ) { (*qptr(cx,69672)) = (*qptr(cx,69672)) - 1 ; return 0 ; } i = i + 1 ; } (*qptr(cx,69672)) = (*qptr(cx,69672)) - 1 ; return 1 ; } if ( ( qaarray(cx, to ) == 0 ) | ( qaarray(cx, from ) == 0 ) ) { return 0 ; } if ( qacount(cx, to ) != qacount(cx, from ) ) { if ( ( qacount(cx, to ) != 0 ) & ( qacount(cx, from ) != 0 ) ) { return 0 ; } } if ( qcfcharge(cx, 1 ) == 0 ) { return 0 ; } int answer = qacompat(cx, qaelem(cx, to ) , qaelem(cx, from ) ) ; (*qptr(cx,69672)) = (*qptr(cx,69672)) - 1 ; return answer ; }
int qbslit(int **cx,int d,int brace){
if((*qptr(cx,49184)!=56)|(qtrank(cx,d)!=1)){return 0;}
if(brace==0){return 1;}
return (q1(cx)==44)|(q1(cx)==125);
}
int qainfer(int **cx,int elem){
int cursor = *qptr(cx,49152) ;
 int token = *qptr(cx,49184) ;
 int ns = *qptr(cx,49200) ;
 int nl = *qptr(cx,49208) ;
 int literal = *qptr(cx,49408) ;
 int value = *qptr(cx,49192) ;
 int type = *qptr(cx,49456) ;
 int depth = 0 ;
 int parens = 0 ;
 int next = 0 ;
 int total = 0 ;
 int fresh = 1 ;
 int j = 0 ;
 if(token != 20) { q3(cx,13) ;
 return 0 ;
 } q14(cx) ;
 if(*qptr(cx,49184) == 56) { total = *qptr(cx,*qptr(cx,49408) + 8) ;
 } else { if(*qptr(cx,49184) != 7) { q3(cx,13) ;
 return 0 ;
 } q14(cx) ;
 if(qbslit(cx,elem,1)==1){total=*qptr(cx,*qptr(cx,49408)+8);}
 while(( *qptr(cx,49176) == 0 ) & ( ( *qptr(cx,49184) != 8 ) | ( depth != 0 ) )) { if(( qcfcharge(cx,4) == 0 ) | ( *qptr(cx,49184) == 0 )) { q3(cx,10) ;
 return 0 ;
 } j = *qptr(cx,49184) ;
 if(( depth == 0 ) & ( parens == 0 ) & ( fresh == 1 )) { if(j == 13) { q14(cx) ;
 next = qtice(cx,1) ;
 if(( next < 0 ) | ( qsglimit(cx,2) <= next ) | ( *qptr(cx,49184) != 14 )) { q3(cx,13) ;
 return 0 ;
 } q14(cx) ;
 if(*qptr(cx,49184) != 20) { q3(cx,10) ;
 return 0 ;
 } q14(cx) ;
 j = *qptr(cx,49184) ;
 } fresh = 0 ;
 if(total < next + 1) { total = next + 1 ;
 } } if(j == 7) { depth = depth + 1 ;
 } if(j == 8) { depth = depth - 1 ;
 } if(j == 5) { parens = parens + 1 ;
 } if(j == 6) { parens = parens - 1 ;
 } if(( depth < 0 ) | ( parens < 0 )) { q3(cx,10) ;
 return 0 ;
 } if(( j == 10 ) & ( depth == 0 ) & ( parens == 0 )) { next = next + 1 ;
 fresh = 1 ;
 } q14(cx) ;
 } } *qptr(cx,49152) = cursor ;
 *qptr(cx,49184) = token ;
 *qptr(cx,49200) = ns ;
 *qptr(cx,49208) = nl ;
 *qptr(cx,49408) = literal ;
 *qptr(cx,49192) = value ;
 *qptr(cx,49456) = type ;
 if(( total <= 0 ) | ( qsglimit(cx,2) < total )) { q3(cx,13) ;
 return 0 ;
 } return total ;
 }

int qgreset(int **cx ) { int i = 70000 ;
 while(i < 70144 ) { *qptr(cx, i ) = 0 ;
 i = i + 8 ;
 }
 return 0 ;
 }
 int qgnew(int **cx , int name , int d , int binding ) { int r = 0 ;
 if(( *qptr(cx, 68480 ) < 2 ) | ( qsglimit(cx , 3 ) <= *qptr(cx, 70016 ) ) ) { q3(cx , 13 ) ;
 return 0 ;
 }
 r = qtalloc(cx,144) ;
 if(r == 0 ) { return 0 ;
 }
 *qptr(cx, ( r + 8 ) ) = name >> 8 ;
 *qptr(cx, ( r + 16 ) ) = name & 255 ;
 *qptr(cx, ( r + 24 ) ) = d ;
 *qptr(cx, ( r + 32 ) ) = binding ;
 *qptr(cx, ( r + 104 ) ) = *qptr(cx, 70016 ) ;
 *qptr(cx, 70016 ) = *qptr(cx, 70016 ) + 1 ;
 if(*qptr(cx, 70008 ) == 0 ) { *qptr(cx, 70000 ) = r ;
 }
 else { *qptr(cx, ( *qptr(cx, 70008 ) ) ) = r ;
 }
 *qptr(cx, 70008 ) = r ;
 return r ;
 }
 int qglookup(int **cx,int ns,int nl){
int b=qtlookup(cx,ns,nl,0);int r=0;
if(b!=0){if((*qptr(cx,b+24))==6){
r=(*qptr(cx,b+32));
if(((*qptr(cx,r+32))==3)&((*qptr(cx,r+112))==0)){qirestrict(cx);}
return r;}}
return 0;}
int qgfind(int **cx , int ns , int nl ) { int r = *qptr(cx, 70000 ) ;
 while(r != 0 ) { if(qcfcharge(cx , 4 ) == 0 ) { return 0 ;
 }
 if(( *qptr(cx, ( r + 112 ) ) == 0 ) & ( qgequal(cx , ns , nl , r ) == 1 ) ) { return r ;
 }
 r = *qptr(cx, r ) ;
 }
 return 0 ;
 }
 int qgbyte(int **cx , int r , int at ) { int n = 0 ;
 if(*qptr(cx, ( r + 112 ) ) == 0 ) { if(at < *qptr(cx, ( r + 16 ) ) ) { return q0(cx , *qptr(cx, ( r + 8 ) ) + at ) ;
 }
 return 0 ;
 }
 if(at < 8 ) { n = 95 | ( 95 << 8 ) | ( 97 << 16 ) | ( 110 << 24 ) | ( 107 << 32 ) | ( 97 << 40 ) | ( 83 << 48 ) | ( 95 << 56 ) ;
 return(n >> ( at * 8 ) ) & 255 ;
 }
 if(at < 24 ) { n = ( ( *qptr(cx, ( r + 104 ) ) ) >> ( ( at - 8 ) * 4 ) ) & 15 ;
 return 48 + n + 7 * ( 9 < n ) ;
 }
 return 0 ;
 }
 int qgname(int **cx , int r ) { int i = 0 ;
 int j = 0 ;
 int payload = 0 ;
 int byte = 0 ;
 while(i < 8 ) { payload = 0 ;
 j = 0 ;
 while(j < 8 ) { byte = qgbyte(cx , r , i * 8 + j ) ;
 payload = payload | ( byte << ( j * 8 ) ) ;
 j = j + 1 ;
 }
 q55(cx , payload ) ;
 i = i + 1 ;
 }
 return 0 ;
 }
 int qirestrict(int **cx){
int f=(*qptr(cx,69888));
if(f!=0){(*qptr(cx,f+72))=(*qptr(cx,f+72))|8;}
return 0;}

int qivisible(int **cx,int ns,int nl){
int b=qtlookup(cx,ns,nl,0);int fi=0;int f=0;
if(b!=0){
if((*qptr(cx,b+24))!=8){return 0-1;}
fi=(*qptr(cx,b+32));}
else{
fi=q38(cx,ns,nl);if(fi<0){return 0-1;}
f=qdir(cx,0)+fi*80;
if(((*qptr(cx,f+72))&16)==0){return 0-1;}}
f=qdir(cx,0)+fi*80;
if(((*qptr(cx,f+72))&1)!=0){qirestrict(cx);}
if((*qptr(cx,49424))==0){(*qptr(cx,f+72))=(*qptr(cx,f+72))|32;}
return fi;}

int qgfun(int **cx,int fi,int storage){
int f=qdir(cx,0)+fi*80;int flags=(*qptr(cx,f+72));int ns=(*qptr(cx,f));int nl=(*qptr(cx,f+8));
int b=qtlookup(cx,ns,nl,0);int block=(*qptr(cx,49528))!=0;int inl=storage&256;int bind=0;
storage=storage&255;
if((storage==66)|(storage==67)|((storage==64)&block)){q3(cx,10);return 0;}
if((inl!=0)&(nl==4)){
if((q0(cx,ns)==109)&(q0(cx,ns+1)==97)&(q0(cx,ns+2)==105)&(q0(cx,ns+3)==110)){q3(cx,10);return 0;}}
if(qgfind(cx,ns,nl)!=0){q3(cx,10);return 0;}
bind=block;
if(b!=0){
if((*qptr(cx,b+24))==8){
if((*qptr(cx,b+32))!=fi){q3(cx,10);return 0;}
if((*qptr(cx,b+40))==(*qptr(cx,49528))){bind=0;}}
else{if(((*qptr(cx,b+40))==(*qptr(cx,49528)))|((flags&1)!=0)){q3(cx,10);return 0;}}}
if(storage==64){
if(((flags&128)!=0)&((flags&1)==0)){q3(cx,10);return 0;}
flags=flags|1;}
if(inl!=0){flags=flags|2;}
if(block==0){
flags=flags|16;
if((inl==0)|(storage==65)){flags=flags|4;}}
if(bind!=0){qtbind(cx,(ns<<8)|nl,8,fi);if((*qptr(cx,49176))!=0){return 0;}}
(*qptr(cx,f+72))=flags|128;
return 1;}

int qgbindfn(int **cx,int fi){
int f=qdir(cx,0)+fi*80;
if(((*qptr(cx,f+72))&1)!=0){return 3;}return 1;}

int qiclassify(int **cx){
q14(cx);
while(((*qptr(cx,49184))!=0)&((*qptr(cx,49176))==0)){q54(cx);}
if((*qptr(cx,49176))!=0){return 0;}
int n=(*qptr(cx,49240));int i=0;int f=0;int flags=0;int body=0;int drop=0;int replay=0;
if(((*qptr(cx,70040))!=0)&((*qptr(cx,70040))!=n)){q3(cx,10);return 0;}
while(i<n){
if(qcfcharge(cx,4)==0){return 0;}
f=qdir(cx,0)+i*80;flags=(*qptr(cx,f+72));body=(*qptr(cx,f+24))==1;
if((flags&128)==0){q3(cx,10);return 0;}
if(((flags&3)==2)&(body==0)){q3(cx,10);return 0;}
drop=((flags&7)==2)&body;
if(drop!=0){
if((flags&8)!=0){q3(cx,10);return 0;}
if((*qptr(cx,70040))==0){(*qptr(cx,f+72))=flags|64;replay=1;}
else{
if((flags&64)==0){q3(cx,10);return 0;}
if((flags&32)!=0){(*qptr(cx,f+24))=2;}else{(*qptr(cx,f+24))=3;}
(*qptr(cx,f+16))=0;}}
else{if((flags&64)!=0){q3(cx,10);return 0;}}
i=i+1;}
return replay;}

int qgleaves(int **cx,int r,int packed,int offset){int d=qtbare(cx,packed&((1<<32)-1));int e=packed>>32;if((packed&(1<<63))!=0){return 0;}int i=0;int last=0;int f=0;int node=0;
 if(qcfcharge(cx,1)==0){return 0;}if((e==1)&(qaarray(cx,d)==1)){e=qacount(cx,d)+(1<<30);d=qaelem(cx,d);}
 if((1<<30)<=e){while((i<(e&((1<<30)-1)))&(*qptr(cx,49176)==0)){qgleaves(cx,r,d|(1<<32),offset+i*q24(cx,d));i=i+1;}}
 else{if((100<=d)&(d<4196)){last=(*qptr(cx,qdir(cx,16)+(d-100)*48+24));if(quunion(cx,d)==1){i=quchoice(cx,r,d,offset);last=i+1;}while((i<last)&(*qptr(cx,49176)==0)){f=qsgfield(cx,d,i);qgleaves(cx,r,(*qptr(cx,f+16))|((*qptr(cx,f+32))<<32),offset+(*qptr(cx,f+24)));i=i+1;}}
 else{if(q18(cx,d)==1){if(qsglimit(cx,3)<=(*qptr(cx,70072))){q3(cx,13);return 0;}*qptr(cx,70072)=(*qptr(cx,70072))+1;node=qtalloc(cx,16);if(node==0){return 0;}*qptr(cx,node)=(*qptr(cx,r+80));*qptr(cx,node+8)=offset;*qptr(cx,r+80)=node;}}}*qptr(cx,69672)=(*qptr(cx,69672))-1;return 0;}
 int qgallocate(int **cx , int r ) { int d = *qptr(cx, ( r + 24 ) ) ;
 int size = q24(cx , d ) ;
 if(( size <= 0 ) | ( qsglimit(cx , 0 ) < size ) ) { q3(cx , 13 ) ;
 return 0 ;
 }
 *qptr(cx, ( r + 64 ) ) = size ;
 *qptr(cx, ( r + 72 ) ) = q25(cx , d ) ;
 *qptr(cx, ( r + 56 ) ) = qtalloc(cx , q16(size , 8 ) ) ;
 if(*qptr(cx, 49176 ) != 0 ) { return 0 ;
 }
 return qgleaves(cx , r , d | ( 1 << 32 ) , 0 ) ;
 }
 int qgstring(int **cx , int literal ) { int r = qgnew(cx , 0 , qamake(cx , qtwith(cx , 2 , 1 ) , *qptr(cx, ( literal + 8 ) ) ) , 3 ) ;
 int i = 0 ;
 if(r == 0 ) { return 0 ;
 }
 *qptr(cx, ( r + 112 ) ) = 1 ;
 *qptr(cx, ( r + 40 ) ) = 2 ;
 *qptr(cx, ( r + 48 ) ) = 1 ;
 *qptr(cx, ( r + 120 ) ) = 1 ;
 qgallocate(cx , r ) ;
 while(( i < q16(*qptr(cx, ( r + 64 ) ) , 8 ) ) & ( *qptr(cx, 49176 ) == 0 ) ) { *qptr(cx, ( *qptr(cx, ( r + 56 ) ) + i ) ) = *qptr(cx, ( literal + 32 + i ) ) ;
 i = i + 8 ;
 }
 return r ;
 }
 int qgreloc(int **cx , int r , int offset , int target ) { int a = *qptr(cx, ( r + 88 ) ) ;
 int n = 0 ;
 while(a != 0 ) { if(qcfcharge(cx , 4 ) == 0 ) { return 0 ;
 }
 if(*qptr(cx, ( a + 8 ) ) == offset ) { n = a ;
 }
 a = *qptr(cx, a ) ;
 }
 if(n == 0 ) { if(qsglimit(cx , 3 ) <= *qptr(cx, 70080 ) ) { q3(cx , 13 ) ;
 return 0 ;
 }
 *qptr(cx, 70080 ) = *qptr(cx, 70080 ) + 1 ;
 n = qtalloc(cx,56) ;
 if(n == 0 ) { return 0 ;
 }
 *qptr(cx, n ) = *qptr(cx, ( r + 88 ) ) ;
 *qptr(cx, ( r + 88 ) ) = n ;
 *qptr(cx, ( n + 8 ) ) = offset ;
 }
 *qptr(cx, ( n + 16 ) ) = target ;
 *qptr(cx, ( n + 24 ) ) = *qptr(cx, 70088 ) ;
 *qptr(cx, ( n + 32 ) ) = *qptr(cx, 70096 ) ;
 *qptr(cx, ( n + 40 ) ) = *qptr(cx, 70104 ) ;
 (*qptr(cx,n+48))=(*qptr(cx,70136));return 0 ;
 }
 int qgaddrbody(int **cx, int d ) { (*qptr(cx,70136)) = 0 ; int r = 0 ; int type = 0 ; int pos = 0 ; int base = 0 ; int length = 0 ; int amp = 0 ; int field = 0 ; int op = 0 ; int index = 0 ; int b = 0 ; (*qptr(cx,70088)) = 0 ; (*qptr(cx,70096)) = 0 ; (*qptr(cx,70104)) = 0 ; if ( (*qptr(cx,49184)) == 5 ) { q14(cx) ; if ( qtstart(cx) == 1 ) { type = q26(cx) ; if ( q18(cx, type ) == 0 ) { q3(cx, 9 ) ; return 0 ; } if ( (*qptr(cx,49184)) != 6 ) { q3(cx, 10 ) ; return 0 ; } q14(cx) ; if(qctype(cx,type)!=0){
if((*qptr(cx,49184)!=4)|(*qptr(cx,49192)!=0)|(*qptr(cx,49456)==5)|(q0(cx,*qptr(cx,49152)-1)==39)){q3(cx,9);return 0;}
if(qacompat(cx,d,type)==0){q3(cx,9);return 0;}
*qptr(cx,49480)=type;q14(cx);return 0;}
r=qgaddress(cx,type,1);if(qctype(cx,*qptr(cx,49480))!=0){q3(cx,9);return 0;}*qptr(cx,49480)=type;return r;}
r=qgaddress(cx,d,2);if(*qptr(cx,49184)!=6){q3(cx,10);return 0;}type=*qptr(cx,49480);q14(cx);*qptr(cx,49480)=type;return r;}
if ( (*qptr(cx,49184)) == 56 ) { r = qgstring(cx, (*qptr(cx,49408)) ) ; type = q17(cx, 2 ) ; q14(cx) ; length = (*qptr(cx,r + 64)) ; } else { amp = (*qptr(cx,49184)) == 12 ; if ( amp == 1 ) { q14(cx) ; } if ( (*qptr(cx,49184)) != 3 ) { index = qtice(cx, 1 ) ; if ( index != 0 ) { q3(cx, 9 ) ; } return 0 ; } if ( qctype(cx, d ) != 0 ) { index = qivisible(cx, (*qptr(cx,49200)) , (*qptr(cx,49208)) ) ; if ( index < 0 ) { q3(cx, 9 ) ; return 0 ; } type = q17(cx, (*qptr(cx,qdir(cx, 0 ) + index * 80 + 64)) ) ; if ( qacompat(cx, d , type ) == 0 ) { q3(cx, 9 ) ; return 0 ; }  if ( (*qptr(cx,qdir(cx, 0 ) + index * 80 + 24)) == 0 ) { (*qptr(cx,qdir(cx, 0 ) + index * 80 + 24)) = 2 ; } q14(cx) ; return 0 - index - 1 ; } r = qglookup(cx, (*qptr(cx,49200)) , (*qptr(cx,49208)) ) ; if ( r == 0 ) { if ( amp == 1 ) { q3(cx, 9 ) ; return 0 ; } index = qtice(cx, 1 ) ; if ( index != 0 ) { q3(cx, 9 ) ; } return 0 ; } type = (*qptr(cx,r + 24)) ; length = q24(cx, type ) ; q14(cx) ; while ( ( ( (*qptr(cx,49184)) == 40 ) | ( (*qptr(cx,49184)) == 13 ) ) & ( (*qptr(cx,49176)) == 0 ) ) { if ( (*qptr(cx,49184)) == 40 ) { q14(cx) ; if ( (*qptr(cx,49184)) != 3 ) { q3(cx, 10 ) ; return 0 ; } index = qsgfind(cx, qtbare(cx, type ) , ( ( (*qptr(cx,49200)) ) << 8 ) | ( (*qptr(cx,49208)) ) ) ; if ( quunion(cx, type ) == 1 ) { quaddr(cx, type , pos , index ) ; } field = qsgfield(cx, qtbare(cx, type ) , index ) ; if ( (*qptr(cx,49176)) != 0 ) { return 0 ; } if((*qptr(cx,field+32)&(1<<31))!=0){q3(cx,9);return 0;}pos = pos + (*qptr(cx,field + 24)) ; type = (*qptr(cx,field + 16)) ; if ( ( 1 << 30 ) <= (*qptr(cx,field + 32)) ) { type = qamake(cx, type , (*qptr(cx,field + 32)) & ( ( 1 << 30 ) - 1 ) ) ; } base = pos ; length = q24(cx, type ) ; q14(cx) ; } else { if ( qaarray(cx, type ) == 0 ) { q3(cx, 9 ) ; return 0 ; } q14(cx) ; index = qtice(cx, 1 ) ; if ( ( index < 0 ) | ( qacount(cx, type ) < index ) | ( (*qptr(cx,49184)) != 14 ) ) { q3(cx, 13 ) ; return 0 ; } base = pos ; length = q24(cx, type ) ; type = qaelem(cx, type ) ; pos = pos + index * q24(cx, type ) ; q14(cx) ; } } if ( amp == 1 ) { type = q17(cx, type ) ; } else { if ( qaarray(cx, type ) == 0 ) { q3(cx, 9 ) ; return 0 ; } type = q17(cx, qaelem(cx, type ) ) ; } } *qptr(cx,49480)=type;(*qptr(cx,r + 48)) = 1 ; (*qptr(cx,70088)) = pos ; (*qptr(cx,70096)) = base ; (*qptr(cx,70104)) = length ; return r; }
 int qginit(int **cx,int r,int packed,int offset){int d=packed&((1<<32)-1);int e=packed>>32;int index=0;int count=0;int field=0;int cd=0;int ce=0;int at=0;int temp=0;int brace=0;int i=0;int rec=0;int byte=0;int value=0;int mask=0;int shift=0;int word=0;int width=0;int unit=0;int old=0;
if(((packed>>63)&1)!=0){if(qcfcharge(cx,1)==0){return 0;}brace=*qptr(cx,49184)==7;if(brace==1){q14(cx);}value=qtconstconvert(cx,qtice(cx,1),d);width=(packed>>32)&127;shift=(packed>>39)&63;mask=0-1;if(width<64){mask=(1<<width)-1;}mask=mask<<shift;value=value<<shift;unit=*qptr(cx,r+56);i=0;while(i<q24(cx,d)){word=unit+((offset+i)&(0-8));old=((offset+i)&7)*8;byte=((mask>>(i*8))&255)<<old;*qptr(cx,word)=(*qptr(cx,word)&((0-1)-byte))|((((value>>(i*8))&255)<<old)&byte);i=i+1;}if(brace==1){if(*qptr(cx,49184)==10){q14(cx);}if(*qptr(cx,49184)!=8){q3(cx,10);return 0;}q14(cx);}*qptr(cx,69672)=*qptr(cx,69672)-1;return 0;}
if(qcfcharge(cx,1)==0){return 0;}*qptr(cx,70064)=*qptr(cx,70064)+1;if(qsglimit(cx,4)<*qptr(cx,70064)){q3(cx,13);return 0;}if((e==1)&(qaarray(cx,d)==1)){e=qacount(cx,d)+(1<<30);d=qaelem(cx,d);}if(((1<<30)<=e)&(*qptr(cx,49184)==7)){brace=1;q14(cx);}
if(((1<<30)<=e)&(qbslit(cx,d,brace)==1)){rec=*qptr(cx,49408);count=*qptr(cx,rec+8);if((e&((1<<30)-1))<count-1){q3(cx,9);return 0;}while((i<count)&(i<(e&((1<<30)-1)))&(*qptr(cx,49176)==0)){byte=((*qptr(cx,rec+32+(i&(0-8))))>>((i&7)*8))&255;qlput(cx,*qptr(cx,r+56),offset+i,byte);i=i+1;}q14(cx);
if(brace==1){if(*qptr(cx,49184)==10){q14(cx);}if(*qptr(cx,49184)!=8){q3(cx,10);return 0;}q14(cx);}
*qptr(cx,70064)=*qptr(cx,70064)-1;*qptr(cx,69672)=*qptr(cx,69672)-1;return 0;}if((e==1)&((qtbare(cx,d)<100)|(4196<=qtbare(cx,d)))){brace=*qptr(cx,49184)==7;if(brace==1){q14(cx);}if(q18(cx,d)==1){temp=qgaddress(cx,d,0);if(*qptr(cx,49176)!=0){return 0;}qgreloc(cx,r,offset,temp);}else{value=qtconstconvert(cx,qtice(cx,1),d);count=q24(cx,d);while(i<count){qlput(cx,*qptr(cx,r+56),offset+i,(value>>(i*8))&255);i=i+1;}}if(brace==1){if(*qptr(cx,49184)==10){q14(cx);}if(*qptr(cx,49184)!=8){q3(cx,10);return 0;}q14(cx);}*qptr(cx,70064)=*qptr(cx,70064)-1;*qptr(cx,69672)=*qptr(cx,69672)-1;return 0;}if(brace==0){if(*qptr(cx,49184)!=7){q3(cx,33);return 0;}q14(cx);}
count=e&((1<<30)-1);if(e==1){count=*qptr(cx,qdir(cx,16)+(qtbare(cx,d)-100)*48+24);}while((*qptr(cx,49184)!=8)&(*qptr(cx,49176)==0)){cd=d;ce=e;at=offset;if((*qptr(cx,49184)==40)|(*qptr(cx,49184)==13)){i=0;while(((*qptr(cx,49184)==40)|(*qptr(cx,49184)==13))&(*qptr(cx,49176)==0)){if((ce==1)&(qaarray(cx,cd)==1)){ce=qacount(cx,cd)+(1<<30);cd=qaelem(cx,cd);}if(*qptr(cx,49184)==40){if(ce!=1){q3(cx,9);return 0;}q14(cx);if(*qptr(cx,49184)!=3){q3(cx,10);return 0;}temp=qsgfind(cx,qtbare(cx,cd),((*qptr(cx,49200))<<8)|*qptr(cx,49208));field=qsgfield(cx,qtbare(cx,cd),temp);if(i==0){index=temp;}if(quunion(cx,cd)==1){quchoose(cx,r,qtbare(cx,cd)|(temp<<32),at);}at=at+*qptr(cx,field+24);cd=*qptr(cx,field+16);ce=*qptr(cx,field+32);q14(cx);}else{if((ce<(1<<30))|((ce&(1<<31))!=0)){q3(cx,9);return 0;}q14(cx);temp=qtice(cx,1);if((temp<0)|((ce&((1<<30)-1))<=temp)){q3(cx,13);return 0;}if(i==0){index=temp;}at=at+temp*q24(cx,cd);ce=1;if(*qptr(cx,49184)!=14){q3(cx,10);return 0;}q14(cx);}i=i+1;}if(*qptr(cx,49184)!=20){q3(cx,10);return 0;}q14(cx);}else{if(e==1){i=0;while((index<count)&(i==0)){field=qsgfield(cx,qtbare(cx,d),index);if(*qptr(cx,field+8)!=0){i=1;}else{index=index+1;}}}if(count<=index){q3(cx,13);return 0;}if(e==1){field=qsgfield(cx,qtbare(cx,d),index);cd=*qptr(cx,field+16);ce=*qptr(cx,field+32);at=at+*qptr(cx,field+24);}else{ce=1;at=at+index*q24(cx,d);}}if((e==1)&(quunion(cx,d)==1)){quchoose(cx,r,qtbare(cx,d)|(index<<32),offset);}qginit(cx,r,cd|(ce<<32),at);index=index+1;if((e==1)&(quunion(cx,d)==1)){if(*qptr(cx,49184)==10){q14(cx);}if(*qptr(cx,49184)!=8){q3(cx,10);return 0;}}if(*qptr(cx,49184)==10){q14(cx);}else{if(*qptr(cx,49184)!=8){q3(cx,10);return 0;}}}q14(cx);*qptr(cx,70064)=*qptr(cx,70064)-1;*qptr(cx,69672)=*qptr(cx,69672)-1;return 0;}
 int qgdecl(int **cx , int name , int d , int storage ) { int ns = name >> 8 ;
 int nl = name & 255 ;
 int b = qtlookup(cx , ns , nl , 0 ) ;
 int r = 0 ;
 int binding = 1 ;
 int def = 0 ;
 int init = *qptr(cx, 49184 ) == 20 ;
 if(( storage == 66 ) | ( storage == 67 ) | ( d == 3 ) | ( ( storage == 65 ) & ( *qptr(cx, 49528 ) != 0 ) & ( init == 1 ) ) ) { q3(cx , 10 ) ;
 return 0 ;
 }
 if(((*qptr(cx,49528))!=0)&(storage==64)){
if(qgreadonly(cx,d)==0){qirestrict(cx);}}
if(storage == 64 ) { binding = 3 ;
 }
 if(( init == 1 ) & ( qaarray(cx , d ) == 1 ) & ( qacount(cx , d ) == 0 ) ) { d = qamake(cx , qaelem(cx , d ) , qainfer(cx,qaelem(cx,d)) ) ;
 }
 if(( b != 0 ) & ( ( storage == 65 ) | ( *qptr(cx, 49528 ) == 0 ) ) ) { if(*qptr(cx, ( b + 24 ) ) != 6 ) { q3(cx , 10 ) ;
 return 0 ;
 }
 r = *qptr(cx, ( b + 32 ) ) ;
 binding = *qptr(cx, ( r + 32 ) ) ;
 if((*qptr(cx,49528)!=0)&(binding==3)){qirestrict(cx);}
 if(( storage == 64 ) & ( binding != 3 ) ) { q3(cx , 10 ) ;
 return 0 ;
 }
 }
 if(( r == 0 ) & ( ( storage == 65 ) | ( *qptr(cx, 49528 ) == 0 ) ) ) { r = qgfind(cx , ns , nl ) ;
 }
 if(r != 0 ) { if(( qacompat(cx , d , *qptr(cx, ( r + 24 ) ) ) == 0 ) | ( qacompat(cx , *qptr(cx, ( r + 24 ) ) , d ) == 0 ) ) { q3(cx , 9 ) ;
 return 0 ;
 }
 if(( qaarray(cx , d ) == 1 ) & ( qacount(cx , d ) == 0 ) ) { d = *qptr(cx, ( r + 24 ) ) ;
 }
 *qptr(cx, ( r + 24 ) ) = d ;
 }
 else { if(((storage!=64)|(*qptr(cx,49528)==0))&(q38(cx,ns,nl)>=0)) { q3(cx , 10 ) ;
 return 0 ;
 }
 r = qgnew(cx , name , d , binding ) ;
 if(r == 0 ) { return 0 ;
 }
 if(( *qptr(cx, 49528 ) != 0 ) & ( storage == 64 ) ) { *qptr(cx, ( r + 112 ) ) = 1 ;
 }
 }
 if(b == 0 ) { qtbind(cx , name , 6 , r ) ;
 }
 else { if(*qptr(cx, ( b + 40 ) ) != *qptr(cx, 49528 ) ) { qtbind(cx , name , 6 , r ) ;
 }
 else { if(( *qptr(cx, ( b + 24 ) ) != 6 ) | ( *qptr(cx, ( b + 32 ) ) != r ) ) { q3(cx , 10 ) ;
 return 0 ;
 }
 }
 }
 if(( storage != 65 ) | ( init == 1 ) ) { def = 1 ;
 if(( init == 1 ) | ( *qptr(cx, 49528 ) != 0 ) ) { def = 2 ;
 }
 if(( def == 2 ) & ( *qptr(cx, ( r + 40 ) ) == 2 ) ) { q3(cx , 10 ) ;
 return 0 ;
 }
 if(*qptr(cx, ( r + 40 ) ) < def ) { *qptr(cx, ( r + 40 ) ) = def ;
 }
 if(( qaarray(cx , d ) == 1 ) & ( qacount(cx , d ) == 0 ) & ( binding == 3 ) ) { q3(cx , 13 ) ;
 return 0 ;
 }
 if(def == 2 ) { qgallocate(cx , r ) ;
 if(*qptr(cx, 49176 ) != 0 ) { return 0 ;
 }
 if(init == 1 ) { q14(cx ) ;
 qginit(cx , r , d | ( 1 << 32 ) , 0 ) ;
 }
 }
 }
 return r ;
 }
 int qgexpr(int **cx , int r ) { int n = 0 ;
 int d = *qptr(cx, ( r + 24 ) ) ;
 if(*qptr(cx, 49424 ) == 0 ) { *qptr(cx, ( r + 48 ) ) = 1 ;
 n = qtalloc(cx , 24 ) ;
 if(n == 0 ) { return 0 ;
 }
 *qptr(cx, n ) = *qptr(cx, 70024 ) ;
 *qptr(cx, ( n + 8 ) ) = *qptr(cx, 49224 ) + 4 - 112 ;
 *qptr(cx, ( n + 16 ) ) = r ;
 *qptr(cx, 70024 ) = n ;
 *qptr(cx, 70032 ) = *qptr(cx, 70032 ) + 1 ;
 q35(cx , q32(22 , 0 , 0 , 29 ) ) ;
 q35(cx , 57 << 26 ) ;
 q35(cx , q33(38 , 4 , 0 , 0 ) ) ;
 }
 return d | ( 1 << 33 ) | ( ( 32768 + *qptr(cx, ( r + 104 ) ) ) << 48 ) ;
 }
 int qgfinish(int **cx ) { int r = *qptr(cx, 70000 ) ;
 int n = 0 ;
 int f = 0 ;
 while(r != 0 ) { if(qcfcharge(cx , 4 ) == 0 ) { return 0 ;
 }
 if(*qptr(cx, ( r + 40 ) ) == 1 ) { if(( qaarray(cx , *qptr(cx, ( r + 24 ) ) ) == 1 ) & ( qacount(cx , *qptr(cx, ( r + 24 ) ) ) == 0 ) ) { *qptr(cx, ( r + 24 ) ) = qamake(cx , qaelem(cx , *qptr(cx, ( r + 24 ) ) ) , 1 ) ;
 }
 qgallocate(cx , r ) ;
 }
 if(( *qptr(cx, ( r + 40 ) ) != 0 ) | ( *qptr(cx, ( r + 48 ) ) != 0 ) ) { *qptr(cx, ( r + 96 ) ) = n ;
 n = n + 1 ;
 }
 r = *qptr(cx, r ) ;
 }
 *qptr(cx, 70112 ) = n ;
 f = 0 ;
 while(f < *qptr(cx, 49240 ) ) { r = qdir(cx , 0 ) + f * 80 ;
 if(( *qptr(cx, ( r + 24 ) ) == 2 ) & ( qgbindfn(cx , f ) == 3 ) ) { q3(cx , 7 ) ;
 return 0 ;
 }
 f = f + 1 ;
 }
 return n ;
 }
 int qgmanifest(int **cx, int functions ) { int r = ( (*qptr(cx,70000)) ) ; int n = 0 ; int p = 0 ; int cells = 0 ; int rels = 0 ; int i = 0 ; int target = 0 ; int rec = 0 ; int length = 0 ; while ( r != 0 ) { if ( ( (*qptr(cx,r + 40)) ) != 0 ) { n = n + 1 ; } r = ( (*qptr(cx,r)) ) ; } q55(cx, n ) ; q55(cx, ( (*qptr(cx,70032)) ) ) ; r = ( (*qptr(cx,70000)) ) ; while ( ( r != 0 ) & ( (*qptr(cx,49176)) == 0 ) ) { if ( ( (*qptr(cx,r + 40)) ) != 0 ) { rec = 0 ; length = 0 ; if ( quhas(cx, ( (*qptr(cx,r + 24)) ) ) == 1 ) { (*qptr(cx,r + 80)) = 0 ; qgleaves(cx, r , ( (*qptr(cx,r + 24)) ) | ( 1 << 32 ) , 0 ) ; (*qptr(cx,70128)) = r ; rec = qsgdesc(cx, ( (*qptr(cx,r + 24)) ) , 1 ) ; (*qptr(cx,70128)) = 0 ; if ( rec != 0 ) { length = ( (*qptr(cx,rec + 8)) ) ; } } cells = 0 ; rels = 0 ; p = ( (*qptr(cx,r + 80)) ) ; while ( p != 0 ) { cells = cells + 1 ; p = ( (*qptr(cx,p)) ) ; } p = ( (*qptr(cx,r + 88)) ) ; while ( p != 0 ) { if ( ( (*qptr(cx,p + 16)) ) != 0 ) { rels = rels + 1 ; } p = ( (*qptr(cx,p)) ) ; } q55(cx, functions + ( (*qptr(cx,r + 96)) ) ) ; q55(cx, ( (*qptr(cx,r + 64)) ) ) ; q55(cx, ( (*qptr(cx,r + 72)) ) ) ; q55(cx, ( qgreadonly(cx, ( (*qptr(cx,r + 24)) ) ) == 0 ) & ( (*qptr(cx,r + 120)) == 0 ) ) ; q55(cx, cells ) ; q55(cx, rels ) ; q55(cx, length ) ; i = 0 ; while ( i < q16 ( ( (*qptr(cx,r + 64)) ) , 8 ) ) { q55(cx, ( (*qptr(cx,( (*qptr(cx,r + 56)) ) + i)) ) ) ; i = i + 8 ; } p = ( (*qptr(cx,r + 80)) ) ; while ( p != 0 ) { q55(cx, ( (*qptr(cx,p + 8)) ) ) ; p = ( (*qptr(cx,p)) ) ; } p = ( (*qptr(cx,r + 88)) ) ; while ( p != 0 ) { target = ( (*qptr(cx,p + 16)) ) ; if ( target != 0 ) { q55(cx, ( (*qptr(cx,p + 8)) ) ) ; if ( target < 0 ) { q55(cx, q56(cx, 0 - target - 1 ) ) ; } else { q55(cx, functions + ( (*qptr(cx,target + 96)) ) ) ; } q55(cx, ( (*qptr(cx,p + 24)) ) ) ; q55(cx, ( (*qptr(cx,p + 32)) ) ) ; q55(cx, ( (*qptr(cx,p + 40)) ) ) ; q55(cx, qurelbytes(cx, ( (*qptr(cx,p + 48)) ) ) ) ; qurelout(cx, ( (*qptr(cx,p + 48)) ) ) ; } p = ( (*qptr(cx,p)) ) ; } i = 0 ; while ( i < q16 ( length , 8 ) ) { q55(cx, ( (*qptr(cx,rec + 32 + i)) ) ) ; i = i + 8 ; } } r = ( (*qptr(cx,r)) ) ; } p = ( (*qptr(cx,70024)) ) ; while ( p != 0 ) { q55(cx, ( (*qptr(cx,p + 8)) ) ) ; q55(cx, functions + ( (*qptr(cx,( (*qptr(cx,p + 16)) ) + 96)) ) ) ; p = ( (*qptr(cx,p)) ) ; } return 0 ; }
 int qgsymbols(int **cx ) { int r = *qptr(cx, 70000 ) ;
 while(( r != 0 ) & ( *qptr(cx, 49176 ) == 0 ) ) { if(( *qptr(cx, ( r + 40 ) ) != 0 ) | ( *qptr(cx, ( r + 48 ) ) != 0 ) ) { if(*qptr(cx, ( r + 112 ) ) == 1 ) { q55(cx , 24 ) ;
 }
 else { q55(cx , *qptr(cx, ( r + 16 ) ) ) ;
 }
 qgname(cx , r ) ;
 if(*qptr(cx, ( r + 40 ) ) == 0 ) { q55(cx , 2 ) ;
 }
 else { q55(cx , *qptr(cx, ( r + 32 ) ) ) ;
 }
 q55(cx , 2 ) ;
 if(*qptr(cx, ( r + 40 ) ) == 0 ) { q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 }
 else { q55(cx , 3 ) ;
 q55(cx , q56(cx , *qptr(cx, 49240 ) ) + *qptr(cx, ( r + 96 ) ) ) ;
 q55(cx , *qptr(cx, ( r + 64 ) ) ) ;
 }
 q55(cx , qsgwire(cx , q17(cx , *qptr(cx, ( r + 24 ) ) ) ) ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 q55(cx , 0 ) ;
 }
 r = *qptr(cx, r ) ;
 }
 return 0 ;
 }
 int qgtypes(int **cx , int emit ) { int r = *qptr(cx, 70000 ) ;
 int tag = 0 ;
 int i = 0 ;
 while(( r != 0 ) & ( *qptr(cx, 49176 ) == 0 ) ) { if(( *qptr(cx, ( r + 40 ) ) != 0 ) | ( *qptr(cx, ( r + 48 ) ) != 0 ) ) { if(emit == 0 ) { tag = qttag(cx , *qptr(cx, ( r + 24 ) ) ) ;
 if(( 100 <= tag ) & ( tag < 4196 ) ) { i = qdir(cx , 16 ) + ( tag - 100 ) * 48 ;
 *qptr(cx, ( i + 40 ) ) = *qptr(cx, ( i + 40 ) ) | ( 1 << 32 ) ;
 }
 }
 else { qgname(cx , r ) ;
 if(*qptr(cx, ( r + 40 ) ) == 0 ) { q55(cx , 2 ) ;
 }
 else { q55(cx , *qptr(cx, ( r + 32 ) ) ) ;
 }
 q55(cx , 0 ) ;
 qtref(cx , q17(cx , *qptr(cx, ( r + 24 ) ) ) ) ;
 i = 0 ;
 while(i < 8 ) { qtref(cx , 0 ) ;
 i = i + 1 ;
 }
 }
 }
 r = *qptr(cx, r ) ;
 }
 return 0 ;
 }
 int qgreadonly(int **cx , int d ) { while(qaarray(cx , d ) == 1 ) { if(qcfcharge(cx , 4 ) == 0 ) { return 1 ;
 }
 d = qaelem(cx , d ) ;
 }
 return(qtqual(cx , d ) & 1 ) != 0 ;
 }
 int qgaddress(int **cx,int d,int mode){
int r=0;int type=0;
if(qcfcharge(cx,1)==0){return 0;}
*qptr(cx,49480)=d;r=qgaddrbody(cx,d);type=*qptr(cx,49480);
if((*qptr(cx,49176)==0)&(r>0)){
if(mode!=1){r=qgshift(cx,r,type);}
if(mode==0){if(q42(cx,d,type)==0){q3(cx,9);}}
}
*qptr(cx,49480)=type;*qptr(cx,69672)=*qptr(cx,69672)-1;return r;
}
int qgshift(int **cx , int r , int type ) { int op = 0 ;
 int index = 0 ;
 int b = 0 ;
 int pos = *qptr(cx, 70088 ) ;
 int base = *qptr(cx, 70096 ) ;
 int length = *qptr(cx, 70104 ) ;
 if(( *qptr(cx, 49184 ) == 21 ) | ( *qptr(cx, 49184 ) == 22 ) ) { if(r == 0 ) { q3(cx , 9 ) ;
 return 0 ;
 }
 op = *qptr(cx, 49184 ) ;
 q14(cx ) ;
 index = qtice(cx , 1 ) ;
 if(op == 22 ) { index = 0 - index ;
 }
 b = q24(cx , q19(cx , type ) ) ;
 if(( b <= 0 ) | ( index > ( length / b ) ) | ( index < ( 0 - length / b ) ) ) { q3(cx , 13 ) ;
 return 0 ;
 }
 pos = pos + index * b ;
 }
 if(( pos < base ) | ( length < pos - base ) ) { q3(cx , 13 ) ;
 return 0 ;
 }
 *qptr(cx, 70088 ) = pos ;
 return r ;
 }
 int qgequal(int **cx , int ns , int nl , int r ) { int i = 0 ;
 if(nl != *qptr(cx, ( r + 16 ) ) ) { return 0 ;
 }
 while(i < nl ) { if(qcfcharge(cx , 4 ) == 0 ) { return 0 ;
 }
 if(q0(cx , ns + i ) != q0(cx , *qptr(cx, ( r + 8 ) ) + i ) ) { return 0 ;
 }
 i = i + 1 ;
 }
 return 1 ;
 }


int quaddr(int **cx,int d,int offset,int member){int node=qtalloc(cx,32);int tail=(*qptr(cx,70136));int rec=qsgdesc(cx,d,1);if((node==0)|(rec==0)){return 0;}(*qptr(cx,node))=0;(*qptr(cx,node+8))=offset;(*qptr(cx,node+16))=member;(*qptr(cx,node+24))=rec;if(tail==0){(*qptr(cx,70136))=node;}else{while((*qptr(cx,tail))!=0){if(qcfcharge(cx,4)==0){return 0;}tail=(*qptr(cx,tail));}(*qptr(cx,tail))=node;}return 0;}
int qurelbytes(int **cx,int p){int n=0;while(p!=0){if(qcfcharge(cx,4)==0){return 0;}n=n+24+q16((*qptr(cx,(*qptr(cx,p+24))+8)),8);p=(*qptr(cx,p));}return n;}
int qurelout(int **cx,int p){int rec=0;int i=0;while(p!=0){rec=(*qptr(cx,p+24));q55(cx,(*qptr(cx,p+8)));q55(cx,(*qptr(cx,p+16)));q55(cx,(*qptr(cx,rec+8)));i=0;while(i<q16((*qptr(cx,rec+8)),8)){q55(cx,(*qptr(cx,rec+32+i)));i=i+8;}p=(*qptr(cx,p));}return 0;}

int qctype(int **cx, int d ) { d = qtbare(cx, d ) ; if ( q18(cx, d ) == 1 ) { d = qtbare(cx, q19(cx, d ) ) ; } if ( ( d < 100 ) | ( 4196 <= d ) ) { return 0 ; } if ( ( (*qptr(cx,qdir(cx, 16 ) + ( d - 100 ) * 48 + 40)) & ( 1 << 35 ) ) == 0 ) { return 0 ; } return d ; }
int qfnmake(int **cx, int result , int params , int packed ) {if(qcw(cx)==0){return 0;}
if(qaplane(cx,result)!=result){q3(cx,12);return 0;} int count = packed >> 1 ; int variadic = packed & 1 ; int i = 0 ; int j = 0 ; int rec = 0 ; int field = 0 ; int same = 0 ; int type = 0 ; if ( ( (*qptr(cx,69800)) < count ) | ( ( variadic == 1 ) & ( count == 0 ) ) ) { q3(cx, 36 ) ; return 0 ; } while ( i < (*qptr(cx,49272)) ) { if ( qcw(cx) == 0 ) { return 0 ; } rec = qdir(cx, 16 ) + i * 48 ; if ( ( ( (*qptr(cx,rec + 40)) & ( 1 << 35 ) ) != 0 ) & ( (*qptr(cx,rec + 24)) == count + 1 ) & ( ( (*qptr(cx,rec + 40)) & ( 1 << 36 ) ) == ( variadic << 36 ) ) ) { same = 1 ; j = 0 ; while ( j <= count ) { if ( qcw(cx) == 0 ) { return 0 ; } type = result ; if ( j != 0 ) { type = (*qptr(cx,params + ( j - 1 ) * 32)) ; } if ( qacompat(cx, (*qptr(cx,qdir(cx, 20 ) + ( (*qptr(cx,rec + 16)) + j ) * 40 + 16)) , type ) == 0 ) { same = 0 ; } j = j + 1 ; } if ( same == 1 ) { return i + 100 ; } } i = i + 1 ; } if(qdir(cx,17)<=i){qtabneed(cx,4,i+1);return 0;} if(qdir(cx,21)-(*qptr(cx,49280))<count+1){qtabneed(cx,5,(*qptr(cx,49280))+count+1);return 0;} rec = qdir(cx, 16 ) + i * 48 ; (*qptr(cx,rec)) = 0 ; (*qptr(cx,rec + 8)) = 0 ; (*qptr(cx,rec + 16)) = (*qptr(cx,49280)) ; (*qptr(cx,rec + 24)) = count + 1 ; (*qptr(cx,rec + 32)) = 0 ; (*qptr(cx,rec + 40)) = ( 1 << 35 ) | ( variadic << 36 ) ; j = 0 ; while ( j <= count ) { type = result ; if ( j != 0 ) { type = (*qptr(cx,params + ( j - 1 ) * 32)) ; } field = qdir(cx, 20 ) + ( (*qptr(cx,49280)) + j ) * 40 ; (*qptr(cx,field)) = 0 ; (*qptr(cx,field + 8)) = 0 ; (*qptr(cx,field + 16)) = qtbare(cx, type ) ; (*qptr(cx,field + 24)) = j ; (*qptr(cx,field + 32)) = 1 ; j = j + 1 ; } (*qptr(cx,49280)) = (*qptr(cx,49280)) + count + 1 ; (*qptr(cx,49272)) = i + 1 ; return i + 100 ; }
int qfnarg(int **cx, int type , int index ) { int rec = qdir(cx, 16 ) + ( qctype(cx, type ) - 100 ) * 48 ; return (*qptr(cx,qdir(cx, 20 ) + ( (*qptr(cx,rec + 16)) + index ) * 40 + 16)) ; }
int qcallsite(int **cx, int pc , int type , int args ) { int rec = qtalloc(cx, 56 ) ; if ( rec == 0 ) { return 0 ; } (*qptr(cx,rec)) = (*qptr(cx,69848)) ; (*qptr(cx,rec + 8)) = pc - 112 ; (*qptr(cx,rec + 16)) = type ; (*qptr(cx,rec + 24)) = args ; (*qptr(cx,rec + 32)) = (*qptr(cx,69864)) ; (*qptr(cx,rec + 40)) = (*qptr(cx,69872)) ; (*qptr(cx,69848)) = rec ; (*qptr(cx,69856)) = (*qptr(cx,69856)) + 1 ; return 0 ; }
int qcall(int **cx, int type , int fi , int target ) {
int search=0;int first=0;int result=0;int base=2;
 int rec = 0 ; int fixed = 0 ; int variadic = 0 ; int head = 0 ; int tail = 0 ; int node = 0 ; int count = 0 ; int d = 0 ; int at = 0 ; int effects = 0 ; int lane = 0 ; int spill = 0 ; int bytes = 0 ; int slot = 0 ; int packet = 0 - 1 ; int pc = 0 ; int i = 0 ; int c6 = 0 ; if ( ( qctype(cx, type ) == 0 ) | ( (*qptr(cx,49184)) != 5 ) ) { q3(cx, 12 ) ; return 0 ; } rec = qdir(cx, 16 ) + ( qctype(cx, type ) - 100 ) * 48 ; fixed = (*qptr(cx,rec + 24)) - 1 ; variadic = ( (*qptr(cx,rec + 40)) & ( 1 << 36 ) ) != 0 ; 
result=qfnarg(cx,type,0);
if(fi>=0){search=0-1-target;}
if(search!=0){
if(search==1){base=3;}
if((fixed!=2+(search==1))|(variadic!=0)){q3(cx,9);return 0;}
if((result!=q17(cx,base))|(qfnarg(cx,type,1)!=q17(cx,qtwith(cx,base,1)))){q3(cx,9);return 0;}
if(search==3){if(qfnarg(cx,type,2)!=q17(cx,qtwith(cx,2,1))){q3(cx,9);return 0;}}
else{if(qfnarg(cx,type,2)!=1){q3(cx,9);return 0;}}
if(search==1){if(qfnarg(cx,type,3)!=12){q3(cx,9);return 0;}}
}
q14(cx) ; while ( ( (*qptr(cx,49184)) != 6 ) & ( (*qptr(cx,49176)) == 0 ) ) { if ( ( (*qptr(cx,69800)) <= count ) | ( ( variadic == 0 ) & ( fixed <= count ) ) ) { q3(cx, 12 ) ; return 0 ; } effects = (*qptr(cx,69752)) ; (*qptr(cx,69752)) = 0 ; at = q47(cx, 1 ) ; qcfmerge(cx, effects , 1 ) ; d = 0 ; if ( count < fixed ) { d = qfnarg(cx, type , count + 1 ) ; if ( q42(cx, d , at ) == 0 ) { q3(cx, 9 ) ; return 0 ; } } else { if ( qtint(cx, at ) == 1 ) { d = qtpromote(cx, at ) ; } else { if ( q18(cx, at ) == 1 ) { d = qtbare(cx, at ) ; } else { q3(cx, 12 ) ; return 0 ; } } } if((count==0)&(search!=0)){
if(q18(cx,at)==1){first=q19(cx,at);if((qtqual(cx,first)&1)!=0){result=q17(cx,qtwith(cx,base,1));}}
}
qtconvert(cx, d ) ; node = qtalloc(cx, 40 ) ; if ( node == 0 ) { return 0 ; } (*qptr(cx,node + 8)) = d ; if ( 2 <= (*qptr(cx,68480)) ) { if(qaplane(cx,d)!=d){if(*qptr(cx,49424)==0){slot=qapcopy(cx,d,0-1);}d=65539;}
else{slot=q60(cx,d,1);q61(cx,4|(slot<<8),d);}
} else { q35(cx, q32 ( 17 , 15 , 15 , 8 ) ) ; q35(cx, q32 ( 33 , 4 , 15 , 0 ) ) ; } (*qptr(cx,node + 16)) = slot ; if ( q18(cx, d ) == 1 ) { lane = q16 ( lane , 2 ) ; } if ( ( count >= fixed ) | ( 8 < lane + 1 + q18(cx, d )+(qtbare(cx,d)==19) ) ) { spill = 1 ; } if((16<=qtbare(cx,d))&(qtbare(cx,d)<=19)&((spill!=0)|(variadic!=0)|(fi<0))){q3(cx,12);return 0;}
if ( spill == 1 ) { bytes = q16 ( bytes , 8 + 8 * q18(cx, d ) ) ; (*qptr(cx,node + 24)) = bytes ; (*qptr(cx,node + 32)) = 1 ; bytes = bytes + 8 + 8 * q18(cx, d ) ; } else { (*qptr(cx,node + 24)) = lane ; lane = lane + 1 + q18(cx, d )+(qtbare(cx,d)==19) ; } if ( tail == 0 ) { head = node ; } else { (*qptr(cx,tail)) = node ; } tail = node ; count = count + 1 ; if ( (*qptr(cx,49184)) == 10 ) { q14(cx) ; if ( (*qptr(cx,49184)) == 6 ) { q3(cx, 12 ) ; return 0 ; } } else { if ( (*qptr(cx,49184)) != 6 ) { q3(cx, 12 ) ; return 0 ; } } } if ( ( count < fixed ) | ( (*qptr(cx,49184)) != 6 ) ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; if ( (*qptr(cx,49424)) != 0 ) { return result ; } bytes = q16 ( bytes , 16 ) ; if ( (*qptr(cx,69808)) < bytes ) { q3(cx, 36 ) ; return 0 ; } if ( 2 <= (*qptr(cx,68480)) ) { if ( bytes != 0 ) { packet = q60(cx, q17(cx, 3 ) , bytes / 16 ) ; if ( (*qptr(cx,49176)) != 0 ) { return 0 ; } (*qptr(cx,(*qptr(cx,68504)) + 40)) = 1 ; } node = head ; while ( node != 0 ) { d=qaplane(cx,*qptr(cx,node+8)); slot = (*qptr(cx,node + 16)) ; if ( (*qptr(cx,node + 32)) == 1 ) { q62(cx, 4 | ( slot << 8 ) , d ) ; q35(cx, q32 ( 45 , 6 , 0 , packet ) ) ; q37(cx, (*qptr(cx,node + 24)) ) ; q35(cx, q33 ( 10 , 12 , 4 , 0 ) ) ; q62(cx, 4 | ( slot << 8 ) , d ) ; q35(cx, q33 ( 39 , 6 , 6 , 12 ) ) ; if ( q18(cx, d ) == 1 ) { q35(cx, q32 ( 41 , 4 , 6 , 0 ) ) ; } else { q35(cx, q33 ( 43 , 4 , 6 , 0 ) + 3 ) ; } } node = (*qptr(cx,node)) ; } node = head ; while ( node != 0 ) { if ( (*qptr(cx,node + 32)) == 0 ) { q62(cx, ( (*qptr(cx,node + 24)) ) | ( ( (*qptr(cx,node + 16)) ) << 8 ) , qaplane(cx,*qptr(cx,node+8)) ) ; } node = (*qptr(cx,node)) ; } if ( fi < 0 ) { q62(cx, 8 | ( target << 8 ) , type ) ; } if ( packet < 0 ) { q35(cx, q32 ( 22 , 10 , 0 , 0 ) ) ; q35(cx, q32 ( 22 , 11 , 0 , 0 ) ) ; } else { q35(cx, q32 ( 45 , 10 , 0 , packet ) ) ; } } else { if ( fi < 0 ) { q3(cx, 12 ) ; return 0 ; } q35(cx, q33 ( 10 , 10 , 15 , 0 ) ) ; i = 0 ; while ( ( i < count ) & ( i < 8 ) ) { q35(cx, q32 ( 32 , i , 15 , ( count - 1 - i ) * 8 ) ) ; i = i + 1 ; } } pc = (*qptr(cx,49224)) ; if ( fi < 0 ) { q35(cx, 49 << 26 ) ; } else { c6 = qdir(cx, 0 ) + fi * 80 ; q35(cx, 50 << 26 ) ; if((*qptr(cx,c6+24)==1)&((*qptr(cx,c6+72)&64)==0)){q36(cx, pc , (*qptr(cx,c6 + 16)) ) ; } else { q41(cx, pc , fi ) ; } } if ( 2 <= (*qptr(cx,68480)) ) { (*qptr(cx,69864)) = count ; (*qptr(cx,69872)) = packet ; qcallsite(cx, pc , type , head ) ; } else { if ( count != 0 ) { q35(cx, q32 ( 16 , 15 , 15 , count * 8 ) ) ; } } d = result ; if ( ( 2 <= (*qptr(cx,68480)) ) & ( q18(cx, d ) == 1 ) ) { q35(cx, q33 ( 38 , 4 , 0 , 0 ) ) ; } else { q35(cx, q33 ( 10 , 4 , 0 , 0 ) ) ; if(qtbare(cx,d)==19){q35(cx,q33(10,5,1,0));}if(d==5){qubool(cx,d);} } return d ; }
int qcmemit(int **cx, int codebytes , int symbols ) { int start = (*qptr(cx,49224)) ; int at = 0 ; int f = 0 ; int rec = 0 ; int entries = 0 ; int site = 0 ; int args = 0 ; int types = 0 ; while ( f < (*qptr(cx,49240)) ) { rec = qdir(cx, 0 ) + f * 80 ; if ( (*qptr(cx,rec + 24)) == 1 ) { entries = entries + 1 ; } f = f + 1 ; } q55(cx, 144 ) ; q55(cx, 1 ) ; q55(cx, 0 ) ; q55(cx, 1 ) ; q55(cx, 0 ) ; q55(cx, codebytes ) ; q55(cx, entries ) ; q55(cx, (*qptr(cx,69856)) ) ; at = (*qptr(cx,49224)) ; q55(cx, 0 ) ; f = 0 ; while ( f < (*qptr(cx,49240)) ) { rec = qdir(cx, 0 ) + f * 80 ; if ( (*qptr(cx,rec + 24)) == 1 ) { q55(cx, (*qptr(cx,rec + 16)) - 112 ) ; q55(cx, q56(cx, f ) ) ; } f = f + 1 ; } site = (*qptr(cx,69848)) ; while ( site != 0 ) { q55(cx, (*qptr(cx,site + 8)) ) ; q55(cx, (*qptr(cx,site + 48)) ) ; qtref(cx, (*qptr(cx,site + 16)) ) ; q55(cx, (*qptr(cx,site + 32)) ) ; q55(cx, (*qptr(cx,site + 40)) ) ; args = (*qptr(cx,site + 24)) ; while ( args != 0 ) { qtref(cx, (*qptr(cx,args + 8)) ) ; args = (*qptr(cx,args)) ; } site = (*qptr(cx,site)) ; } types = (*qptr(cx,49224)) ; q65(cx, symbols ) ; if ( (*qptr(cx,69816)) < (*qptr(cx,49224)) - types ) { q3(cx, 36 ) ; return 0 ; } qpatch(cx, at , (*qptr(cx,49224)) - types ) ; qpatch(cx, start + 16 , (*qptr(cx,49224)) - start ) ; return 0 ; }
int qfvalue(int **cx, int fi ) { int rec = qdir(cx, 0 ) + fi * 80 ; int pc = (*qptr(cx,49224)) ; if ( (*qptr(cx,49424)) != 0 ) { return q17(cx, (*qptr(cx,rec + 64)) ) ; } if ( (*qptr(cx,68480)) < 2 ) { q3(cx, 9 ) ; return 0 ; } q35(cx, 47 << 26 ) ; if((*qptr(cx,rec+24)==1)&((*qptr(cx,rec+72)&64)==0)){q36(cx, pc , (*qptr(cx,rec + 16)) ) ; } else { q41(cx, pc , fi ) ; } return q17(cx, (*qptr(cx,rec + 64)) ) ; } int qvaname(int **cx, int ns , int nl ) { if ( ( nl == 15 ) & ( ( q0(cx, ns + 0 ) == 95 ) & ( q0(cx, ns + 1 ) == 95 ) & ( q0(cx, ns + 2 ) == 97 ) & ( q0(cx, ns + 3 ) == 110 ) & ( q0(cx, ns + 4 ) == 107 ) & ( q0(cx, ns + 5 ) == 97 ) & ( q0(cx, ns + 6 ) == 95 ) & ( q0(cx, ns + 7 ) == 118 ) & ( q0(cx, ns + 8 ) == 97 ) & ( q0(cx, ns + 9 ) == 95 ) & ( q0(cx, ns + 10 ) == 115 ) & ( q0(cx, ns + 11 ) == 116 ) & ( q0(cx, ns + 12 ) == 97 ) & ( q0(cx, ns + 13 ) == 114 ) & ( q0(cx, ns + 14 ) == 116 ) ) ) { return 1 ; } if ( ( nl == 13 ) & ( ( q0(cx, ns + 0 ) == 95 ) & ( q0(cx, ns + 1 ) == 95 ) & ( q0(cx, ns + 2 ) == 97 ) & ( q0(cx, ns + 3 ) == 110 ) & ( q0(cx, ns + 4 ) == 107 ) & ( q0(cx, ns + 5 ) == 97 ) & ( q0(cx, ns + 6 ) == 95 ) & ( q0(cx, ns + 7 ) == 118 ) & ( q0(cx, ns + 8 ) == 97 ) & ( q0(cx, ns + 9 ) == 95 ) & ( q0(cx, ns + 10 ) == 97 ) & ( q0(cx, ns + 11 ) == 114 ) & ( q0(cx, ns + 12 ) == 103 ) ) ) { return 2 ; } if ( ( nl == 14 ) & ( ( q0(cx, ns + 0 ) == 95 ) & ( q0(cx, ns + 1 ) == 95 ) & ( q0(cx, ns + 2 ) == 97 ) & ( q0(cx, ns + 3 ) == 110 ) & ( q0(cx, ns + 4 ) == 107 ) & ( q0(cx, ns + 5 ) == 97 ) & ( q0(cx, ns + 6 ) == 95 ) & ( q0(cx, ns + 7 ) == 118 ) & ( q0(cx, ns + 8 ) == 97 ) & ( q0(cx, ns + 9 ) == 95 ) & ( q0(cx, ns + 10 ) == 99 ) & ( q0(cx, ns + 11 ) == 111 ) & ( q0(cx, ns + 12 ) == 112 ) & ( q0(cx, ns + 13 ) == 121 ) ) ) { return 3 ; } if ( ( nl == 13 ) & ( ( q0(cx, ns + 0 ) == 95 ) & ( q0(cx, ns + 1 ) == 95 ) & ( q0(cx, ns + 2 ) == 97 ) & ( q0(cx, ns + 3 ) == 110 ) & ( q0(cx, ns + 4 ) == 107 ) & ( q0(cx, ns + 5 ) == 97 ) & ( q0(cx, ns + 6 ) == 95 ) & ( q0(cx, ns + 7 ) == 118 ) & ( q0(cx, ns + 8 ) == 97 ) & ( q0(cx, ns + 9 ) == 95 ) & ( q0(cx, ns + 10 ) == 101 ) & ( q0(cx, ns + 11 ) == 110 ) & ( q0(cx, ns + 12 ) == 100 ) ) ) { return 4 ; } return 0 ; } int qva(int **cx, int mode ) { int d = 0 ; int at = 0 ; int slot = 0 ; int src = 0 ; int type = 0 ; int out = 0 ; int pc = 0 ; int current = 0 ; int last = 0 ; if ( (*qptr(cx,68480)) < 2 ) { q3(cx, 9 ) ; return 0 ; } if ( (*qptr(cx,49184)) != 5 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; if ( ( mode == 1 ) | ( mode == 3 ) ) { at = q47(cx, 257 ) ; d = at & ( ( 1 << 32 ) - 1 ) ; if ( ( d != q17(cx, 3 ) ) | ( ( ( at >> 33 ) & 1 ) == 0 ) ) { q3(cx, 9 ) ; return 0 ; } slot = qcfsave(cx, q17(cx, d ) ) ; if ( mode == 1 ) { current = (*qptr(cx,69888)) ; if ( ( current == 0 ) | ( (*qptr(cx,current + 56)) != 1 ) | ( (*qptr(cx,current + 40)) == 0 ) ) { q3(cx, 12 ) ; return 0 ; } if ( (*qptr(cx,49184)) != 10 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; last = (*qptr(cx,current + 48)) + ( (*qptr(cx,current + 40)) - 1 ) * 32 ; if ( ( (*qptr(cx,49184)) != 3 ) | ( q15(cx, ((*qptr(cx,49200))<<8)|(*qptr(cx,49208)), ((*qptr(cx,last + 8))<<8)|(*qptr(cx,last + 16))) == 0 ) ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; } if ( mode == 3 ) { if ( (*qptr(cx,49184)) != 10 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; src = q47(cx, 1 ) ; if ( src != q17(cx, 3 ) ) { q3(cx, 9 ) ; return 0 ; } q35(cx, q33 ( 38 , 6 , 4 , 0 ) ) ; } if ( (*qptr(cx,49184)) != 6 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; q35(cx, q33 ( 53 , 4 , 6 , 0 ) + 2 * ( mode == 3 ) ) ; qcfstore(cx, d , slot ) ; return 3 ; } src = q47(cx, 1 ) ; if ( src != q17(cx, 3 ) ) { q3(cx, 9 ) ; return 0 ; } if ( mode == 4 ) { if ( (*qptr(cx,49184)) != 6 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; q35(cx, q33 ( 53 , 4 , 4 , 0 ) + 3 ) ; return 3 ; } slot = qcfsave(cx, src ) ; if ( (*qptr(cx,49184)) != 10 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; out = qtalloc(cx, 16 ) ; if ( out == 0 ) { return 0 ; } type = qtspec(cx,0) ; type = qadecl(cx, type , 1 , out ) ; if ( ( qtint(cx, type ) == 0 ) & ( q18(cx, type ) == 0 ) ) { q3(cx, 12 ) ; return 0 ; } if ( ( qtint(cx, type ) == 1 ) & ( qtpromote(cx, type ) != qtbare(cx, type ) ) ) { q3(cx, 12 ) ; return 0 ; } if ( (*qptr(cx,49184)) != 6 ) { q3(cx, 12 ) ; return 0 ; } q14(cx) ; qcfload(cx, 6 , src , slot ) ; pc = (*qptr(cx,49224)) ; q35(cx, q33 ( 53 , 4 , 6 , 0 ) + 1 ) ; (*qptr(cx,69864)) = 0 ; (*qptr(cx,69872)) = 0 - 1 ; qcallsite(cx, pc , type , 0 ) ; (*qptr(cx,(*qptr(cx,69848)) + 48)) = 1 ; return type ; }
int qcw(int **cx) { if ( ( (*qptr(cx,69824)) <= 0 ) | ( (*qptr(cx,69824)) <= (*qptr(cx,69880)) ) ) { q3(cx, 36 ) ; return 0 ; } (*qptr(cx,69880)) = (*qptr(cx,69880)) + 1 ; return 1 ; }

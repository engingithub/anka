int qnamed(int action,int first);
int qcw();
int qfvalue(int fi);
int qvaname(int ns,int nl);
int qva(int mode);
int qcmemit(int codebytes,int symbols);
int qfnarg(int type,int index);
int qcallsite(int pc,int type,int args);
int qcall(int type,int fi,int target);
int qctype(int d);
int qfnmake(int result,int params,int packed);
int quaddr(int d,int offset,int member);
int qurelbytes(int p);
int qurelout(int p);
int quchoice(int r,int d,int offset);
int quchoose(int r,int packed,int offset);
int quinit(int slot,int packed,int offset);
int quunion(int d);
int quhas(int d);
int qurow(int rec,int offset,int packed);
int qukind(int rec,int kind);
int qucis(int d,int pair);
int qushape(int packed,int offset,int rec);
int quview(int d,int member);
int qgreset();
int qgnew(int name,int d,int binding);
int qglookup(int ns,int nl);
int qgfind(int ns,int nl);
int qgbyte(int r,int at);
int qgname(int r);
int qgfun(int fi,int storage);
int qgbindfn(int fi);
int qgleaves(int r,int packed,int offset);
int qgallocate(int r);
int qgstring(int literal);
int qgreloc(int r,int offset,int target);
int qgaddrbody(int d);
int qginit(int r,int packed,int offset);
int qgdecl(int name,int d,int storage);
int qgexpr(int r);
int qgfinish();
int qgmanifest(int functions);
int qgsymbols();
int qgtypes(int emit);
int qgreadonly(int d);
int qgaddress(int d,int mode);
int qgshift(int r,int type);
int qgequal(int ns,int nl,int r);
int qacompat(int to,int from);
int qbslit(int d,int brace);
int qainfer(int elem);
int qaname(int d);
int qaarray(int d);
int qaelem(int d);
int qacount(int d);
int qamake(int d,int count);
int qarehome(int rec);
int qachain(int mode,int out);
int qaapply(int base,int head);
int qcountparse();
int qadecl(int base,int mode,int out);
int qcfbinary(int bu);
int q50(int compound);
int qcfice(int floor);
int qcfword(int token);
int qcfcharge(int kind);
int qcfbranch(int cond);
int qcfpatch(int at,int target);
int qcfjump(int target);
int qcfsave(int d);
int qcfload(int reg,int d,int slot);
int qcfstore(int d,int slot);
int qcfcalc(int op,int left,int right);
int qcfupdate(int packed,int op,int post);
int qcfcommon(int left,int right);
int qcfsnapshot(int d);
int qcfconditional(int packed);
int qcfexpr(int floor);
int qcfparse(int floor);
int q47(int bu);
int qcflink(int head);
int qcffinish(int head,int target,int scope);
int qcfexpect(int token);
int qcfcondition();
int qcfcontrol(int kind);
int qcfbreak(int token);
int qcfloop(int kind);
int qcfswitch();
int qcfcase(int token,int compound);
int qcfblock(int direct);
int qcfdecl(int slot);
int qcfleave(int block,int stop,int mode);
int qcfalive(int slot,int mode);
int qcfstatement(int compound);
int qtice(int floor);
int qcfaccess(int identity,int write);
int qcfmerge(int left,int check);
int qcfwritten(int identity);
int btinit();
int qsglimit(int i);
int qsdir(int i);
int q0(int c);
int q1();
int q2();
int q3(int bo);
int qcomment(int mode,int ch,int next);
int q4();
int q5(int n);
int q6(int n);
int q7(int g,int m);
int q8();
int q9(int n);
int q10(int g);
int q11();
int q12();
int q13();
int q16(int i,int x);
int qlpeek();
int qlget();
int qlput(int out,int at,int byte);
int qlutf(int out,int at,int c);
int qszlit();
int qlscan(int out,int quote);
int qlliteral(int quote);
int q14();
int q15(int az,int bl,int bk,int br);
int q17(int d);
int q18(int d);
int q19(int d);
int q20(int g,int m);
int q21(int g,int m,int d);
int q23(int g,int m,int kind);
int q24(int d);
int q25(int d);
int q26();
int qbflayout(int g,int m,int d,int width);
int qbfpromote(int packed);
int qbfkind(int packed);
int qbfread(int packed);
int qbfstore(int packed,int slot);
int qbfapply(int packed,int slot,int op,int rightpost);
int qbfrow(int field,int offset,int rec);
int q27(int g,int m,int d,int e);
int q28(int g,int m,int kind);
int q29(int g,int m,int value);
int q30(int g,int m);
int q31(int g,int m);
int q32(int u,int bg,int ag,int bw);
int q33(int u,int bg,int o,int am);
int q34(int u);
int q35(int ao);
int qpatch(int c,int ao);
int qipatch(int c,int ao);
int qiget(int c);
int qrawname(int ns,int nl);
int q36(int c,int y);
int q37(int i);
int q60(int d,int e);
int q61(int reg,int d,int slot);
int q62(int reg,int d,int slot);
int q38(int g,int m);
int qparam(int a,int c);
int q39(int a,int w,int k);
int q40(int g,int m,int aw,int y);
int q41(int c,int fi);
int q42(int bh,int ae);
int q43(int g,int m,int d,int e);
int q44(int g,int m);
int q45(int vi);
int q46(int s,int d);
int qbooltruth(int d);
int qboolpatch(int c,int cond,int target);
int qvalue(int packed);
int qfptr(int at,int mode);
int qfemit(int j,int t2,int t3);
int qlemit(int rec);
int qsgscale(int size);
int qsgview(int offset,int length);
int qsgmember(int packed);
int qsgfield(int d,int index);
int qsgfind(int d,int name);
int qsgshape(int packed,int offset,int rec);
int qsgdesc(int d,int e);
int qsgcopy(int slot,int packed,int source);
int qaplane(int d);
int qapcopy(int d,int slot);
int q47(int bu);
int qsgassign(int destination,int d);
int qsgput(int slot,int d,int offset);
int qsginit(int slot,int packed,int offset);
int qsv(int d);
int qsgdecl(int slot,int d,int e);
int q48();
int q49(int bv);
int qlinit(int slot,int rec,int count);
int qladecl(int name,int d,int e);
int q50(int compound);
int q51(int c5,int bn);
int q52(int fi,int k);
int qtspec(int allowed);
int qivisible(int ns,int nl);
int qirestrict();
int qiclassify();
int q53(int w,int name,int spec);
int q54();
int q55(int i);
int q56(int fi);
int q57(int d);
int qsgwire(int d);
int q58(int fi);
int qlpool();
int q65(int sc);
int q59();
int main();
int qtalloc(int bytes);
int qtnode(int d);
int qtbare(int d);
int qtqual(int d);
int qtwith(int d,int quals);
int qtint(int d);
int qtunsigned(int d);
int qtrank(int d);
int qtbits(int d);
int qtpromote(int d);
int qtcommon(int a,int b);
int qtwidth(int d);
int qtconvert(int d);
int qtconstant(int value,int d);
int qtult(int a,int b);
int qtudiv(int a,int b);
int qtprec(int token);
int qtnumber();
int qtarith(int op,int a,int b);
int qtunary(int op,int d);
int qtlookup(int ns,int nl,int tags);
int qtbind(int name,int kind,int value);
int qtfold(int packed,int a,int b);
int qtice(int floor);
int qtstart();
int qtdeclarator(int base);
int qtlocal(int isalias);
int qtdepth(int d);
int qttag(int d);
int qtquals(int d,int part);
int qtref(int d);
int qtregconvert(int reg,int d);
int qtrawop(int d,int write);
int qtconstconvert(int value,int d);
int qtconstbinary(int op,int a,int b);
int btinit(){
int b=*73216;
int cap=0;
int f=0;
int x=0;
int ft=0;
int xt=0;
int frames=0;
int used=0;
int i=0;
if((b<=0)|((b&4095)!=0)|(((((1<<62)-1)+(1<<62))-128)<b)){*49176=29;return 0;}
cap=*(b+16);f=*(b+24);x=*(b+32);
if((*b!=((12594<<16)|21570))|((*(b+8)!=1)&(*(b+8)!=2))|(cap<=0)|((cap&4095)!=0)){*49176=29;return 0;}
if((f<=0)|(4096<f)|(x<=0)|(4096<x)|(((((1<<62)-1)+(1<<62))-b)<cap)){*49176=29;return 0;}
ft=b+128;xt=ft+f*80;frames=xt+x*32;used=128+f*144+x*32;
if(*(b+8)==2){
i=104;while(i<128){if((*(b+i)<=0)|(4096<*(b+i))){*49176=29;return 0;}i=i+8;}
used=used+*(b+104)*48+*(b+112)*40+*(b+120)*40;
if((*(b+64)<=0)|(*(b+72)<=0)|(131056<*(b+72))|((*(b+72)&15)!=0)|(*(b+80)<=0)|(((1<<30)-1)<*(b+80))|(*(b+88)<=0)|(2729<*(b+88))|(*(b+96)<=0)|(4096<*(b+96))){*49176=29;return 0;}
if(((((1<<62)-1)+(1<<62))/(*(b+80)+1)-15)<*(b+64)){*49176=29;return 0;}
}
if((cap!=((used+4095)&(0-4096)))|(*(b+40)!=ft)|(*(b+48)!=xt)|(*(b+56)!=frames)){*49176=29;return 0;}
if(*(b+8)==1){i=64;while(i<128){if(*(b+i)!=0){*49176=29;return 0;}i=i+8;}}
*73224=ft;*73232=f;*73240=xt;*73248=x;*73256=frames;
*73264=49256;*73272=32;
if(*(b+8)==2){*73264=frames+f*64+*(b+104)*48+*(b+112)*40;*73272=*(b+120);}
return 1;
}
int qsglimit(int i){
int b=*73216;
if(*(b+8)==2){return *(b+64+i*8);}
if(i==2){return 1024;}if(i==3){return 2048;}if(i==4){return 64;}return 8192;
}
int qsdir(int i){
int b=*73216;int at=*73256+*73232*64;
if(i==0){return *73224;}if(i==32){return 73728;}
if(*(b+8)==2){
if(i==16){return at;}if(i==17){return *(b+104);}
at=at+*(b+104)*48;
if(i==20){return at;}if(i==21){return *(b+112);}
at=at+*(b+112)*40;
if(i==8){return at;}if(i==9){return *(b+120);}
}
if(i==16){return 55400;}if(i==17){return 16;}
if(i==20){return 56168;}if(i==21){return 64;}
if(i==8){return 60520;}if(i==9){return 32;}return 0;
}
int q0(int c){
int bf=c&(0-8);
int ao=*(*49168+bf);
int ak=(c&7)*8;
return(ao>>ak)&255;}
int q1(){
int c=*49152;
if(*49160<=c){
return 0;}
return q0(c);}
int q2(){

*49152=*49152+1;
return 0;}
int q3(int bo){

if(*49176==0){
*49176=bo;}
return 0;}
int qcomment(int mode,int ch,int next){
if((ch==0)|((ch==92)&((next==10)|(next==13)))){return 9;}
if(mode==5){if((ch==10)|(ch==13)){return 0;}return 5;}
if(mode==8){return 6;}
if((mode==7)&(ch==47)){return 0;}
if(ch==42){return 7;}
return 6;
}
int q4(){
int mode=0;
int ch=0;
int next=0;
while((*49152<*49160)&(*49176==0)){
ch=q1();
next=0;
if(*49152+1<*49160){next=q0(*49152+1);}
if(mode==0){
if((0<ch)&(ch<=32)){q2();}
else{
if((ch!=47)|((next!=42)&(next!=47))){return 0;}
if(next==42){mode=8;}else{mode=5;}q2();
}
}else{
mode=qcomment(mode,ch,next);
if(mode==9){q3(27);return 0;}
q2();
}
}
if((mode!=0)&(mode!=5)){q3(27);}
return 0;
}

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
int q7(int g,int m){
int h=0;
int c=0;
int j=3;
if(m==4){
if((q0(g)==103)&(q0(g+1)==111)&(q0(g+2)==116)&(q0(g+3)==111)){return 109;}
if((q0(g+0)==98)&(q0(g+1)==111)&(q0(g+2)==111)&(q0(g+3)==108)){return 61;}
if((q0(g+0)==116)&(q0(g+1)==114)&(q0(g+2)==117)&(q0(g+3)==101)){*49456=5;*49192=1;return 4;}
}
if(m==5){if((q0(g+0)==102)&(q0(g+1)==97)&(q0(g+2)==108)&(q0(g+3)==115)&(q0(g+4)==101)){*49456=5;*49192=0;return 4;}}
while(c<m){
h=(h<<5)|(q0(g+c)-96);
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
if(m==11){if((q0(g+0)==119)&(q0(g+1)==114)&(q0(g+2)==105)&(q0(g+3)==116)&(q0(g+4)==101)&(q0(g+5)==95)&(q0(g+6)==98)&(q0(g+7)==121)&(q0(g+8)==116)&(q0(g+9)==101)&(q0(g+10)==115)){j=35;}}
if(m==10){if((q0(g+0)==114)&(q0(g+1)==101)&(q0(g+2)==97)&(q0(g+3)==100)&(q0(g+4)==95)&(q0(g+5)==98)&(q0(g+6)==121)&(q0(g+7)==116)&(q0(g+8)==101)&(q0(g+9)==115)){j=36;}}
if(m==6){if((q0(g)==109)&(q0(g+1)==97)&(q0(g+2)==108)&(q0(g+3)==108)&(q0(g+4)==111)&(q0(g+5)==99)){j=37;}}
if(m==5){if((q0(g)==97)&(q0(g+1)==98)&(q0(g+2)==111)&(q0(g+3)==114)&(q0(g+4)==116)){j=111;}}
if(m==6){if((q0(g+0)==99)&(q0(g+1)==97)&(q0(g+2)==108)&(q0(g+3)==108)&(q0(g+4)==111)&(q0(g+5)==99)){j=110;}}
if(m==7){if((q0(g+0)==114)&(q0(g+1)==101)&(q0(g+2)==97)&(q0(g+3)==108)&(q0(g+4)==108)&(q0(g+5)==111)&(q0(g+6)==99)){j=108;}}
if(m==4){if((q0(g)==102)&(q0(g+1)==114)&(q0(g+2)==101)&(q0(g+3)==101)){j=38;}}
if(m==5){if(q0(g)==115){
if((q0(g+1)==114)&(q0(g+2)==101)&(q0(g+3)==99)&(q0(g+4)==118)){j=41;}
if((q0(g+1)==115)&(q0(g+2)==101)&(q0(g+3)==110)&(q0(g+4)==100)){j=42;}
if((q0(g+1)==115)&(q0(g+2)==104)&(q0(g+3)==117)&(q0(g+4)==116)){j=43;}
}}
if(m==13){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==102)&(q0(g+6)==105)&(q0(g+7)==108)&(q0(g+8)==101)&(q0(g+9)==95)&(q0(g+10)==114)&(q0(g+11)==101)&(q0(g+12)==102)){j=48;}}
if(m==12){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==102)&(q0(g+6)==105)&(q0(g+7)==108)&(q0(g+8)==101)&(q0(g+9)==95)&(q0(g+10)==105)&(q0(g+11)==111)){j=49;}}
if(m==15){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==98)&(q0(g+6)==121)&(q0(g+7)==116)&(q0(g+8)==101)&(q0(g+9)==95)&(q0(g+10)==99)&(q0(g+11)==104)&(q0(g+12)==101)&(q0(g+13)==99)&(q0(g+14)==107)){j=53;}}
if(m==14){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==98)&(q0(g+6)==121)&(q0(g+7)==116)&(q0(g+8)==101)&(q0(g+9)==95)&(q0(g+10)==112)&(q0(g+11)==97)&(q0(g+12)==105)&(q0(g+13)==114)){j=54;}}
if(m==17){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==115)&(q0(g+6)==116)&(q0(g+7)==114)&(q0(g+8)==105)&(q0(g+9)==110)&(q0(g+10)==103)&(q0(g+11)==95)&(q0(g+12)==115)&(q0(g+13)==116)&(q0(g+14)==97)&(q0(g+15)==116)&(q0(g+16)==101)){j=55;}}
if(m==6){if((q0(g+0)==115)&(q0(g+1)==105)&(q0(g+2)==103)&(q0(g+3)==110)&(q0(g+4)==101)&(q0(g+5)==100)){j=57;}}
if(m==8){if((q0(g+0)==117)&(q0(g+1)==110)&(q0(g+2)==115)&(q0(g+3)==105)&(q0(g+4)==103)&(q0(g+5)==110)&(q0(g+6)==101)&(q0(g+7)==100)){j=58;}}
if(m==5){if((q0(g+0)==115)&(q0(g+1)==104)&(q0(g+2)==111)&(q0(g+3)==114)&(q0(g+4)==116)){j=59;}}
if(m==4){if((q0(g+0)==108)&(q0(g+1)==111)&(q0(g+2)==110)&(q0(g+3)==103)){j=60;}}
if(m==5){if((q0(g+0)==95)&(q0(g+1)==66)&(q0(g+2)==111)&(q0(g+3)==111)&(q0(g+4)==108)){j=61;}}
if(m==5){if((q0(g+0)==99)&(q0(g+1)==111)&(q0(g+2)==110)&(q0(g+3)==115)&(q0(g+4)==116)){j=62;}}
if(m==8){if((q0(g+0)==118)&(q0(g+1)==111)&(q0(g+2)==108)&(q0(g+3)==97)&(q0(g+4)==116)&(q0(g+5)==105)&(q0(g+6)==108)&(q0(g+7)==101)){j=63;}}
if(m==6){if((q0(g+0)==115)&(q0(g+1)==116)&(q0(g+2)==97)&(q0(g+3)==116)&(q0(g+4)==105)&(q0(g+5)==99)){j=64;}}
if(m==6){if((q0(g+0)==101)&(q0(g+1)==120)&(q0(g+2)==116)&(q0(g+3)==101)&(q0(g+4)==114)&(q0(g+5)==110)){j=65;}}
if(m==4){if((q0(g+0)==97)&(q0(g+1)==117)&(q0(g+2)==116)&(q0(g+3)==111)){j=66;}}
if(m==8){if((q0(g+0)==114)&(q0(g+1)==101)&(q0(g+2)==103)&(q0(g+3)==105)&(q0(g+4)==115)&(q0(g+5)==116)&(q0(g+6)==101)&(q0(g+7)==114)){j=67;}}
if((m==3)&((q0(g+0)==102)&(q0(g+1)==111)&(q0(g+2)==114))){j=90;}
if((m==2)&((q0(g+0)==100)&(q0(g+1)==111))){j=91;}
if((m==6)&((q0(g+0)==115)&(q0(g+1)==119)&(q0(g+2)==105)&(q0(g+3)==116)&(q0(g+4)==99)&(q0(g+5)==104))){j=92;}
if((m==5)&((q0(g+0)==98)&(q0(g+1)==114)&(q0(g+2)==101)&(q0(g+3)==97)&(q0(g+4)==107))){j=93;}
if((m==8)&((q0(g+0)==99)&(q0(g+1)==111)&(q0(g+2)==110)&(q0(g+3)==116)&(q0(g+4)==105)&(q0(g+5)==110)&(q0(g+6)==117)&(q0(g+7)==101))){j=94;}
if((m==4)&((q0(g+0)==99)&(q0(g+1)==97)&(q0(g+2)==115)&(q0(g+3)==101))){j=95;}
if((m==7)&((q0(g+0)==100)&(q0(g+1)==101)&(q0(g+2)==102)&(q0(g+3)==97)&(q0(g+4)==117)&(q0(g+5)==108)&(q0(g+6)==116))){j=96;}
if((m==5)&(q0(g)==117)&(q0(g+1)==110)&(q0(g+2)==105)&(q0(g+3)==111)&(q0(g+4)==110)){j=97;}
if(m==15){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==108)&(q0(g+6)==111)&(q0(g+7)==99)&(q0(g+8)==97)&(q0(g+9)==108)&(q0(g+10)==101)&(q0(g+11)==95)&(q0(g+12)==114)&(q0(g+13)==101)&(q0(g+14)==102)){j=98;}}
if(m==17){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==108)&(q0(g+6)==111)&(q0(g+7)==99)&(q0(g+8)==97)&(q0(g+9)==108)&(q0(g+10)==101)&(q0(g+11)==95)&(q0(g+12)==118)&(q0(g+13)==97)&(q0(g+14)==108)&(q0(g+15)==117)&(q0(g+16)==101)){j=99;}}
if(m==14){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==115)&(q0(g+6)==116)&(q0(g+7)==100)&(q0(g+8)==105)&(q0(g+9)==111)&(q0(g+10)==95)&(q0(g+11)==114)&(q0(g+12)==101)&(q0(g+13)==102)){j=100;}}
if(m==13){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==115)&(q0(g+6)==116)&(q0(g+7)==100)&(q0(g+8)==105)&(q0(g+9)==111)&(q0(g+10)==95)&(q0(g+11)==105)&(q0(g+12)==111)){j=101;}}
if(m==20){if((q0(g+0)==97)&(q0(g+1)==110)&(q0(g+2)==107)&(q0(g+3)==97)&(q0(g+4)==95)&(q0(g+5)==110)&(q0(g+6)==97)&(q0(g+7)==116)&(q0(g+8)==105)&(q0(g+9)==118)&(q0(g+10)==101)&(q0(g+11)==95)&(q0(g+12)==101)&(q0(g+13)==118)&(q0(g+14)==101)&(q0(g+15)==110)&(q0(g+16)==116)&(q0(g+17)==95)&(q0(g+18)==105)&(q0(g+19)==111)){j=105;}}
if(m==14){if((q0(g+0)==95)&(q0(g+1)==95)&(q0(g+2)==97)&(q0(g+3)==110)&(q0(g+4)==107)&(q0(g+5)==97)&(q0(g+6)==95)&(q0(g+7)==99)&(q0(g+8)==107)&(q0(g+9)==100)&(q0(g+10)==95)&(q0(g+11)==97)&(q0(g+12)==100)&(q0(g+13)==100)){j=102;}}
if(m==14){if((q0(g+0)==95)&(q0(g+1)==95)&(q0(g+2)==97)&(q0(g+3)==110)&(q0(g+4)==107)&(q0(g+5)==97)&(q0(g+6)==95)&(q0(g+7)==99)&(q0(g+8)==107)&(q0(g+9)==100)&(q0(g+10)==95)&(q0(g+11)==115)&(q0(g+12)==117)&(q0(g+13)==98)){j=103;}}
if(m==14){if((q0(g+0)==95)&(q0(g+1)==95)&(q0(g+2)==97)&(q0(g+3)==110)&(q0(g+4)==107)&(q0(g+5)==97)&(q0(g+6)==95)&(q0(g+7)==99)&(q0(g+8)==107)&(q0(g+9)==100)&(q0(g+10)==95)&(q0(g+11)==109)&(q0(g+12)==117)&(q0(g+13)==108)){j=104;}}
if(m==14){if((q0(g+0)==95)&(q0(g+1)==95)&(q0(g+2)==97)&(q0(g+3)==110)&(q0(g+4)==107)&(q0(g+5)==97)&(q0(g+6)==95)&(q0(g+7)==99)&(q0(g+8)==111)&(q0(g+9)==117)&(q0(g+10)==110)&(q0(g+11)==116)&(q0(g+12)==111)&(q0(g+13)==102)){j=106;}}
if(m==6){if((q0(g)==105)&(q0(g+1)==110)&(q0(g+2)==108)&(q0(g+3)==105)&(q0(g+4)==110)&(q0(g+5)==101)){j=107;}}
return j;}
int q8(){
int g=*49152;
int m=0;
int n=q1();
while(q6(n)==1){
m=m+1;
if(63<m){
q3(2);
return 0;}
q2();
n=q1();}
*49200=g;
*49208=m;
*49184=q7(g,m);
return 0;}
int q9(int n){
int i=0-1;
if((48<=n)&(n<=57)){
i=n-48;}
if((65<=n)&(n<=70)){
i=n-55;}
if((97<=n)&(n<=102)){
i=n-87;}
return i;}
int q10(int g){
int ad=0;
while(ad<4){
int i=0;
int c=0;
while(c<5){
i=i*10+(q0(g+ad*5+c)-48);
c=c+1;}
int ab=0;
if(ad==0){
ab=18446;}
if(ad==1){
ab=74407;}
if(ad==2){
ab=37095;}
if(ad==3){
ab=51615;}
if(i<ab){
return 1;}
if(ab<i){
return 0;}
ad=ad+1;}
return 1;}
int q11(){
int i=0;
int l=0;
int ah=0;
int aq=0;
int n=q1();
int r=0;
while((48<=n)&(n<=57)){
r=n-48;
if(aq==0){
if(r!=0){
aq=1;
ah=*49152;
l=1;}
}
else{
l=l+1;}
i=i*10+r;
q2();
n=q1();}
if(20<l){
q3(3);
return 0;}
if(l==20){
if(q10(ah)==0){
q3(3);
return 0;}
}
*49192=i;
*49184=4;
return 0;}
int q12(){
int i=0;
int l=0;
int aq=0;
int bq=0;
int r=0;
int n=0;
q2();
q2();
n=q1();
r=q9(n);
while(0<=r){
bq=1;
if(aq==0){
if(r!=0){
aq=1;
l=1;}
}
else{
l=l+1;}
i=(i<<4)|r;
q2();
n=q1();
r=q9(n);}
if(bq==0){
q3(3);
return 0;}
if(16<l){
q3(3);
return 0;}
*49192=i;
*49184=4;
return 0;}
int q13(){return qtnumber();}

int q16(int i,int x){

return(i+x-1)&(0-x);}
int qlpeek(){
int n=q1();
while((n==92)&(*49152+1<*49160)){
if(q0(*49152+1)==10){*49152=*49152+2;}
else{if((q0(*49152+1)==13)&(*49152+2<*49160)&(q0(*49152+2)==10)){*49152=*49152+3;}
else{return n;}}
n=q1();}
return n;
}
int qlget(){int n=qlpeek();if(*49152<*49160){q2();}return n;}
int qlput(int out,int at,int byte){
int p=0;int shift=0;
if(out!=0){p=out+(at&(0-8));shift=(at&7)*8;*p=*p|((byte&255)<<shift);}
return at+1;
}
int qlutf(int out,int at,int c){
if(c<=127){return qlput(out,at,c);}
if(c<=2047){at=qlput(out,at,192|(c>>6));}
else{if(c<=65535){at=qlput(out,at,224|(c>>12));}
else{at=qlput(out,at,240|(c>>18));at=qlput(out,at,128|((c>>12)&63));}
at=qlput(out,at,128|((c>>6)&63));}
return qlput(out,at,128|(c&63));
}
int qszlit(){
int start=*49152;int depth=*69672;int groups=0;int n=0;int ch=0;
q4();
while((q1()==40)&(*49176==0)){
if(qcfcharge(1)==0){*69672=depth;return 0;}
groups=groups+1;q2();q4();}
*69672=depth;
if(q1()!=34){*49152=start;return 0;}
n=qlscan(0,34);
if(*49176!=0){return 0;}
while((0<groups)&(q1()==41)&(*49176==0)){q2();q4();groups=groups-1;}
ch=q1();
if((groups!=0)|(ch==91)|(ch==40)|(ch==46)){*49152=start;return 0;}
if(qcfcharge(4)==0){return 0;}
if((qsglimit(2)<=n)|(qsglimit(0)<=n)){q3(13);return 0;}
q14();return n+1;
}
int qlscan(int out,int quote){
int at=0;int c=0;int d=0;int n=0;int value=0;int width=0;int low=0;int high=0;
while(*49176==0){
if(qlget()!=quote){q3(30);return 0;}
c=qlpeek();
while((c!=quote)&(*49176==0)){
if((c==0)|(c==10)|(c==13)|(*49160<=*49152)){q3(30);return 0;}
c=qlget();
if(c==92){
c=qlget();value=0-1;
if((c==39)|(c==34)|(c==63)|(c==92)){value=c;}
if(c==97){value=7;}if(c==98){value=8;}if(c==102){value=12;}
if(c==110){value=10;}if(c==114){value=13;}if(c==116){value=9;}if(c==118){value=11;}
if((48<=c)&(c<=55)){
value=c-48;n=1;
while((n<3)&(48<=qlpeek())&(qlpeek()<=55)){
value=value*8+qlget()-48;n=n+1;}
if(255<value){q3(30);return 0;}
}
if(c==120){
value=0;n=0;d=q9(qlpeek());
while((0<=d)&(*49176==0)){
if((15<value)|((value==15)&(15<d))){q3(30);return 0;}
value=value*16+d;qlget();n=n+1;d=q9(qlpeek());}
if(n==0){q3(30);return 0;}
}
if((c==117)|(c==85)){
width=4;if(c==85){width=8;}n=0;value=0;
while(n<width){d=q9(qlget());if(d<0){q3(30);return 0;}value=value*16+d;n=n+1;}
if((((17<<16)-1)<value)|((55296<=value)&(value<=57343))|((value<160)&(value!=36)&(value!=64)&(value!=96))){q3(30);return 0;}
at=qlutf(out,at,value);value=0-2;
}
if(value==0-1){q3(30);return 0;}if(0<=value){at=qlput(out,at,value);}
}else{
if(128<=c){
width=0;low=128;high=191;
if((194<=c)&(c<=223)){width=1;}
if((224<=c)&(c<=239)){width=2;if(c==224){low=160;}if(c==237){high=159;}}
if((240<=c)&(c<=244)){width=3;if(c==240){low=144;}if(c==244){high=143;}}
if(width==0){q3(30);return 0;}
at=qlput(out,at,c);n=0;
while(n<width){d=qlget();if((d<low)|(high<d)){q3(30);return 0;}
at=qlput(out,at,d);low=128;high=191;n=n+1;}
}else{at=qlput(out,at,c);}
}
c=qlpeek();
}
qlget();
if(quote==39){return at;}
q4();if(qlpeek()!=34){return at;}
}
return 0;
}
int qlliteral(int quote){
if(quote==76){
int wm=0;int ws=0;int wc=0;int wd=0;int wv=0;int wn=0;
int wlow=128;int whigh=191;
while(wm!=9){
if(*49160<=*49152){q3(30);return 0;}
if(qcfcharge(4)==0){return 0;}
wc=q1();q2();
ws=wm;
if(ws==0){if(wc!=76){q3(30);return 0;}wm=1;}
if(ws==1){if(wc!=39){q3(30);return 0;}wm=2;}
if(ws==2){
    if((wc==0)|(wc==10)|(wc==13)|(wc==39)){q3(30);return 0;}
    if(wc==92){wm=3;}
    else{
        if(wc<128){wv=wc;wm=8;}
        else{
            if((wc<194)|(244<wc)){q3(30);return 0;}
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
    if(wm==3){q3(30);return 0;}
}
if(ws==4){
    if(wc==39){wm=9;}
    else{
        if((wc<48)|(55<wc)|(wn>=3)){q3(30);return 0;}
        wv=wv*8+wc-48;wn=wn+1;
    }
}
if((ws==5)|(ws==6)){
    if((ws==5)&(wc==39)&(wn!=0)){wm=9;}
    else{
        wd=q9(wc);
        if((wd<0)|(wv>=(17<<12))){q3(30);return 0;}
        wv=wv*16+wd;
        if(ws==5){wn=1;}
        else{
            wn=wn-1;
            if(wn==0){
                if((wv<160)&(wv!=36)&(wv!=64)&(wv!=96)){q3(30);return 0;}
                wm=8;
            }
        }
    }
}
if(ws==7){
    if((wc<wlow)|(whigh<wc)){q3(30);return 0;}
    wv=wv*64+(wc&63);wn=wn-1;
    wlow=128;whigh=191;
    if(wn==0){wm=8;}
}
if(ws==8){if(wc!=39){q3(30);return 0;}wm=9;}
}
if((wv>=(17<<16))|((55296<=wv)&(wv<=57343))){q3(30);return 0;}
*49456=1;*49192=wv;*49184=4;return 0;
}
int start=*49152;int end=0;int count=qlscan(0,quote);int rec=0;int size=0;int i=0;
if(*49176!=0){return 0;}
end=*49152;
if(quote==39){
if(count!=1){q3(30);return 0;}

rec=73728+*68456-8;if(rec<73728+*49224+8){q3(8);return 0;}
*rec=0;*49152=start;qlscan(rec,quote);*49152=end;
*49456=1;*49192=*rec&255;*49184=4;return 0;
}
size=32+q16(count+1,8);rec=*68456-size;
if(rec<*49224+8){q3(8);return 0;}*68456=rec;rec=73728+rec;
i=0;while(i<size){*(rec+i)=0;i=i+8;}
*rec=*49400;*(rec+8)=count+1;*(rec+16)=0-1;
*49400=rec;*49408=rec;*49152=start;qlscan(rec+32,quote);*49152=end;
*49184=56;return 0;
}





int q14(){
q4();
if(*49176!=0){*49184=0;return 0;}
if(*49160<=*49152){*49184=0;return 0;}
int n=q1();
if(n==76){
    if(*49152+1<*49160){
        if(q0(*49152+1)==39){return qlliteral(76);}
    }
}
if((n==34)|(n==39)){return qlliteral(n);}
if(q5(n)==1){return q8();}
if((48<=n)&(n<=57)){return q13();}
int j=0;
if(n==63){q2();*49184=88;return 0;}if(n==58){q2();*49184=89;return 0;}
if((n==43)|(n==45)|(n==42)|(n==47)|(n==37)|(n==38)|(n==94)|(n==124)|(n==60)|(n==62)){
int next=0;int token=0;next=q0(*49152+1);
if(((n==43)&(next==43))|((n==45)&(next==45))){q2();q2();*49184=86+(n==45);return 0;}
if((next==61)|(((n==60)|(n==62))&(next==n)&(q0(*49152+2)==61))){
if(n==43){token=76;}if(n==45){token=77;}if(n==42){token=78;}if(n==47){token=79;}if(n==37){token=80;}
if((n==60)&(next==n)){token=81;}if((n==62)&(next==n)){token=82;}
if(n==38){token=83;}if(n==94){token=84;}if(n==124){token=85;}
if(token!=0){q2();q2();if((token==81)|(token==82)){q2();}*49184=token;return 0;}
}
}
if(n==40){j=5;}
if(n==41){j=6;}
if(n==123){j=7;}
if(n==125){j=8;}
if(n==59){j=9;}
if(n==44){j=10;}
if(n==46){j=40;}
if(n==126){j=74;}if(n==94){j=75;}
if(n==42){j=11;}
if((n==47)|(n==37)){q2();if(q1()==61){q3(4);*49184=0;return 0;}
*49184=51+(n==37);return 0;}
if(n==38){
q2();j=12;if(q1()==38){q2();j=44;}
*49184=j;return 0;}
if(n==91){j=13;}
if(n==93){j=14;}
if(n==43){q2();if(q1()==43){q3(4);*49184=0;return 0;}*49184=21;return 0;}
if(n==45){
q2();if(q1()==45){q3(4);*49184=0;return 0;}
if(q1()==62){q2();*49184=39;return 0;}
*49184=22;return 0;}
if(n==124){
q2();j=33;if(q1()==124){q2();j=45;}
*49184=j;return 0;}
if(n==61){
q2();
if(q1()==61){q2();j=29;}else{j=20;}
*49184=j;return 0;}
if(n==60){
q2();
n=q1();
if(n==61){q2();j=28;}
else{if(n==60){q2();j=31;}else{j=27;}}
*49184=j;return 0;}
if(n==62){
q2();
if(q1()==62){q2();*49184=32;return 0;}
j=46;if(q1()==61){q2();j=47;}
*49184=j;return 0;}
if(n==33){
q2();
if(q1()==61){q2();*49184=30;return 0;}
*49184=73;return 0;}
if(j!=0){*49184=j;q2();return 0;}
q3(1);*49184=0;return 0;}
int q15(int az,int bl,int bk,int br){
if(bl!=br){
return 0;}
int c=0;
while(c<bl){
if(q0(az+c)!=q0(bk+c)){
return 0;}
c=c+1;}
return 1;}

int q17(int d){if((65535<<16)<=d){q3(16);return 0;}return d+65536;}
int q18(int d){d=qtbare(d);if(((1<<28)<d)&(d<((1<<28)+65536))){return 0;}return 65536<=d;}
int q19(int d){return qtbare(d)-65536;}
int q20(int g,int m){int at=qtlookup(g,m,0);
if(2<=*68480){
if(m==8){if((q0(g+0)==95)&(q0(g+1)==70)&(q0(g+2)==108)&(q0(g+3)==111)&(q0(g+4)==97)&(q0(g+5)==116)&(q0(g+6)==49)&(q0(g+7)==54)){return 16;}}
if(m==5){if((q0(g+0)==102)&(q0(g+1)==108)&(q0(g+2)==111)&(q0(g+3)==97)&(q0(g+4)==116)){return 17;}}
if(m==6){if((q0(g+0)==100)&(q0(g+1)==111)&(q0(g+2)==117)&(q0(g+3)==98)&(q0(g+4)==108)&(q0(g+5)==101)){return 18;}}
if(m==9){if((q0(g+0)==95)&(q0(g+1)==70)&(q0(g+2)==108)&(q0(g+3)==111)&(q0(g+4)==97)&(q0(g+5)==116)&(q0(g+6)==49)&(q0(g+7)==50)&(q0(g+8)==56)){return 19;}}
}
if(at!=0){if((*(at+24)==1)){return *(at+32);}}return 0;}
int q21(int g,int m,int d){return qtbind((g<<8)|m,1,d);}
int q23(int g,int m,int kind){int tag=qtlookup(g,m,1);int i=*49272;int at=0;
if(tag!=0){if(m!=0){if(*(tag+40)==*49528){if(*(tag+24)!=(4+kind*3)){q3(10);return 0-1;}return *(tag+32);}}}
if(qsdir(17)<=i){q3(8);return 0-1;}at=qsdir(16)+i*48;*at=g;*(at+8)=m;*(at+16)=*49280;
*(at+24)=0;*(at+32)=0;*(at+40)=1|(kind<<34);*49272=i+1;if(m!=0){qtbind((g<<8)|m,(4+kind*3),i);}return i;}
int q24(int d){
d=qtbare(d);if(qtint(d)==1){int bits=qtbits(d);if(bits<=8){return 1;}if(bits==16){return 2;}return 8;}
if((16<=d)&(d<=19)){return 2<<(d-16);}

if(((4096<<16)<d)&(d<(4097<<16))){return d-(4096<<16);}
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
if((65536<=d)){
ar=16;
}
if(((100<=d)&(d<4196))){
if((d-100)==*(49360)){return 0;}
a=(qsdir(16)+((d-100)*48));
ar=*((a+32));
}
return ar;
}
int q25(int d){
d=qtbare(d);if(qtint(d)==1){int bits=qtbits(d);if(bits<=8){return 1;}if(bits==16){return 2;}return 8;}
if((16<=d)&(d<=19)){return 2<<(d-16);}

if(((4096<<16)<d)&(d<(4097<<16))){return 1;}
int x=0;
int a=0;
x=0;
a=0;
x=1;
if((d==1)){
x=8;
}
if((65536<=d)){
x=16;
}
if(((100<=d)&(d<4196))){
a=(qsdir(16)+((d-100)*48));
x=*((a+40))&65535;
}
return x;
}
int q26(){int base=qtspec(0);*49536=base;return qtdeclarator(base);}
int qbflayout(int g,int m,int d,int width){
int sb=qsdir(16)+*49360*48;int n=*(sb+24);int pos=*49280;int size=q24(d);int al=q25(d);int start=0;int shift=0;int prev=0;int bits=0;int last=0;int i=0;int a=0;int limit=qsglimit(0);
if(((*68480<2)|(qtint(d)==0))|(qtbare(d)==15)|(width<0)|(qtbits(d)<width)|((width==0)&(m!=0))|((*(sb+40)&(1<<34))!=0)){q3(13);return 0;}
if(qsdir(21)<=pos){q3(8);return 0;}
while(i<n){a=qsdir(20)+(*(sb+16)+i)*40;if((m!=0)&(q15(g,m,*a,*(a+8))==1)){q3(10);return 0;}i=i+1;}
if(limit<*(sb+32)){q3(13);return 0;}
start=*(sb+32)+((0-*(sb+32))&(al-1));
if((n!=0)&(width!=0)){prev=qsdir(20)+(*(sb+16)+n-1)*40;last=*(prev+32);bits=(last&127)+((last>>7)&63);
if(((last&(1<<31))!=0)&((last&127)!=0)&(qtrank(*(prev+16))==qtrank(d))&(q24(*(prev+16))==size)&(bits+width<=size*8)){start=*(prev+24);shift=bits;}}
if(width==0){if(limit<start){q3(13);return 0;}*(sb+32)=start;}else{if(shift==0){if((limit<start)|(limit-start<size)){q3(13);return 0;}*(sb+32)=start+size;}}
a=qsdir(20)+pos*40;*a=g;*(a+8)=m;*(a+16)=d;*(a+24)=start;*(a+32)=(1<<31)|(shift<<7)|width;
*49280=pos+1;*(sb+24)=n+1;if((*(sb+40)&65535)<al){*(sb+40)=(*(sb+40)&(0-65536))|al;}*(sb+40)=*(sb+40)|(1<<37);return 0;}
int qbfpromote(int packed){int d=packed&((1<<32)-1);int width=(packed>>34)&127;if((qtbare(d)==10)&(width<64)){return 1;}return qtpromote(d);}
int qbfkind(int packed){int d=packed&((1<<32)-1);return ((packed>>34)&8191)|(q24(d)<<13)|((qtunsigned(d)==0)<<17)|((qtbare(d)==5)<<18);}
int qbfread(int packed){q35(q33(38,2,4,0));q37(qbfkind(packed));q35(q32(22,5,0,0));q35(q32(22,6,0,0));q35(q32(22,7,0,0));q35(q32(22,1,0,7));q35(q32(22,0,0,33));q35(q34(57));q35(q33(10,4,0,0));return qbfpromote(packed);}
int qbfstore(int packed,int slot){int d=packed&((1<<32)-1);int value=qcfsave(12);q37(qbfkind(packed));qcfload(6,12,value);q35(q32(22,5,0,0));q35(q32(22,7,0,0));qcfload(2,q17(d),slot);q35(q32(22,1,0,8));q35(q32(22,0,0,33));q35(q34(57));q35(q33(10,4,0,0));return qbfpromote(packed);}
int qbfapply(int packed,int slot,int op,int rightpost){
int d=packed&((1<<32)-1);int left=qbfpromote(packed);int right=rightpost&((1<<32)-1);int post=rightpost>>32;int common=qtcommon(left,right);int flags=0;int value=qcfsave(12);
if((op==31)|(op==32)){common=left;}flags=qtunsigned(common)|(post<<1);
q37(qbfkind(packed));qcfload(6,12,value);qcfload(2,q17(d),slot);
q35(q32(22,5,0,op));q35(q32(22,7,0,flags));q35(q32(22,1,0,9));q35(q32(22,0,0,33));q35(q34(57));q35(q33(10,4,0,0));return left;}
int qbfrow(int field,int offset,int rec){int e=*(field+32);if(*(field+8)!=0){qurow(rec,offset,q24(*(field+16)));qukind(rec,7+((e&8191)<<8));}return 0;}
int q27(int g,int m,int d,int e){
int array=0;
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

if((1<<30)<=e){array=(1<<30);e=e-(1<<30);}
i=*49360;
sb=qsdir(16)+i*48;
f=*(sb+24);
az=*(sb+16);
c=0;
a=0;
while(c<f){
a=qsdir(20)+(az+c)*40;
if((m!=0)&(q15(g,m,*a,*(a+8))==1)){
q3(10);
return 0;}
c=c+1;}
ba=*49280;
if(qsdir(21)<=ba){
q3(8);
return 0;}
al=q25(d);
sz=q24(d);
if((sz==0)|(e<=0)|(qsglimit(2)<e)){
q3(13);
return 0;}
s=q16(*(sb+32),al);if((*(sb+40)&(1<<34))!=0){s=0;}
if(qsglimit(0)<s+sz*e){
q3(13);
return 0;}
a=qsdir(20)+ba*40;
*a=g;
*(a+8)=m;
*(a+16)=d;
*(a+24)=s;
*(a+32)=e+array;
*49280=ba+1;
*(sb+24)=f+1;
if((*(sb+40)&(1<<34))==0){*(sb+32)=s+sz*e;}else{if(*(sb+32)<sz*e){*(sb+32)=sz*e;}}
if((*(sb+40)&65535)<al){*(sb+40)=(*(sb+40)&(0-65536))|al;}
return 0;}
int q28(int g,int m,int kind){
int i=q23(g,m,kind);int old=*49360;int sb=0;int base=0;int d=0;int ns=0;int nl=0;int e=0;int depth=1;int before=0;int copy=0;int target=0;int field=0;int width=0;int named=0;
if(i<0){return 0;}sb=qsdir(16)+i*48;
if((*(sb+24)!=0)|(*49184!=7)){q3(10);return 0;}
*49360=i;*(sb+16)=*49280;q14();
while((*49184!=8)&(*49176==0)){before=*49280;base=qtspec(0);
if(before!=*49280){
if(qsdir(21)-*49280<*(sb+24)){q3(8);return 0;}
copy=0;target=*49280;
while(copy<*(sb+24)){field=0;while(field<40){*(qsdir(20)+(target+copy)*40+field)=*(qsdir(20)+(*(sb+16)+copy)*40+field);field=field+8;}copy=copy+1;}
*49280=target+copy;*(sb+16)=target;}

while((base!=0)&(*49176==0)){field=qtalloc(16);if(field==0){return 0;}ns=0;nl=0;d=base;if(*49184!=89){d=qadecl(base,0,field);ns=*field;nl=*(field+8);}e=1;qarehome(sb);
if(nl!=0){named=named+1;}
if(*49184==89){q14();int wu=*49424;int wi=*49488;if(*49576==2){*49424=0;*49488=0;}width=qtice(1);*49424=wu;*49488=wi;if(*49176!=0){return 0;}qbflayout(ns,nl,d,width);}else{if(nl==0){q3(10);return 0;}q27(ns,nl,d,e);}
if(*49184==9){q14();base=0;}else{if(*49184!=10){q3(10);return 0;}q14();}
}
}
if((*49184!=8)|(named==0)){q3(13);return 0;}q14();*(sb+32)=q16(*(sb+32),*(sb+40)&65535);ns=0;
while(ns<*(sb+24)){d=qtbare(*(qsdir(20)+(*(sb+16)+ns)*40+16));
if((100<=d)&(d<4196)){nl=(((*(qsdir(16)+(d-100)*48+40))>>16)&65535)+1;if(depth<nl){depth=nl;}}ns=ns+1;}
if((qsglimit(0)<*(sb+32))|(qsglimit(4)<depth)){q3(13);return 0;}
*(sb+40)=*(sb+40)|(depth<<16);*49360=old;return i;}

int q29(int g,int m,int value){return qtbind((g<<8)|m,3,value);}
int q30(int g,int m){int at=qtlookup(g,m,0);*49496=0;if(at!=0){if((*(at+24)==3)){*49496=1;return *(at+32);}}return 0;}
int q31(int g,int m){int value=0;int ns=0;int nl=0;int first=1;int explicit=0;
if(m!=0){qtbind((g<<8)|m,5,1);}if(*49184!=7){q3(10);return 0;}q14();
while((*49184!=8)&(*49176==0)){
if(*49184!=3){q3(10);return 0;}ns=*49200;nl=*49208;q14();explicit=*49184==20;
if(explicit==1){q14();value=qtice(1);if((qtunsigned(*49480)==1)&(value<0)){q3(33);return 0;}}
else{if(first==0){value=qtfold(22|(1<<8),value,0-1);}}
q29(ns,nl,value);first=0;
if(*49184==10){q14();}else{if(*49184!=8){q3(10);return 0;}}}
if((first==1)|(*49184!=8)){q3(10);return 0;}q14();return 0;}
int q32(int u,int bg,int ag,int bw){

return(u<<26)|(bg<<22)|(ag<<18)|((bw<<46)>>46);}
int q33(int u,int bg,int o,int am){

return(u<<26)|(bg<<22)|(o<<18)|(am<<14);}
int q34(int u){

return u<<26;}
int q35(int ao){int c=*49224;
if(*49176!=0){return 0;}
if((c<0)|((c&3)!=0)|(*68456<4)|(*68456-4<c)){q3(8);return 0;}
ankastore32(73728+c,ao);*49224=c+4;return 0;}
int qpatch(int c,int ao){
int end=*49224;
if(*49176!=0){return 0;}
if((c<0)|((c&7)!=0)|(end<8)|(*68456<end)|(*68472<end)){q3(4);return 0;}
if(end-8<c){q3(4);return 0;}
*(73728+c)=ao;
return 1;
}
int qipatch(int c,int ao){int end=*49224;
if(*49176!=0){return 0;}
if((c<0)|((c&3)!=0)|(end<4)|(*68456<end)|(*68472<end)|(end-4<c)){q3(4);return 0;}
ankastore32(73728+c,ao);return 1;}
int qiget(int c){return ankaload32(73728+c);}

int q36(int c,int y){int v=(y>>2)-(c>>2);
if((y<112)|((y&3)!=0)|(v<(0-(1<<21)))|((1<<21)-1<v)){q3(35);return 0;}
int op=qiget(c)>>26;if((op!=47)&(op!=50)){q3(35);return 0;}
return qipatch(c,(op<<26)|((v<<42)>>42));}
int q37(int i){
if(((0-131071-1)<=i)&(i<=131071)){
q35(q32(22,4,0,i));
return 0;}
int c=0;
int ak=0;
int bb=0;
q35(q32(22,4,0,0));
q35(q32(22,5,0,4));
while(c<16){
q35(q33(6,4,4,5));
ak=(15-c)*4;
bb=(i>>ak)&15;
q35(q32(22,0,0,bb));
q35(q33(4,4,4,0));
c=c+1;}
return 0;}
int q60(int d,int e){
int n=*68512;
if((1<<17)<=n){q3(36);return 0;}
int z=q24(d)*e;
int length=z;
if(z==0){q3(9);return 0;}
int a=q25(d);
if(z<8){z=8;}
int end=q16(*49296+z,a);
if(qsglimit(1)<q16(end+16,16)){q3(13);return 0;}
*49296=end;
int r=*68456-48;
if(r<*49224+8){q3(8);return 0;}
*68456=r;
int at=73728+r;
*at=n;
*(at+8)=*68504;
*(at+16)=0-end;
*(at+24)=length;
*(at+32)=a;
*(at+40)=1+q18(d)*(e==1)*2;
*68504=at;
*68512=n+1;
return n;}
int q61(int reg,int d,int slot){

qtregconvert(reg,d);
q35(q32(45,8,0,slot));
if(q18(d)==1){q35(q32(41,reg,8,0));}
else{q35(q33(43,reg,8,0)+qtwidth(d));
if(qtbare(d)==19){q35(q32(22,12,0,8));q35(q33(39,8,8,12));q35(q33(43,reg+1,8,0)+3);}}
return 0;}
int q62(int reg,int d,int slot){

q35(q32(45,8,0,slot));
if(q18(d)==1){q35(q32(40,reg,8,0));}
else{q35(q33(42,reg,8,0)+qtwidth(d));
if(qtbare(d)==19){q35(q32(22,12,0,8));q35(q33(39,8,8,12));q35(q33(42,reg+1,8,0)+3);}}
qtregconvert(reg,d);
return 0;}
int q38(int g,int m){
int e=0;
int c=0;
int a=0;

e=*49240;
c=0;
a=0;
while(c<e){
a=(*73224)+c*80;
if(q15(g,m,*a,*(a+8))==1){
return c;}
c=c+1;}
return 0-1;}
int qparam(int a,int c){return *(*(a+48)+c*32);}
int q39(int a,int w,int k){
int c=0;

if(qtbare(*(a+32))!=qtbare(w)){
return 0;}
if((*(a+40)!=k)|(*(a+56)!=*69840)){
return 0;}
c=0;
while(c<k){
if(qtbare(qparam(a,c))!=qtbare(*(*69832+c*32))){
return 0;}
c=c+1;}
return 1;}
int q40(int g,int m,int aw,int y){
int w=0;
int k=0;
int fi=0;
int a=0;
int e=0;
int c=0;
int val=0;
int old=0;

w=*49344;
k=*49352;
fi=q38(g,m);
a=0;
if(0<=fi){
a=(*73224)+fi*80;
if(q39(a,w,k)==0){
q3(11);
return fi;}
if(aw==1){
if(*(a+24)==1){
q3(5);
return fi;}
*(a+24)=1;
*(a+48)=*69832;
*(a+16)=y;}
return fi;}
e=*49240;
if(*73232<=e){
q3(28);
return 0;}
val=qfnmake(w,*69832,k*2+*69840);
if(*49176!=0){return 0;}
a=(*73224)+e*80;
if(*70040!=0){
if((e>=*70040)|(*a!=g)|(*(a+8)!=m)){q3(10);return 0;}
*(a+72)=*(a+72)&64;}
else{*(a+72)=0;}
*a=g;
*(a+8)=m;
*(a+16)=y;
*(a+24)=aw;
*(a+32)=w;
*(a+40)=k;
*(a+48)=*69832;*(a+56)=*69840;*(a+64)=val;
*49240=e+1;return e;}
int q41(int c,int fi){
int e=0;
int c6=0;
int a=0;

if((*49424!=0)|(*49176!=0)){return 0;}
e=*49248;
if(*73248<=e){
q3(28);
return 0;}
c6=(*73224)+fi*80;
if(*(c6+24)==0){
*(c6+24)=2;}
a=(*73240)+e*32;
*a=c;
*(a+8)=fi;
*49248=e+1;
return 0;}
int qcsiname(int ns,int nl){
if((nl!=17)&(nl!=18)){return 0;}
if(((q0(ns+0)==95)&(q0(ns+1)==95)&(q0(ns+2)==97)&(q0(ns+3)==110)&(q0(ns+4)==107)&(q0(ns+5)==97)&(q0(ns+6)==95)&(q0(ns+7)==99)&(q0(ns+8)==50)&(q0(ns+9)==51)&(q0(ns+10)==95))==0){return 0;}
if(nl==17){if((q0(ns+11)==109)&(q0(ns+12)==101)&(q0(ns+13)==109)&(q0(ns+14)==99)&(q0(ns+15)==104)&(q0(ns+16)==114)){return 1;}}
if(nl==17){if((q0(ns+11)==115)&(q0(ns+12)==116)&(q0(ns+13)==114)&(q0(ns+14)==99)&(q0(ns+15)==104)&(q0(ns+16)==114)){return 2;}}
if(nl==18){if((q0(ns+11)==115)&(q0(ns+12)==116)&(q0(ns+13)==114)&(q0(ns+14)==114)&(q0(ns+15)==99)&(q0(ns+16)==104)&(q0(ns+17)==114)){return 2;}}
if(nl==17){if((q0(ns+11)==115)&(q0(ns+12)==116)&(q0(ns+13)==114)&(q0(ns+14)==115)&(q0(ns+15)==116)&(q0(ns+16)==114)){return 3;}}
if(nl==18){if((q0(ns+11)==115)&(q0(ns+12)==116)&(q0(ns+13)==114)&(q0(ns+14)==112)&(q0(ns+15)==98)&(q0(ns+16)==114)&(q0(ns+17)==107)){return 3;}}
return 0;}
int q42(int bh,int ae){
int to=0;int from=0;int tq=0;int fq=0;
if((qtint(bh)==1)&(qtint(ae)==1)){return 1;}
bh=qtbare(bh);ae=qtbare(ae);
if(bh==5){if(q18(ae)==1){return qbooltruth(ae);}}
if(bh==ae){return 1;}
if((q18(bh)==1)&(q18(ae)==1)){
to=q19(bh);from=q19(ae);tq=qtqual(to);fq=qtqual(from);
if((fq&tq)!=fq){return 0;}
to=qtbare(to);from=qtbare(from);
if(qacompat(to,from)==1){return 1;}
if(((to==3)|(from==3))&(qctype(bh)==0)&(qctype(ae)==0)){return 1;}return 0;
}
if((q18(bh)==1)&(qtint(ae)==1)&(*49368==1)){if(2<=*68480){q35(q32(22,5,0,0));}return 1;}return 0;
}
int q43(int g,int m,int d,int e){
int vc=0;
int array=0;
int c=0;
int a=0;
int slot=0;
int sz=0;
int al=0;
int aj=0;
int bi=0;

array=0;
if((1<<30)<=e){array=1;e=e-(1<<30);}
vc=*49288;
qtbind((g<<8)|m,2,vc);if(*49176!=0){return 0;}
c=0;
a=0;

if(qsdir(9)<=vc){
q3(8);
return 0;}
if((d==3)|(e<=0)){
q3(9);
return 0;}
if(qsglimit(2)<e){
q3(13);
return 0;}
if(2<=*68480){

slot=q60(d,e);qcfdecl(slot);
a=qsdir(8)+vc*40;
*a=g;*(a+8)=m;*(a+16)=d;*(a+24)=slot;*(a+32)=e+array*(1<<30);
*49288=vc+1;
return slot;}
sz=q24(d)*e;
al=q25(d);
aj=q16(*49296,al);
bi=sz;
if(bi<8){
bi=8;}
aj=aj+bi;
if(qsglimit(1)<aj){
q3(13);
return 0;}
*49296=aj;
a=qsdir(8)+vc*40;
*a=g;
*(a+8)=m;
*(a+16)=d;
*(a+24)=0-aj;
*(a+32)=e+array*(1<<30);
*49288=vc+1;
return 0-aj;}
int q44(int g,int m){int at=qtlookup(g,m,0);if(at!=0){if(*(at+24)==2){return *(at+32);}}return 0-1;}
int q45(int vi){
int a=qsdir(8)+vi*40;int d=*(a+16);int e=*(a+32);int slot=*(a+24);
if(2<=*68480){q35(q32(45,4,0,slot));}else{q35(q32(16,4,13,slot));}
if(1<e){d=qamake(d,e&((1<<30)-1));}
return d|(1<<33)|((vi+1)<<48);
}
int q46(int s,int d){
qtconvert(d);


if(2<=*68480){return q61(4,d,s);}
q35(q32(qtrawop(d,1),4,13,s));
return 0;}
int qbooltruth(int d){
if(*49176!=0){return 0;}
if((qtint(d)==0)&(q18(d)==0)){q3(9);return 0;}
if((2<=*68480)&(q18(d)==1)){
q35(q33(4,12,4,5));q35(q32(21,0,12,0));
}else{q35(q32(21,0,4,0));}
q35(q32(22,4,0,0));
q35((48<<26)|2);
q35(q32(22,4,0,1));
if(*49176!=0){return 0;}
return 1;
}
int qboolpatch(int c,int cond,int target){
int end=*49224;
int v=0;
if(*49176!=0){return 0;}
if((end<4)|(c<0)|((c&3)!=0)|((cond!=0)&(cond!=1))){q3(4);return 0;}
if((end-4<c)|(target<c+4)|(end<target)|((target&3)!=0)){q3(4);return 0;}
v=(target-c)>>2;
if(((1<<21)-1)<v){q3(4);return 0;}
return qipatch(c,((48<<26)|(cond<<22)|v));
}
int qubool(int d){int done=0;if(qtbare(d)!=5){return 0;}q35(q32(21,0,4,1));done=qcfbranch(8);q35(q32(22,6,0,0));q35(q32(22,7,0,0));q35(q33(42,4,6,0));qcfpatch(done,*49224);return 0;}
int qvalue(int packed){
int d=packed&((1<<32)-1);
if(((1<<28)<d)&(d<((1<<28)+65536))){return q17(2);}
if(*49176!=0){return 0;}if((packed&(1<<47))!=0){qcfaccess(((packed>>48)&65535),0);return qbfread(packed);}
if(qaarray(d)==1){if(2<=*68480){qsgview(0,q24(d));}return q17(qaelem(d));}
if((qctype(d)!=0)&(q18(d)==0)){return q17(d);}
if((((packed>>33)&1))==0){return d;}
if((100<=qtbare(d))&(qtbare(d)<4196)){return d;}
if((qtint(d)==0)&(q18(d)==0)&((qtbare(d)<16)|(19<qtbare(d)))){q3(9);return 0;}
if(2<=*68480){
if(q18(d)==1){q35(q32(40,4,4,0));}
else{if(qtbare(d)==19){q35(q32(22,12,0,8));q35(q33(39,8,4,12));q35(q33(42,4,4,0)+3);q35(q33(42,5,8,0)+3);}else{q35(q33(42,4,4,0)+qtwidth(d));}}
}else{q35(q32(qtrawop(d,0),4,4,0));}
qcfaccess(((packed>>48)&65535),0);qubool(d);qtconvert(d);return qtbare(d);
}

int qfptr(int at,int mode){
int slot=0;int type=q17(3-mode);
if(mode==0){if((q18(at)==0)&((qtint(at)==0)|(*49368!=1))){q3(9);return 0;}}
else{if((at!=q17(2))&((qtint(at)==0)|(*49368!=1))){q3(9);return 0;}}
if(qtint(at)==1){q35(q32(22,5,0,0));}
slot=q60(type,1);q61(4,type,slot);return slot;
}
int qfemit(int j,int t2,int t3){
if(j==49){q62(4,q17(2),t2);q62(6,1,t3);q35(q32(22,7,0,0));}
else{q35(q32(22,4,0,0));q35(q32(22,5,0,0));}
q35(q32(22,0,0,26+(j==49)));q35(q34(57));
if(j==48){q35(q33(38,4,0,0));return q17(3);}
q35(q33(10,4,0,0));return 1;

}


int qlemit(int rec){
if(65536<=*(rec+8)){q3(30);return 0;}
if(*49424!=0){return (1<<28)+*(rec+8);}
if(*68480<2){q3(9);return 0;}
q35(q32(22,0,0,29));*(rec+16)=*49224-112;*49416=*49416+1;
q35(q34(57));q35(q33(38,4,0,0));
return (1<<28)+*(rec+8);
}
int qsgscale(int size){
q35(q33(10,10,12,0));q37(size);q35(q33(11,12,10,4));
q35(q33(12,0,12,4));q35(q33(9,0,0,10));q35((48<<26)|3);
q35(q32(22,0,0,0));q35(q33(39,4,0,12));
q35(q33(39,4,6,12));return 0;
}
int qsgview(int offset,int length){
q35(q33(38,2,4,0));
q37(offset);q35(q33(10,12,4,0));q37(length);q35(q33(10,6,4,0));
q35(q33(10,4,12,0));q35(q32(22,5,0,0));q35(q32(22,7,0,0));
q35(q32(22,1,0,1));q35(q32(22,0,0,33));q35(q34(57));q35(q33(38,4,0,0));return 0;
}
int qsgmember(int packed){
int qual=0;int temporary=0;int parent=0;int selected=0;

int d=packed&((1<<32)-1);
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
while(((*(49184)==39)|(*(49184)==40))&(*(49176)==0)){
token=*(49184);
if(token==39){
d=qvalue(packed);
if(q18(d)==0){q3(9);return 0;}
d=q19(d);
}
qual=qtqual(d);d=qtbare(d);
if((d<100)|(4196<=d)){q3(9);return 0;}
if((token==40)&(((((packed>>33)&1))&1)!=1)){temporary=1;}
sb=qsdir(16)+(d-100)*48;
size=q24(d);
if(size==0){q3(9);return 0;}
q14();
if(*(49184)!=3){q3(4);return 0;}
name=*(49200);length=*(49208);
count=*((sb+24));index=0;found=0;
while(index<count){
field=qsdir(20)+(*((sb+16))+index)*40;
if(q15(name,length,*field,*(field+8))==1){found=field;}
index=index+1;
}
if(found==0){q3(9);return 0;}
parent=d;selected=(found-qsdir(20)-*(sb+16)*40)/40;d=qtwith(*((found+16)),qual);offset=*((found+24));array=*((found+32));
width=q24(d)*(array&((1<<30)-1));if((array&(1<<31))!=0){width=q24(d);}
if((width<=0)|(offset<0)|(size<offset)|(size-offset<width)){q3(9);return 0;}
if(quunion(parent)==1){quview(parent,selected);}else{qsgview(offset,width);}
q14();
if((array&(1<<31))!=0){packed=d|(1<<33)|((8192|(array&8191))<<34);if(temporary==1){return qvalue(packed);}return packed;}
if(1<array){d=qamake(d,array&((1<<30)-1));}packed=d|(1<<33);
}
if(temporary==1){if((*49576!=0)&(qaarray(d)==1)){return d;}return qvalue(packed);}return packed;
}
int qsgfield(int d,int index){
int rec=qsdir(16)+(d-100)*48;
if((d<100)|(4196<=d)|(index<0)|(*(rec+24)<=index)|(q24(d)==0)){q3(9);return 0;}
return qsdir(20)+(*(rec+16)+index)*40;
}
int qsgfind(int d,int name){
int i=0;int rec=0;int count=0;
if((d<100)|(4196<=d)|(qaarray(d)==1)){q3(9);return 0;}
count=*(qsdir(16)+(d-100)*48+24);
while((i<count)&(*49176==0)){
rec=qsgfield(d,i);
if(q15(name>>8,name&255,*rec,*(rec+8))==1){return i;}
i=i+1;
}
q3(9);return 0;
}


int quchoice(int r,int d,int offset){if(r==0){return 0;}int n=(*(r+128));while(n!=0){if((*(n+8)==d)&(*(n+16)==offset)){return (*(n+24));}n=(*(n));}return 0;}
int quchoose(int r,int packed,int offset){int d=packed&((1<<32)-1);int member=packed>>32;int n=(*(r+128));int found=0;while(n!=0){if((*(n+8)==d)&(*(n+16)==offset)){found=n;}n=(*(n));}if(found==0){found=qtalloc(32);if(found==0){return 0;}*(found)=(*(r+128));*(r+128)=found;*(found+8)=d;*(found+16)=offset;}*(found+24)=member;return 0;}
int quinit(int slot,int packed,int offset){int d=packed&((1<<32)-1);int index=packed>>32;int field=qsgfield(d,index);int temp=0;q62(4,q17(3),slot);qsgview(offset,q24(d));quview(d,index);temp=q60(q17(3),1);q61(4,q17(3),temp);qsgcopy(temp,(*(field+16))|((*(field+32))<<32),0-1);return temp;}

int quunion(int d){d=qtbare(d);if((d<100)|(4196<=d)){return 0;}return ((*(qsdir(16)+(d-100)*48+40))&(1<<34))!=0;}
int quhas(int d){int i=0;int f=0;d=qtbare(d);if(q18(d)==1){return 0;}if(quunion(d)==1){return 1;}if((d<100)|(4196<=d)){return 0;}while(i<(*(qsdir(16)+(d-100)*48+24))){f=qsgfield(d,i);if(quhas((*(f+16)))==1){return 1;}i=i+1;}return 0;}
int qukind(int rec,int kind){if(rec!=0){*(rec+40+(*49432-1)*24)=kind;}return 0;}
int qurow(int rec,int offset,int length){int at=0;if(qsglimit(3)<=(*(49432))){q3(13);return 0;}if(rec!=0){at=rec+24+(*(49432))*24;*(at)=offset;*(at+8)=length;*(at+16)=0;}*(49432)=(*(49432))+1;return 0;}
int qucis(int d,int pair){
int a=qsgfield(d,pair&65535);int b=qsgfield(d,pair>>16);int i=0;int na=0;int nb=0;int size=0;int x=0;int y=0;int e=0;int off=0;int end=0;int j=0;int finish=0;
a=qtbare(*(a+16));b=qtbare(*(b+16));if((a<100)|(4196<=a)|(b<100)|(4196<=b)|(quunion(a)==1)|(quunion(b)==1)|(qaarray(a)==1)|(qaarray(b)==1)){return 0;}
na=*(qsdir(16)+(a-100)*48+24);nb=*(qsdir(16)+(b-100)*48+24);
while((i<na)&(i<nb)){
x=qsgfield(a,i);y=qsgfield(b,i);
if((*(x+24)!=*(y+24))|(*(x+32)!=*(y+32))|(qacompat(*(x+16),*(y+16))==0)|(q25(*(x+16))!=q25(*(y+16)))){return size;}
e=*(x+32);if((e&(1<<31))==0){size=*(x+24)+q24(*(x+16))*(e&((1<<30)-1));i=i+1;}
else{if((e&127)==0){i=i+1;}else{
off=*(x+24);end=off+q24(*(x+16));j=i;finish=0;
while((j<na)&(j<nb)&(finish==0)){
x=qsgfield(a,j);y=qsgfield(b,j);
if(((*(x+32)&(1<<31))==0)|((*(x+32)&127)==0)|(*(x+24)!=off)){finish=1;}
else{if((*(y+24)!=off)|(*(x+32)!=*(y+32))|(qacompat(*(x+16),*(y+16))==0)|((*(x+8)==0)!=(*(y+8)==0))){return size;}j=j+1;}}
if(j<na){x=qsgfield(a,j);if(((*(x+32)&(1<<31))!=0)&((*(x+32)&127)!=0)&(*(x+24)==off)){return size;}}
if(j<nb){y=qsgfield(b,j);if(((*(y+32)&(1<<31))!=0)&((*(y+32)&127)!=0)&(*(y+24)==off)){return size;}}
size=end;i=j;
}}
}return size;}
int qushape(int packed,int offset,int rec){
int d=qtbare(packed&((1<<32)-1));int e=(packed>>32)&((1<<30)-1);int i=0;int j=0;int k=0;int n=0;int f=0;int size=q24(d);int u=0;int prefix=0;
*(49448)=(*(49448))+1;if((qsglimit(4)<(*(49448)))|(size<=0)|(e<=0)|(qsglimit(2)<e)){q3(13);return 0;}
if(qaarray(d)==1){while((i<e)&(*(49176)==0)){qushape(qaelem(d)|(qacount(d)<<32),offset+i*size,rec);i=i+1;}}
else{if((100<=d)&(d<4196)){n=(*(qsdir(16)+(d-100)*48+24));u=quunion(d);
while((i<e)&(*(49176)==0)){if(u==1){qurow(rec,offset+i*size,size);qukind(rec,2+(quchoice(*70128,d,offset+i*size)<<8));}j=0;
while((j<n)&(*(49176)==0)){f=qsgfield(d,j);if(u==1){qurow(rec,offset+i*size,(q24((*(f+16)))*((*(f+32))&((1<<30)-1))));qukind(rec,3);}
if((*(f+32)&(1<<31))!=0){qbfrow(f,offset+i*size+*(f+24),rec);}else{qushape((*(f+16))|((*(f+32))<<32),offset+i*size+(*(f+24)),rec);}if(u==1){qurow(rec,0,0);qukind(rec,4);}j=j+1;}
if(u==1){j=0;while(j<n){k=j+1;while(k<n){prefix=qucis(d,j|(k<<16));if(0<prefix){qurow(rec,j,k);qukind(rec,6+(prefix<<8));}k=k+1;}j=j+1;}qurow(rec,0,0);qukind(rec,5);}i=i+1;}
}else{n=1;if(q18(d)==1){n=e;}while((i<n)&(*(49176)==0)){f=size*e;if(q18(d)==1){f=16;}qurow(rec,offset+i*size,f);qukind(rec,q18(d)==1);i=i+1;}}}
*(49448)=(*(49448))-1;return 0;}
int quview(int d,int member){int slot=q60(q17(3),1);int rec=0;q61(4,q17(3),slot);rec=qsgdesc(d,1);if((*(49176))!=0){return 0;}qlemit(rec);q35(q33(38,6,4,0));q62(2,q17(3),slot);q37(member);q35(q32(22,5,0,0));q35(q32(22,1,0,6));q35(q32(22,0,0,33));q35(57<<26);q35(q33(38,4,0,0));return 0;}

int qsgshape(int packed,int offset,int rec){
int d=qtbare(packed&((1<<32)-1));int e=(packed>>32)&((1<<30)-1);
int i=0;int j=0;int n=0;int field=0;int size=q24(d);int at=0;
*49448=*49448+1;
if((qsglimit(4)<*49448)|(size<=0)|(e<=0)|(qsglimit(2)<e)){q3(13);return 0;}
if((100<=d)&(d<4196)){
n=*(qsdir(16)+(d-100)*48+24);
while((i<e)&(*49176==0)){
j=0;while((j<n)&(*49176==0)){
field=qsgfield(d,j);
if((*(field+32)&(1<<31))!=0){qbfrow(field,offset+i*size+*(field+24),rec);}else{qsgshape(*(field+16)|((*(field+32))<<32),offset+i*size+*(field+24),rec);}j=j+1;
}i=i+1;}
}else{
n=1;if(q18(d)==1){n=e;}
while((i<n)&(*49176==0)){
if(qsglimit(3)<=*49432){q3(13);return 0;}
if(rec!=0){
at=rec+24+*49432*24;*at=offset+i*size;
*(at+8)=size*e;if(q18(d)==1){*(at+8)=16;}
*(at+16)=q18(d)==1;
}
*49432=*49432+1;i=i+1;
}
}
*49448=*49448-1;return 0;
}
int qsgdesc(int d,int e){
int count=0;int length=0;int size=0;int rec=0;int i=0;
*49432=0;*49448=0;if(quhas(d)==1){qushape(d|(e<<32),0,0);}else{qsgshape(d|(e<<32),0,0);}count=*49432;
if(*49176!=0){return 0;}
length=25+count*24;size=32+q16(length,8);
if((65535<length)|(*68456-*49224<size+8)){q3(8);return 0;}
*68456=*68456-size;rec=qsdir(32)+*68456;
while(i<size){*(rec+i)=0;i=i+8;}
*rec=*49400;*(rec+8)=length;*(rec+16)=0-1;*49400=rec;
*49432=0;*49448=0;if(quhas(d)==1){qushape(d|(e<<32),0,rec+32);}else{qsgshape(d|(e<<32),0,rec+32);}
*(rec+32)=135;if(quhas(d)==1){*(rec+32)=142;}*(rec+40)=q24(d)*(e&((1<<30)-1));*(rec+48)=count;
return rec;
}
int qaplane(int d){
int bare=qtbare(d);
if((100<=bare)&(bare<4196)){return 65539;}return d;}
int qapcopy(int d,int slot){
int src=0;int dst=0;
d=qtbare(d);
src=q60(65539,1);if(*49176!=0){return 0;}
q61(4,65539,src);
if(slot<0){slot=q60(d,1);if(*49176!=0){return 0;}}
q35(q32(45,2,0,slot));q37(q24(d));q35(q32(22,6,0,0));
q35(q32(22,1,0,0));q35(q32(22,0,0,33));q35(57<<26);
q35(q32(45,4,0,slot));dst=q60(65539,1);if(*49176!=0){return 0;}
q61(4,65539,dst);qsgcopy(dst,d|(1<<32),src);
return dst;}
int qsgcopy(int slot,int packed,int source){
int d=packed&((1<<32)-1);int e=packed>>32;int rec=qsgdesc(d,e);
if(*49176!=0){return 0;}
qlemit(rec);q35(q33(38,6,4,0));q62(2,q17(3),slot);
if(source<0){q35(q32(22,4,0,0));q35(q32(22,5,0,0));}
else{q62(4,q17(3),source);}
q35(q32(22,1,0,2+(0<=source)));q35(q32(22,0,0,33));q35(q34(57));return 0;
}
int qckkind(int d){
d=qtbare(d);return (d==1)|((6<=d)&(d<=14));
}
int qckparse(int op){
int at=0;int d=0;int a=0;int b=0;int dst=0;int av=0;int effects=0;
int same=0;int smaller=0;int join=0;int bad=0;int bad2=0;
int zero=0;int zero2=0;int good=0;int done=0;int n=0;int raw=1;
if(*68480<2){q3(9);return 0;}
q14();if(qcfexpect(5)==0){return 0;}
effects=*69752;*69752=0;at=q47(1);qcfmerge(effects,1);
if((*49176!=0)|(q18(at)==0)){q3(9);return 0;}
d=q19(at);
if((qckkind(d)==0)|((qtqual(d)&1)!=0)){q3(9);return 0;}
dst=qcfsave(at);
if(qcfexpect(10)==0){return 0;}
effects=*69752;*69752=0;a=q47(1);qcfmerge(effects,1);
if((qckkind(a)==0)|(*49176!=0)){q3(9);return 0;}
av=qcfsave(1);
if(qcfexpect(10)==0){return 0;}
effects=*69752;*69752=0;b=q47(1);qcfmerge(effects,1);
if((qckkind(b)==0)|(*49176!=0)){q3(9);return 0;}
if(qcfexpect(6)==0){return 0;}
if(*49424!=0){return 5;}
qcfload(6,1,av);
if(op==1){raw=2;}if(op==2){raw=11;}
q35(q33(raw,2,6,4));
q35(q32(22,10,0,63));
q35(q32(22,0,0,0));q35(q32(22,1,0,0));
if(qtunsigned(a)==0){q35(q33(7,0,6,10));}
if(qtunsigned(b)==0){q35(q33(7,1,4,10));}
q35(q32(22,10,0,0));
q35(q33(2,12,10,0));q35(q33(5,6,6,12));q35(q33(1,6,6,0));
q35(q33(2,12,10,1));q35(q33(5,4,4,12));q35(q33(1,4,4,1));
if(op==2){
q35(q32(21,0,6,0));zero=qcfbranch(0);
q35(q32(21,0,4,0));zero2=qcfbranch(0);
q35(q33(5,0,0,1));
}else{
if(op==1){q35(q32(20,1,1,1));}
q35(q33(9,0,0,1));same=qcfbranch(0);
q35(q33(9,0,6,4));smaller=qcfbranch(6);
q35(q33(2,6,6,4));join=qcfbranch(15);
qcfpatch(smaller,*49224);
q35(q33(2,6,4,6));q35(q33(10,0,1,0));
qcfpatch(join,*49224);q35(q32(22,4,0,0));
qcfpatch(same,*49224);
}
n=qtbits(d);
if(qtunsigned(d)==1){
if(n==64){q35(q32(22,11,0,0));}
else{q35(q32(22,11,0,1));q35(q32(22,10,0,n));q35(q33(6,11,11,10));}
q35(q32(17,11,11,1));q35(q32(17,10,0,1));q35(q33(3,11,11,10));
}else{
q35(q32(22,11,0,1));q35(q32(22,10,0,n-1));q35(q33(6,11,11,10));
q35(q32(22,10,0,1));q35(q33(2,10,10,0));q35(q33(2,11,11,10));
}
if(op==2){q35(q33(14,11,11,4));}
q35(q33(9,0,6,11));bad=qcfbranch(9);
if(op!=2){q35(q33(2,11,11,6));q35(q33(9,0,4,11));bad2=qcfbranch(9);}
good=*49224;q35(q32(22,4,0,0));done=qcfbranch(15);
qcfpatch(bad,*49224);if(op!=2){qcfpatch(bad2,*49224);}
q35(q32(22,4,0,1));qcfpatch(done,*49224);
if(op==2){qcfpatch(zero,good);qcfpatch(zero2,good);}
qcfload(6,at,dst);q35(q33(43,2,6,0)+qtwidth(d));
return 5;
}
int qneparse(){
int at=0;int i=0;int t=0;int t0=0;int t1=0;int t2=0;int t3=0;int t4=0;int t5=0;int out=0;int effects=0;
if(*68480<2){q3(9);return 0;}
q14();if(qcfexpect(5)==0){return 0;}
while(i<5){
effects=*69752;*69752=0;at=q47(1);qcfmerge(effects,1);
if((qtint(at)==0)|(*49176!=0)){q3(9);return 0;}
t=q60(1,1);q61(4,1,t);
if(i==0){t0=t;}if(i==1){t1=t;}if(i==2){t2=t;}if(i==3){t3=t;}if(i==4){t4=t;}i=i+1;if(qcfexpect(10)==0){return 0;}}
effects=*69752;*69752=0;at=q47(1);qcfmerge(effects,1);
if((q18(at)!=1)|(*49176!=0)){q3(9);return 0;}
if((qtbare(q19(at))!=12)|((qtqual(q19(at))&1)!=0)){q3(9);return 0;}
out=q60(q17(3),1);q61(4,q17(3),out);if(qcfexpect(6)==0){return 0;}
if(*49424!=0){return 1;}t5=q60(1,1);
q62(2,q17(3),out);q35(q32(22,0,0,30));q35(q32(22,1,0,48));q35(q32(22,4,0,1));q35(q32(22,5,0,0));q35(q34(57));
q62(1,1,t0);q62(2,1,t1);q62(3,1,t2);q62(4,1,t3);q62(5,1,t4);q35(q32(22,0,0,38));q35(q34(57));
q61(0,1,t0);q61(1,1,t1);q61(2,1,t2);q61(3,1,t3);q61(4,1,t4);q61(5,1,t5);
q62(6,q17(3),out);q62(4,1,t0);q35(q33(43,4,6,0)+3);q35(q32(22,12,0,8));q35(q33(39,6,6,12));
q62(4,1,t1);q35(q33(43,4,6,0)+3);q35(q32(22,12,0,8));q35(q33(39,6,6,12));
q62(4,1,t2);q35(q33(43,4,6,0)+3);q35(q32(22,12,0,8));q35(q33(39,6,6,12));
q62(4,1,t3);q35(q33(43,4,6,0)+3);q35(q32(22,12,0,8));q35(q33(39,6,6,12));
q62(4,1,t4);q35(q33(43,4,6,0)+3);q35(q32(22,12,0,8));q35(q33(39,6,6,12));
q62(4,1,t5);q35(q33(43,4,6,0)+3);
q62(4,1,t0);return 1;
}
int qcfbinary(int bu){
int effects=0;int identity=0;int known=0;int value=0;int inactive=0;
int j=0;
int o=0;
int ns=0;
int nl=0;
int vi=0;
int d=0;
int s=0;
int dt=0;
int i=0;
int sz=0;
int a3=0;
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
int u=0;
int z=0;
int am=0;
int ax=0;
int nz=0;
int lz=0;
int handled=0;
int ref=0;
int arraycount=0;

j=*49184;
if(((102<=j)&(j<=106))|(j==86)|(j==87)){if(j==106){value=qcountparse();q37(value);o=12;known=1;}else{if(j==105){o=qneparse();}else{if((102<=j)&(j<=104)){o=qckparse(j-102);}else{q14();at=q47(267);o=qcfupdate(at,21+(j==87),0);}}}}else{
if(j==56){if(*49576!=0){o=qamake(2,*(*49408+8));}else{o=qlemit(*49408);}ref=1;q14();}
else{if(j==23){
t0=0;dt=0;i=1;cp=*49224;ap=*49416;c6=0;sz=qszlit();if(*49176!=0){return 0;}
if(sz==0){
*49424=*49424+1;
q14();if(*49184==5){t0=1;q14();}
if(qtstart()==1){
at=qtalloc(16);if(at==0){return 0;}dt=qtspec(0);dt=qadecl(dt,1,at);
}else{
if(t0==1){dt=q47(257);}else{dt=q47(267);}
if((dt&(1<<47))!=0){q3(9);return 0;}dt=dt&((1<<32)-1);
}
if(t0==1){if(*49184!=6){q3(4);return 0;}q14();}
sz=q24(dt);if((sz==0)|(*49176!=0)){q3(9);return 0;}
*49224=cp;*49416=ap;c6=*49400;
while(c6!=0){if(cp-112<=*(c6+16)){*(c6+16)=0-1;}c6=*c6;}
*49424=*49424-1;}q37(sz*i);o=12;known=1;value=sz*i;
}
else{
if(((53<=j)&(j<=55))|(j==98)|(j==99)|(j==100)|(j==101)){
if(*68480<2){q3(9);return 0;}
q14();if(*49184!=5){q3(4);return 0;}q14();
at=q47(1);t0=qfptr(at,0);
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);t4=*49552;t5=*49560;
if(((j==54)|(j==100)|(j==101))|(j==98)){t1=qfptr(at,0);}else{
if((qtint(at)==0)){q3(9);return 0;}t1=q60(1,1);q61(4,1,t1);}
if(j!=55){
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);t6=*49552;t7=*49560;
if((qtint(at)==0)){q3(9);return 0;}t2=q60(1,1);q61(4,1,t2);
}
if((j==54)|(j==100)|(j==101)){
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
if((qtint(at)==0)){q3(9);return 0;}t3=q60(1,1);q61(4,1,t3);
}
if(*49184!=6){q3(12);return 0;}q14();
q62(2,q17(3),t0);
if((j==54)|(j==100)|(j==101)){q62(4,q17(3),t1);q62(1,1,t2);q62(6,1,t3);}
else{if(j==98){q62(4,q17(3),t1);q62(1,1,t2);}else{q62(1,1,t1);if((j==53)|(j==99)){q62(4,1,t2);}}}
handled=0;
if((j==53)&(t6==1)&(*49424==0)){
if((t7==2)&(t4==1)&(t5==1)){
cp=*49224;q35(q33(42,4,2,0));
*69864=0;*69872=0-1;qcallsite(cp,1,0);if(*49176!=0){return 0;}*(*69848+48)=2;
handled=1;o=1;
}
if((t7==3)&((t4==0)|((0<=t5)&(t5<=255)))){
if(t4==0){q35(q32(21,0,1,255));cp=qcfbranch(9);}
ap=*49224;q35(q33(43,1,2,0));
*69864=0;*69872=0-1;qcallsite(ap,1,0);if(*49176!=0){return 0;}*(*69848+48)=3;
q37(0);
if(t4==0){
ap=qcfbranch(15);qcfpatch(cp,*49224);
q35(q32(22,0,0,30));q35(q34(57));q35(q33(10,4,0,0));qcfpatch(ap,*49224);
}
handled=1;o=1;
}}
if(handled==0){
if((j==100)|(j==101)){q35(q32(22,0,0,36+(j==101)));}else{if(j==98){q35(q32(22,0,0,34));}else{if(j==99){q37(0);q35(q33(10,5,4,0));q62(4,1,t2);q35(q32(22,0,0,35));}else{q35(q32(22,0,0,j-23));}}}q35(q34(57));
if((j==55)|(j==98)|(j==100)){q35(q33(38,4,0,0));o=q17(2);if((j==98)|(j==100)){o=q17(3);}}
else{q35(q33(10,4,0,0));o=1;}}
handled=0;
}else{
if((j==21)|(j==22)|(j==73)|(j==74)){
q14();dt=q47(11);
if(*49176!=0){return 0;}
if((qtint(dt)==0)&((j!=73)|(q18(dt)==0))){q3(9);return 0;}
nz=(j==22)&*49368;known=*49552;value=*49560;
if(known==1){if(j==22){value=qtfold(22|(qtpromote(dt)<<8),0,value);}if(j==74){value=(0-1)-value;}if(j==73){value=value==0;}}
o=qtunary(j,dt);
}else{
if((j==48)|(j==49)){
if(*68480<2){q3(9);return 0;}
q14();if(*49184!=5){q3(4);return 0;}
q14();at=q47(1);if((qtint(at)==0)){q3(9);return 0;}
t0=q60(1,1);q61(4,1,t0);
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
t1=qfptr(at,0);
if(j==49){
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
t2=qfptr(at,1);
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
if((qtint(at)==0)){q3(9);return 0;}
t3=q60(1,1);q61(4,1,t3);
}
if(*49184!=6){q3(12);return 0;}q14();
q62(1,1,t0);q62(2,q17(3),t1);
o=qfemit(j,t2,t3);
}else{
if((j==37)|(j==38)|(j==108)|(j==110)|(j==111)){
if(*68480<2){q3(9);return 0;}
q14();if(*49184!=5){q3(4);return 0;}
q14();if(j==111){
if(*49184!=6){q3(12);return 0;}q14();
q35(q32(22,0,0,41));q35(q32(22,1,0,0));q35(q32(22,2,0,0));
q35(q32(22,3,0,0));q35(q32(22,4,0,0));q35(q32(22,5,0,0));
q35(57<<26);o=3;
}else{
at=q47(1);
if(j==110){
if(qtint(at)==0){q3(9);return 0;}
t0=q60(12,1);if(*49176!=0){return 0;}q61(4,12,t0);
if(*49184!=10){q3(12);return 0;}q14();
effects=*69752;*69752=0;at=q47(1);qcfmerge(effects,1);
if(qtint(at)==0){q3(9);return 0;}
q62(6,12,t0);q35(q32(22,1,0,0));
q35(q32(21,0,4,0));t1=qcfbranch(0);
q35(q32(22,10,0,0));q35(q32(17,10,10,1));
q35(q32(22,11,0,1));q35(q33(7,10,10,11));
q35(q33(14,10,10,4));q35(q33(9,0,6,10));t2=qcfbranch(9);
q35(q33(11,1,6,4));qcfpatch(t1,*49224);qcfpatch(t2,*49224);
q35(q32(22,2,0,0));q35(q32(22,3,0,0));
}else{
if(j==108){
if(q42(65539,at)==0){q3(9);return 0;}
t0=q60(65539,1);if(*49176!=0){return 0;}q61(4,65539,t0);
if(*49184!=10){q3(12);return 0;}q14();
at=q47(1);if(qtint(at)==0){q3(9);return 0;}
q35(q33(10,1,4,0));q62(2,65539,t0);
}else{
if(j==37){
if((qtint(at)==0)){q3(9);return 0;}
q35(q33(10,1,4,0));q35(q32(22,2,0,0));q35(q32(22,3,0,0));
}else{
if((q18(at)==0)&((qtint(at)==0)|(*49368!=1))){q3(9);return 0;}
if(qtint(at)==1){q35(q32(22,5,0,0));}
q35(q33(38,2,4,0));q35(q32(22,1,0,0));}}}
if(*49184!=6){q3(12);return 0;}
q14();if(j==108){q35(q32(22,0,0,39));}else{q35(q32(22,0,0,21+(j==38)));}q35(q32(22,4,0,0));q35(q32(22,5,0,0));q35(q34(57));
if((j==37)|(j==108)|(j==110)){q35(q33(38,4,0,0));o=q17(3);}else{o=3;}}
}else{
o=0;
ns=0;
nl=0;
vi=0;
d=0;
if(j==12){
q14();dt=q47(267);
if((dt&(1<<47))!=0){q3(9);return 0;}
if((((dt>>33)&1))!=1){if(qctype(dt&((1<<32)-1))==0){q3(9);return 0;}o=dt&((1<<32)-1);}else{o=q17(dt&((1<<32)-1));}}
else{
if(j==11){
q14();dt=q47(11);
if(q18(dt)==1){dt=q19(dt);}
else{if((dt!=1)|(*68480!=1)){q3(9);return 0;}dt=1;}
if((qtint(dt)==0)&(q18(dt)==0)&((qtbare(dt)<100)|(4196<=qtbare(dt)))&((dt<=(1<<28))|(((1<<28)+65536)<=dt))){q3(9);return 0;}
o=dt;ref=1;}
else{
if(j==4){
i=*49192;o=*49456;known=1;value=i;
q14();
q37(i);
if((2<=*68480)&(i==0)){q35(q32(22,5,0,0));nz=1;}}
else{
if(j==23){
q14();
if(*49184!=5){q3(4);return 0;}
q14();
dt=q26();
i=1;
if(*49184==13){
q14();
if(*49184!=4){q3(4);return 0;}
i=*49192;
q14();
if(*49184!=14){q3(4);return 0;}
q14();}
if(*49184!=6){q3(4);return 0;}
q14();
sz=q24(dt);
if((sz==0)|(i<=0)|(qsglimit(2)<i)){q3(9);return 0;}
q37(sz*i);
o=1;}
else{
if((j==34)|(j==35)|(j==36)|(j==41)|(j==42)|(j==43)){
if((j!=34)&(*68480<2)){q3(9);return 0;}
q14();
if(*49184!=5){q3(4);return 0;}
q14();
if(j==43){
if(*49184!=6){q3(12);return 0;}
q14();
q35(q32(22,0,0,25));q35(q32(22,1,0,0));
q35(q32(22,4,0,0));q35(q32(22,5,0,0));
q35(q34(57));q35(q33(10,4,0,0));o=1;
}else{
if(j!=34){
at=q47(1);
if(at!=q17(2)){q3(9);return 0;}
t0=q60(at,1);q61(4,at,t0);
if(*49184!=10){q3(12);return 0;}
q14();at=q47(1);
if((qtint(at)==0)){q3(9);return 0;}
t1=q60(1,1);q61(4,1,t1);
if(*49184!=6){q3(12);return 0;}
q14();
q62(2,q17(2),t0);q62(4,1,t1);
q35(q32(22,0,0,1+(j==36)*19+(j==41)*22+(j==42)*23));q35(q32(22,1,0,0));q35(q32(22,5,0,0));
q35(q34(57));q35(q33(10,4,0,0));o=1;
}else{
a3=0;t0=0;t1=0;t2=0;t3=0;
while(a3<4){
at=q47(1);
if((qtint(at)==0)){q3(9);return 0;}
if(2<=*68480){t=q60(1,1);q61(4,1,t);
if(a3==0){t0=t;}if(a3==1){t1=t;}if(a3==2){t2=t;}if(a3==3){t3=t;}}
else{q35(q32(17,15,15,8));q35(q32(33,4,15,0));}
a3=a3+1;
if(a3<4){
if(*49184!=10){q3(12);return 0;}
q14();}}
if(*49184!=6){q3(12);return 0;}
q14();
ai=0;
while(ai<4){
if(2<=*68480){t=t0;if(ai==1){t=t1;}if(ai==2){t=t2;}if(ai==3){t=t3;}q62(ai,1,t);}
else{q35(q32(32,ai,15,(3-ai)*8));}
ai=ai+1;}
if(*68480<2){q35(q32(16,15,15,32));}
q35(q34(57));
q35(q33(10,4,0,0));
o=1;}}}
else{
if(j==3){
ns=*49200;
nl=*49208;
q14();
if(*49184==5){
if(qvaname(ns,nl)!=0){o=qva(qvaname(ns,nl));}else{
if(qrawname(ns,nl)!=0){
if(*68480!=1){q3(9);return 0;}k=qrawname(ns,nl);q14();
at=q47(1);if(qtint(at)==0){q3(9);return 0;}
q35(q32(17,15,15,8));q35(q32(33,4,15,0));
if(k==1){if(*49184!=10){q3(12);return 0;}q14();at=q47(1);if(qtint(at)==0){q3(9);return 0;}q35(q33(10,1,4,0));}
if(*49184!=6){q3(12);return 0;}q14();q35(q32(32,0,15,0));q35(q32(16,15,15,8));
if(k==1){q35(q32(31,1,0,0));q35(q32(22,2,0,16));q35(q33(7,1,1,2));q35(q32(31,1,0,2));q35(q32(22,4,0,0));}
else{q35(q32(23,4,0,0));q35(q32(23,1,0,2));q35(q32(22,2,0,16));q35(q33(6,1,1,2));q35(q33(4,4,4,1));}o=1;
}else{
k=qcsiname(ns,nl);
if(k!=0){ns=ns+11;nl=nl-11;}
fi=qivisible(ns,nl);
if(fi<0){if(k!=0){q3(9);return 0;}vi=q44(ns,nl);if(vi<0){vi=qglookup(ns,nl);if(vi==0){q3(7);return 0;}at=qgexpr(vi);}else{at=q45(vi);}
d=qvalue(at);if(qctype(d)==0){q3(12);return 0;}t=q60(d,1);q61(4,d,t);o=qcall(d,0-1,t);
}else{c6=qsdir(0)+fi*80;o=qcall(q17(*(c6+64)),fi,0-1-k);}}}}
else{
vi=q44(ns,nl);
if(0<=vi){at=q45(vi);identity=((at>>48)&65535);o=at&((1<<32)-1);ref=(((at>>33)&1))&1;arraycount=(at>>34)&16383;}
else{
vi=qglookup(ns,nl);if(vi!=0){at=qgexpr(vi);identity=((at>>48)&65535);o=at&((1<<32)-1);ref=1;}else{vi=q30(ns,nl);
if(*49496==1){q37(vi);o=1;known=1;value=vi;}else{fi=qivisible(ns,nl);if(fi<0){q3(9);return 0;}o=qfvalue(fi);}}}}}
else{
if(j==5){
q14();
if(qtstart()==1){dt=q26();if(*49184!=6){q3(9);return 0;}q14();
if(*(49184)==7){o=qsv(dt);known=0;nz=0;}else{
if(qctype(dt)!=0){if((*49184!=4)|(*49192!=0)|(*49456==5)|(q0(*49152-1)==39)){q3(9);return 0;}}
o=q47(11);
if(qtbare(dt)==3){known=0;nz=0;value=0;}else{
if(q18(dt)==1){
if(q18(o)==1){
if((qctype(dt)!=0)|(qctype(o)!=0)){q3(9);return 0;}
}else{
if(((qtbare(dt)!=q17(3))&(qctype(dt)==0))|(qtint(o)==0)){q3(9);return 0;}
if(q42(dt,o)==0){q3(9);return 0;}
}
known=0;nz=(qtbare(dt)==q17(3))&(qtint(o)==1)&(*49368==1);
}else{
if(qtint(dt)==0){q3(9);return 0;}
if(qtint(o)==0){if((qtbare(dt)!=5)|(q18(o)==0)){q3(9);return 0;}qbooltruth(o);known=0;}
else{qtconvert(dt);known=*49552;value=qtconstconvert(*49560,dt);}}
}
o=qtbare(dt);}}
else{at=q47(256);known=*49552;value=*49560;o=at&((1<<32)-1);nz=(at>>32)&1;identity=((at>>48)&65535);ref=(((at>>33)&1))&1;arraycount=(at>>34)&16383;
if(*49184!=6){q3(4);return 0;}
q14();}}
else{q3(4);return 0;}}}}}}}
}
}
}
}
}
}
}
while(((*49184==5)|(*49184==13)|(*49184==39)|(*49184==40)|(*49184==86)|(*49184==87))&(*49176==0)){
if((*49184==86)|(*49184==87)){j=*49184;q14();o=qcfupdate(o|(ref<<33)|(arraycount<<34)|(identity<<48),21+(j==87),1);identity=0;ref=0;arraycount=0;known=0;nz=0;}else{
known=0;nz=0;
if(*49184==5){o=qvalue(o|(ref<<33)|(identity<<48));identity=0;if(qctype(o)==0){q3(12);return 0;}t=qcfsave(o);o=qcall(o,0-1,t);ref=0;}else{
if(*49184!=13){at=qsgmember(o|(ref<<33)|(arraycount<<34)|(identity<<48));identity=((at>>48)&65535);o=at&((1<<32)-1);ref=(((at>>33)&1))&1;arraycount=(at>>34)&16383;}else{
o=qvalue(o|(ref<<33)|(arraycount<<34)|(identity<<48));identity=0;arraycount=0;
if(*49176!=0){return 0;}
if((qtint(o)==0)&(q18(o)==0)){q3(9);return 0;}
if(2<=*68480){s=q60(o,1);q61(4,o,s);}
else{q35(q32(17,15,15,8));q35(q32(33,4,15,0));}
q14();am=q47(0);
if(*49176!=0){return 0;}
if(*49184!=14){q3(4);return 0;}
if(q18(o)==1){
if((qtint(am)==0)){q3(9);return 0;}dt=q19(o);
}else{
if(q18(am)==0){q3(9);return 0;}dt=q19(am);
}
sz=q24(dt);
if(sz<=0){q3(9);return 0;}
if(2<=*68480){
q62(6,o,s);
if(q18(o)==1){q35(q33(10,12,4,0));}
else{q35(q33(10,12,6,0));q35(q33(38,6,4,0));}
qsgscale(sz);
}else{
q35(q32(32,6,15,0));q35(q32(16,15,15,8));
if(q18(o)==1){q35(q33(10,12,4,0));}
else{q35(q33(10,12,6,0));q35(q33(10,6,4,0));}
q37(sz);q35(q33(11,12,12,4));q35(q33(1,4,6,12));
}
q14();o=dt;ref=1;nz=0;
}
}
}
}
while(*49176==0){
u=*49184;
z=qtprec(u);
if(z<(bu&255)){
if((*68480==1)|(*68480==3)){known=0;}*49552=known;*49560=value;
*49368=nz;*49320=o;
if((bu&256)!=0){return o|(nz<<32)|(ref<<33)|(arraycount<<34)|(identity<<48);}
return qvalue(o|(ref<<33)|(arraycount<<34)|(identity<<48));}
o=qvalue(o|(ref<<33)|(arraycount<<34)|(identity<<48));arraycount=0;ref=0;identity=0;
if((u==44)|(u==45)){
if(qbooltruth(o)==0){return 0;}
q35(q32(21,0,4,0));
cp=*49224;
q35((48<<26)|((u==45)<<22));
effects=*69752;*69752=0;q14();inactive=*49488;
if(known==1){if(((u==44)&(value==0))|((u==45)&(value!=0))){*49488=1;}}
am=q47(z+1);*49488=inactive;qcfmerge(effects,0);
if(known==1){if(((u==44)&(value==0))|((u==45)&(value!=0))){value=u==45;}else{known=*49552;value=*49560!=0;}}
if(qbooltruth(am)==0){return 0;}
if(qboolpatch(cp,u==45,*49224)==0){return 0;}
o=1;nz=0;
}else{
s=0;
if(2<=*68480){s=q60(o,1);q61(4,o,s);}
else{q35(q32(17,15,15,8));q35(q32(33,4,15,0));}
q14();
lz=nz;nz=0;handled=0;effects=*69752;*69752=0;
am=q47(z+1);qcfmerge(effects,1);
if(2<=*68480){
q62(6,o,s);
if(((u==22)&(q18(o)==1)&(q18(am)==1))|(((u==27)|(u==28)|(u==46)|(u==47))&((q18(o)==1)|(q18(am)==1)))){
if((q18(o)==0)|(q18(am)==0)|(qctype(o)!=0)|(qctype(am)!=0)){q3(9);return 0;}
at=qtbare(q19(o));ax=qtbare(q19(am));
if((q24(at)==0)|(q24(ax)==0)|(qacompat(at,ax)==0)){q3(9);return 0;}
q35(q33(38,2,6,0));
if(u==22){
sz=q24(at);if(sz!=q24(ax)){q3(9);return 0;}
q35(q33(38,6,4,0));q37(sz);q35(q32(22,5,0,0));
q35(q32(22,1,0,14));o=11;
}else{o=1;
q35(q32(22,1,0,10+(u==28)+(u==46)*2+(u==47)*3));}
q35(q32(22,0,0,33));q35(q34(57));q35(q33(10,4,0,0));
handled=1;
}else{
if(((u==29)|(u==30))&((q18(o)==1)|(q18(am)==1))){
if(q18(o)==0){if((qtint(o)==0)|(lz!=1)){q3(9);return 0;}q35(q32(22,7,0,0));}
if(q18(am)==0){if((qtint(am)==0)|(*49368!=1)){q3(9);return 0;}q35(q32(22,5,0,0));}
if((q18(o)==1)&(q18(am)==1)){if(q42(o,am)==0){if(q42(am,o)==0){q3(9);return 0;}}}
q35(q33(5,12,6,4));q35(q33(5,10,7,5));q35(q33(4,12,12,10));
q35(q32(21,0,12,0));q35(q32(22,4,0,0));
q35((48<<26)|((u==29)<<22)|2);q35(q32(22,4,0,1));
o=1;handled=1;
}else{
if(q18(o)==1){
if(((u!=21)&(u!=22))|((qtint(am)==0))){q3(9);return 0;}
sz=q24(q19(o));
if(sz==0){q3(9);return 0;}
q35(q33(10,12,4,0));
if(u==22){
q37(1<<63);q35(q33(9,0,12,4));
q35((48<<26)|(1<<22)|3);
q35(q32(22,10,0,0));q35(q33(39,4,10,12));
q35(q32(22,4,0,0));q35(q33(2,12,4,12));}
qsgscale(sz);
}
else{if(q18(am)==1){
if((u!=21)|((qtint(o)==0))){q3(9);return 0;}
sz=q24(q19(am));
if(sz==0){q3(9);return 0;}
q35(q33(10,12,6,0));q35(q33(38,6,4,0));qsgscale(sz);o=am;
}
else{
if(((qtint(o)==0))|((qtint(am)==0))){q3(9);return 0;}
q35(q33(10,5,6,0));
}}

}}
}
else{
q35(q32(32,5,15,0));q35(q32(16,15,15,8));
if(((qtint(o)==0))|((qtint(am)==0))){q3(9);return 0;}
}
if((q18(o)==0)&(handled==0)){
if((known==1)&(*49552==1)&(*68480!=1)&(*68480!=3)){
*49568=*49560;*49560=value;value=qtconstbinary(u,o,am);
}else{known=0;}
o=qtarith(u,o,am);}else{known=0;}
}
}
if((*68480==1)|(*68480==3)){known=0;}*49552=known;*49560=value;
*49368=nz;*49320=o;
return o;}
int qsgassign(int destination,int d){
if(qaarray(d)==1){q3(9);return 0;}
int source=0;int type=q47(1);
if((type!=d)|(*49176!=0)){q3(9);return 0;}
source=q60(q17(3),1);q61(4,q17(3),source);
return qsgcopy(destination,d|(1<<32),source);
}
int qsgput(int slot,int d,int offset){
qtconvert(d);

int temp=q60(d,1);
q61(4,d,temp);q37(offset);q35(q33(10,12,4,0));q62(6,q17(3),slot);
q35(q33(39,6,6,12));q62(4,d,temp);
if(q18(d)==1){q35(q32(41,4,6,0));}
else{q35(q33(43,4,6,0)+qtwidth(d));}
return 0;
}
int qsginit(int slot,int packed,int offset){int d=qtbare(packed&((1<<32)-1));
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
if(((packed>>63)&1)!=0){brace=*49184==7;if(brace==1){q14();}
q62(4,q17(3),slot);qsgview(offset,q24(d));temp=qcfsave(q17(d));type=q47(1);if(q42(d,type)==0){q3(9);return 0;}qbfstore(d|(1<<33)|((8192|((packed>>32)&8191))<<34),temp);
if(brace==1){if(*49184==10){q14();}if(*49184!=8){q3(10);return 0;}q14();}return 0;}

if((e==1)&(qaarray(d)==1)){e=qacount(d)+(1<<30);
d=qaelem(d);
}*49440=*49440+1;
if(qsglimit(4)<*49440){q3(13);
return 0;
}if(((1<<30)<=e)&(*49184==7)){brace=1;q14();}
if(((1<<30)<=e)&(qbslit(d,brace)==1)){rec=*49408;
count=*(rec+8);
if((e&((1<<30)-1))<count-1){q3(9);
return 0;
}i=0;
while((i<count)&(i<(e&((1<<30)-1)))&(*49176==0)){byte=((*(rec+32+(i&(0-8))))>>((i&7)*8))&255;
q37(byte);
qsgput(slot,2,offset+i);
i=i+1;
}q14();
if(brace==1){if(*49184==10){q14();}if(*49184!=8){q3(10);return 0;}q14();}

*49440=*49440-1;
return 0;
}if((e==1)&((d<100)|(4196<=d))){brace=*49184==7;
if(brace==1){q14();
}type=q47(1);
if(q42(d,type)==0){q3(9);
return 0;
}qsgput(slot,d,offset);
if(brace==1){if(*49184==10){q14();
}if(*49184!=8){q3(10);
return 0;
}q14();
}*49440=*49440-1;
return 0;
}if((e==1)&(*49184!=7)){q62(4,q17(3),slot);
qsgview(offset,q24(d));
temp=q60(q17(3),1);
q61(4,q17(3),temp);
qsgassign(temp,d);
*49440=*49440-1;
return 0;
}if(brace==0){if(*49184!=7){q3(10);
return 0;
}q14();
}
count=e&((1<<30)-1);
if(e==1){count=*(qsdir(16)+(d-100)*48+24);
}while((*49184!=8)&(*49176==0)){cd=d;
ce=e;
at=offset;
target=slot;
if((*49184==40)|(*49184==13)){i=0;
while(((*49184==40)|(*49184==13))&(*49176==0)){if((ce==1)&(qaarray(cd)==1)){ce=qacount(cd)+(1<<30);
cd=qaelem(cd);
}if(*49184==40){if(ce!=1){q3(9);
return 0;
}q14();
if(*49184!=3){q3(10);
return 0;
}temp=qsgfind(cd,((*49200)<<8)|*49208);
field=qsgfield(cd,temp);
if(i==0){index=temp;
}if(quunion(cd)==1){target=quinit(target,cd|(temp<<32),at);
at=0;
}at=at+*(field+24);
cd=*(field+16);
ce=*(field+32);
q14();
}else{if((ce<(1<<30))|((ce&(1<<31))!=0)){q3(9);
return 0;
}q14();
if(*49184!=4){q3(10);
return 0;
}temp=*49192;
if((temp<0)|((ce&((1<<30)-1))<=temp)){q3(13);
return 0;
}if(i==0){index=temp;
}at=at+temp*q24(cd);
ce=1;
q14();
if(*49184!=14){q3(10);
return 0;
}q14();
}i=i+1;
}if(*49184!=20){q3(10);
return 0;
}q14();
}else{if(e==1){i=0;while((index<count)&(i==0)){field=qsgfield(d,index);if(*(field+8)!=0){i=1;}else{index=index+1;}}}if(count<=index){q3(13);
return 0;
}if(e==1){field=qsgfield(d,index);
if(quunion(d)==1){target=quinit(slot,d|(index<<32),offset);
at=0;
}cd=*(field+16);
ce=*(field+32);
at=at+*(field+24);
}else{ce=1;
at=at+index*q24(d);
}}qsginit(target,cd|(ce<<32),at);
index=index+1;
if((e==1)&(quunion(d)==1)){if(*49184==10){q14();
}if(*49184!=8){q3(10);
return 0;
}}if(*49184!=10){if(*49184!=8){q3(10);
return 0;
}}else{q14();
}}if(*49184!=8){q3(10);
return 0;
}q14();
*49440=*49440-1;
return 0;
}
int qsv(int d){
int i=0;int f=0;int t=0;int n=0;int slot=0;int temp=0;
if((*(68480)!=2)|(d<100)|(4196<=d)){q3(9);return 0;}
if((qctype(d)!=0)|(quunion(d)!=0)|(q24(d)<=0)){q3(9);return 0;}
n=*(qsdir(16)+(d-100)*48+24);
while(i<n){
if(qcfcharge(4)==0){return 0;}
f=qsgfield(d,i);if(*(49176)!=0){return 0;}t=*(f+16);
if((*(f+32)!=1)|((qtint(t)==0)&(q18(t)==0))){q3(9);return 0;}
i=i+1;
}
slot=q60(d,1);if(*(49176)!=0){return 0;}
qsgdecl(slot,d,1);if(*(49176)!=0){return 0;}
q35(q32(45,4,0,slot));temp=q60(65539,1);if(*(49176)!=0){return 0;}
q61(4,65539,temp);
qsgcopy(temp,d|(1<<32),0-1);if(*(49176)!=0){return 0;}
qsginit(temp,d|(1<<32),0);if(*(49176)!=0){return 0;}
q35(q32(45,4,0,slot));return d;
}
int qsgdecl(int slot,int d,int e){
int temp=0;int size=q24(d)*(e&((1<<30)-1));
if(*68480<2){q3(9);return 0;}
q35(q32(45,2,0,slot));q37(size);q35(q32(22,6,0,0));q35(q32(22,1,0,0));q35(q32(22,0,0,33));q35(q34(57));
if(*49184==20){
q14();q35(q32(45,4,0,slot));temp=q60(q17(3),1);q61(4,q17(3),temp);
if((*49184==7)|(((1<<30)<=e)&(qbslit(d,0)==1))|((qaarray(d)==1)&(qbslit(qaelem(d),0)==1))){
qsgcopy(temp,d|(e<<32),0-1);*49440=0;qsginit(temp,d|(e<<32),0);
}else{if(e!=1){q3(9);return 0;}qsgassign(temp,d);}
}
return 0;
}
int q48(){
int k=0;int d=0;int out=0;int head=0;int tail=0;int node=0;int params=0;int i=0;
*69832=0;*69840=0;
if(*49184==6){return 0;}
if(*49184==18){q4();if(q1()==41){q14();return 0;}}
while((*49184!=6)&(*49176==0)){
if(*49184==40){
if(k==0){q3(12);return 0;}q14();if(*49184!=40){q3(12);return 0;}q14();if(*49184!=40){q3(12);return 0;}q14();
if(*49184!=6){q3(12);return 0;}*69840=1;
}
else{if((*69800<=0)|(*69800<=k)|((1<<17)<=k)|(*69816<176)|((*69816-176)/96<=k)){q3(36);return k;}
out=qtalloc(16);if(out==0){return 0;}d=qtspec(0);d=qadecl(d,2,out);
if(qaarray(d)==1){d=q17(qaelem(d));}
if(qtbare(d)==3){q3(12);return k;}
if(qaplane(d)!=d){if((*68480<2)|(qctype(d)!=0)|(q24(d)==0)){q3(12);return k;}}
node=qtalloc(40);if(node==0){return 0;}
*(node+8)=d;*(node+16)=*out;*(node+24)=*(out+8);
if(tail==0){head=node;}else{*tail=node;}tail=node;k=k+1;
if(*49184==10){q14();if(*49184==6){q3(12);return k;}}else{if(*49184!=6){q3(12);return k;}}
}}
params=qtalloc(k*32);if(params==0){return 0;}node=head;
while(i<k){*(params+i*32)=*(node+8);*(params+i*32+8)=*(node+16);*(params+i*32+16)=*(node+24);node=*node;i=i+1;}
*69832=params;return k;}


int q49(int bv){

if(2<=*68480){q35(q34(46));q35(q34(56));return 0;}
q35(q32(32,14,13,8));
q35(q32(32,5,13,0));
q35(q32(16,15,13,16));
q35(q33(10,13,5,0));
q35(q34(56));
return 0;}
int qlinit(int slot,int rec,int count){
int i=0;int byte=0;
if((*68480<2)|(*(rec+8)-1>count)){q3(9);return 0;}
q35(q32(45,6,0,slot));q35(q32(22,12,0,1));
while(i<count){
byte=0;if(i<*(rec+8)){byte=*(rec+32+(i&(0-8)));byte=(byte>>((i&7)*8))&255;}
q37(byte);q35(q33(43,4,6,0));q35(q33(39,6,6,12));i=i+1;
}
return 0;
}
int qladecl(int name,int d,int e){
int rec=0;int count=0;int slot=0;
if((d!=2)|(*49184!=20)){q3(9);return 0;}q14();
if(*49184!=56){q3(9);return 0;}rec=*49408;count=e-(1<<30);
if(count==0){count=*(rec+8);}if((count<=0)|(qsglimit(2)<count)){q3(13);return 0;}
slot=q43(name>>8,name&255,2,count+(1<<30));qlinit(slot,rec,count);q14();
if(*49184!=9){q3(10);return 0;}q14();return 0;
}
int q50(int compound){int result=0;if(qcfcharge(0)==0){return 0;}result=qcfstatement(compound);*69664=*69664-1;return result;}
int q51(int c5,int bn){int w=0;int end=*49224;
if(*49176!=0){return 0;}if(2<=*68480){return q16(bn,16);}
if((c5<112)|((c5&3)!=0)|(end<16)|(*68456<end)|(*68472<end)|(end-16<c5)){q3(4);return 0;}
w=q16(bn+16,16);
qipatch(c5,q32(17,15,15,w));qipatch(c5+4,q32(33,14,15,w-8));
qipatch(c5+8,q32(33,13,15,w-16));qipatch(c5+12,q32(16,13,15,w-16));return w;}
int qnamed(int action,int first){
int row=*69728;int hasgoto=0;
int pos=*49200;
int len=*49208;
int i=0;
int same=0;
int edge=0;
int skip=0;
int limit=*49224;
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
 if(qcfcharge(4)==0){return 0;}
 while((row!=0)&(same==0)){
  if(qcfcharge(4)==0){return 0;}
  if(*(row+16)==len){
   same=1;i=0;
   while((i<len)&(same==1)){
    if(qcfcharge(4)==0){return 0;}
    if(q0(*(row+8)+i)!=q0(pos+i)){same=0;}
    i=i+1;
   }
  }
  if(same==0){row=*row;}
 }
 if(row==0){
  if(qcfcharge(2)==0){return 0;}
  row=qtalloc(48);if(row==0){return 0;}
  *row=*69728;*(row+8)=pos;*(row+16)=len;*69728=row;
 }
 if(action==0){
  if(*(row+24)!=0){q3(9);return 0;}
  *(row+24)=limit;*(row+32)=*69720;
 }else{
  if(*68456-limit<36){q3(8);return 0;}
  edge=qcflink(*(row+40));if(*49176!=0){return 0;}
  *(row+40)=edge;
 }
 return 1;
}
while((row!=0)&(*49176==0)){
 if(qcfcharge(4)==0){return 0;}
 target=*(row+24);
 if(target==0){q3(9);return 0;}
 if((target<=first)|(limit<target)|((target&3)!=0)){q3(35);return 0;}
 edge=*(row+40);
 while((edge!=0)&(*49176==0)){
  if(qcfcharge(4)==0){return 0;}
  hasgoto=1;site=*(edge+8);src=*(edge+16);dst=*(row+32);
  if((site<=first)|(limit-4<site)|((site&3)!=0)){q3(35);return 0;}
  if(qiget(site)!=placeholder){q3(35);return 0;}
  if(src==dst){qcfpatch(site,target);}
  else{
   if(skip==0){
    if(*68456-*49224<12){q3(8);return 0;}
    skip=qcfbranch(15);
   }
   if(qcfcharge(4)==0){return 0;}
   qcfpatch(site,*49224);
   path=0;
   while((src!=dst)&(*49176==0)){
    if(qcfcharge(4)==0){return 0;}
    if((src==0)|((dst!=0)&(dst<src))){
     *(dst+16)=path;path=dst;dst=*dst;
    }else{
     item=*(src+8);
     while((item!=0)&(*49176==0)){
      if(qcfcharge(4)==0){return 0;}
      if(*68456-*49224<28){q3(8);return 0;}
      slot=*(item+8);qcfalive(slot,5);item=*item;
     }
     src=*src;
    }
   }
   while((path!=0)&(*49176==0)){
    if(qcfcharge(4)==0){return 0;}
    item=*(path+8);rev=0;
    while(item!=0){
     if(qcfcharge(4)==0){return 0;}
     next=*item;*item=rev;rev=item;item=next;
    }
    while((rev!=0)&(*49176==0)){
     if(qcfcharge(4)==0){return 0;}
     if(*68456-*49224<28){q3(8);return 0;}
     slot=*(rev+8);qcfalive(slot,4);
     next=*rev;*rev=item;item=rev;rev=next;
    }
    path=*(path+16);
   }
   if(qcfcharge(4)==0){return 0;}
   if(*68456-*49224<12){q3(8);return 0;}
   qcfjump(target);
  }
  edge=*edge;
 }
 row=*row;
}
if((skip!=0)&(*49176==0)){
 if(qcfcharge(4)==0){return 0;}
 if(qiget(skip)!=placeholder){q3(35);return 0;}
 qcfpatch(skip,*49224);
}
*69728=0;
return hasgoto;
}
int q52(int fi,int k){
int scope=*49520;*49528=*49528+1;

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

c6=(*73224)+fi*80;*69888=c6;
*49288=0;
*49296=0;
if(2<=*68480){*68504=0;*68512=0;*68520=0;}
c=0;
while(c<k){
ns=*(*69832+c*32+8);
nl=*(*69832+c*32+16);
d=*(*69832+c*32);
s=q43(ns,nl,d,1);
*(*69832+c*32+24)=s;
c=c+1;}
c5=*49224;
if(2<=*68480){q35(44<<26);}else{q35(q34(63));q35(q34(63));q35(q34(63));q35(q34(63));}
c=0;
reg=0;
while(c<k){
if(2<=*68480){d=*(*69832+c*32);q35(q32(51,4,0,c));if(qaplane(d)!=d){qapcopy(d,*(*69832+c*32+24));}
else{q61(4,d,*(*69832+c*32+24));}}
else{if(c<8){q35(q32(33,c,13,*(*69832+c*32+24)));}else{q35(q32(32,4,10,(k-1-c)*8));q35(q32(33,4,13,*(*69832+c*32+24)));}}c=c+1;}
*69728=0;
ay=0;
while((*49184!=8)&(*49184!=0)&(*49176==0)){ay=ay|q50(1);}
if((*69728!=0)&(*49176==0)){if(qnamed(2,c5)!=0){if(ay==1){ay=0;}}}
q49(0);
if(2<=*68480){record=(*73256)+fi*64;
*record=c5-112;*(record+8)=*49224-112;*(record+16)=q16(*49296+16,16);
*(record+24)=*68512;*(record+32)=*68504;}
else{q51(c5,*49296);}
if(*49184!=8){q3(4);return 0;}
q14();
if((ay==0)&(*49344!=3)){q3(4);return 0;}
*49520=scope;*49528=*49528-1;
return 0;}
int q53(int w,int name,int spec){
int group=spec>>16;int ns=name>>8;int nl=name&255;int k=0;int c=0;int fi=0;int f=0;
int body=0;int pc=0;int oldresult=*49344;int oldcount=*49352;
int oldparams=*69832;int oldvar=*69840;
int fixes=0;int lits=0;int last=0;int pool=0;int sites=0;int calls=0;int refs=0;int globals=0;
spec=spec&65535;
if((100<=w)&(w<4196)){q3(12);return 0;}
if(((group==0)&(*49184!=5))|(nl==0)){q3(10);return 0;}
if(qcfcharge(4)==0){return 0;}
*49344=w;
if(group!=0){
if(q18(w)==0){q3(12);return 0;}
if(qaarray(q19(w))==0){q3(12);return 0;}
if(q24(q19(w))<=0){q3(13);return 0;}
*69832=*(group+16);*69840=*(group+24)&1;k=(*(group+24))>>1;
}else{
q14();k=q48();
if(*49176!=0){return 0;}
if(*49184!=6){q3(12);return 0;}
q14();}
*49352=k;body=*49184==7;
if(body==0){
if((*49184!=9)&(*49184!=10)){q3(10);return 0;}}
else{
if((*49528!=0)|((spec&512)!=0)){q3(10);return 0;}
while(c<k){
if(*(*69832+c*32+8)==0){q3(12);return 0;}
c=c+1;}
pc=*49224;}
fi=q40(ns,nl,body,pc);
if(*49176!=0){return 0;}
if(qgfun(fi,spec)==0){return 0;}
if(body==0){
*49344=oldresult;*49352=oldcount;*69832=oldparams;*69840=oldvar;
return 0;}
f=qsdir(0)+fi*80;
if((*(f+72)&64)!=0){
fixes=*49248;lits=*49400;last=*49408;pool=*49416;
sites=*69848;calls=*69856;refs=*70024;globals=*70032;}
q14();q52(fi,k);*69888=0;
if(*49176!=0){return 0;}
if((*(f+72)&64)!=0){
*49224=pc;*49248=fixes;*49400=lits;*49408=last;*49416=pool;
*69848=sites;*69856=calls;*70024=refs;*70032=globals;}
return 1;}

int q54(){
int d=0;
int bx=0;
int by=0;
int bz=0;
int ca=0;
int cb=0;
int cc=0;
int w=0;
int cd=0;
int cf=0;
int builtin=0;

int isalias=0;int base=0;int out=0;int storage=0;int group=0;int chain=0;
if(*49184==16){isalias=1;q14();}
base=qtspec(1);
storage=*49544;
if((isalias==1)&(storage!=0)){q3(10);return 0;}
if(*49176!=0){return 0;}
if(*49184==9){if((isalias==1)|((storage&256)!=0)){q3(10);return 0;}q14();return 0;}
if(isalias==1){
while(*49176==0){out=qtalloc(16);if(out==0){return 0;}d=qadecl(base,0,out);q21(*out,*(out+8),d);
if(*49184==9){q14();return 0;}if(*49184!=10){q3(10);return 0;}q14();}}
out=qtalloc(16);if(out==0){return 0;}group=0;chain=qachain(3,out);if(*49176!=0){return 0;}
if(chain!=0){if(*(chain+8)==4){group=chain;chain=*(chain);}}
w=qaapply(base,chain);if(*49176!=0){return 0;}

if(*49184==111){
if(((*68480<2)|((storage!=0)&(storage!=65)))|(w!=3)|(*(out+8)!=0)){q3(9);return 0;}
q14();if(*49184!=5){q3(10);return 0;}q14();
if(*49184==18){q14();}if(*49184!=6){q3(12);return 0;}
q14();if(*49184!=9){q3(10);return 0;}q14();return 0;}
if((*49184==108)|(*49184==110)){
builtin=*49184;
if((*68480<2)|((storage!=0)&(storage!=65))|(w!=65539)){q3(9);return 0;}
q14();if(*49184!=5){q3(10);return 0;}q14();d=q48();
if((d!=2)|(*69840!=0)|(*49176!=0)){q3(12);return 0;}
if(((builtin==108)&(*(*69832)!=65539))|((builtin==110)&(*(*69832)!=12))|(*(*69832+32)!=12)|(*49184!=6)){q3(12);return 0;}
q14();if(*49184!=9){q3(10);return 0;}q14();return 0;}
if((*49184==37)|(*49184==38)){
builtin=*49184;
if((storage&256)!=0){q3(10);return 0;}
if((*68480<2)|((builtin==37)&(w!=65539))|((builtin==38)&(w!=3))){q3(9);return 0;}
q14();if(*49184!=5){q3(10);return 0;}q14();d=q48();
if((d!=1)|((builtin==37)&(*(*69832)!=1))|((builtin==38)&(*(*69832)!=65539))|(*49184!=6)){q3(12);return 0;}
q14();if(*49184!=9){q3(10);return 0;}q14();return 0;}
cd=*out;cf=*(out+8);
while(*49176==0){
if(cf==0){q3(10);return 0;}
if((group!=0)|(*49184==5)){
if(q53(w,(cd<<8)|cf,storage|(group<<16))==1){return 0;}}
else{
if((storage&256)!=0){q3(10);return 0;}
qgdecl((cd<<8)|cf,w,storage&255);}
if(*49176!=0){return 0;}
if(*49184==9){q14();return 0;}
if(*49184!=10){q3(10);return 0;}
storage=storage|512;q14();
out=qtalloc(16);if(out==0){return 0;}group=0;chain=qachain(3,out);if(*49176!=0){return 0;}
if(chain!=0){if(*(chain+8)==4){group=chain;chain=*(chain);}}
w=qaapply(base,chain);if(*49176!=0){return 0;}cd=*out;cf=*(out+8);}
return 0;}
int q55(int i){
if(*49176!=0){return 0;}
int c=0;

c=*49224;
if(*68456<c+8){
q3(8);
return 0;}
*(73728+c)=i;
*49224=c+8;
return 0;}
int q56(int fi){
int i=0;
int p=0;
int c6=0;

i=0;
p=0;
while(p<fi){
c6=(*73224)+p*80;
if(*(c6+24)!=0){
i=i+1;}
p=p+1;}
return i;}
int q57(int d){int tag=qttag(d);int depth=qtdepth(d);if(63<depth){return 0;}
if((depth==0)&(16<=tag)&(tag<=19)){return 1;}if((tag==3)|(qtint(tag)==1)){return 1;}if((depth!=0)&(100<=tag)&(tag<4196)){return 1;}return 0;}
int qsgwire(int d){int tag=qttag(d);if((100<=tag)&(tag<4196)){tag=4;}return qtdepth(d)*1000+tag;}
int q58(int fi){
int c6=0;
int a2=0;
int ln=0;
int n=0;
int wd=0;
int c=0;
int at=0;
int e=0;
int rt=0;
int qi=0;
int p=0;

c6=(*73224)+fi*80;
a2=*c6;
ln=*(c6+8);
q55(ln);
n=0;
while(n<8){
wd=0;
c=0;
while(c<8){
at=n*8+c;
if(at<ln){
wd=wd|(q0(a2+at)<<(c*8));}
c=c+1;}
q55(wd);
n=n+1;}
e=*(c6+24);
rt=*(c6+32);
if(q57(rt)==0){
q3(16);
return 0;}
qi=0;
while(qi<*(c6+40)){
if((qaplane(qparam(c6,qi))==qparam(c6,qi))&(q57(qparam(c6,qi))==0)){
q3(16);
return 0;}
qi=qi+1;}
if(e==1){q55(qgbindfn(fi));}else{q55(2);}
q55(1+2*(e==3));
if(e==1){
q55(1);
q55(*(c6+16)-112);}
else{
q55(0);
q55(0);}
q55(*(c6+56));
q55(qsgwire(rt));
q55(*(c6+40));
p=0;
while((p<8)|(p<*(c6+40))){
if(p<*(c6+40)){
q55(qsgwire(qparam(c6,p)));}
else{
q55(0);}
p=p+1;}
return 0;}
int qlpool(){
int rec=*49400;int i=0;int size=0;
if(*49416==0){return 0;}q55(*49416);
while(rec!=0){
if(0<=*(rec+16)){
q55(*(rec+16));q55(*(rec+8));size=q16(*(rec+8),8);i=0;
while(i<size){q55(*(rec+32+i));i=i+8;}
}
rec=*rec;
}
return 0;
}
int q65(int sc){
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
f=*(49240);
typecount=0;changed=1;qgtypes(0);
fi=0;while(fi<f){rec=qsdir(0)+fi*80;
if(*(rec+24)!=0){tr=qsdir(16)+(*(rec+64)-100)*48;*(tr+40)=*(tr+40)|(1<<32);tk=0;while(tk<=*(rec+40)){
tref=*(rec+32);if(0<tk){tref=qparam(rec,tk-1);}
tag=qttag(tref);
if((100<=tag)&(tag<4196)){tr=qsdir(16)+(tag-100)*48;*(tr+40)=*(tr+40)|(1<<32);}
tk=tk+1;}}
fi=fi+1;}
tr=*69848;while(tr!=0){tag=qttag(*(tr+16));if((100<=tag)&(tag<4196)){t2=qsdir(16)+(tag-100)*48;*(t2+40)=*(t2+40)|(1<<32);}
tref=*(tr+24);while(tref!=0){tag=qttag(*(tref+8));if((100<=tag)&(tag<4196)){t2=qsdir(16)+(tag-100)*48;*(t2+40)=*(t2+40)|(1<<32);}tref=*tref;}tr=*tr;}
while(changed!=0){changed=0;fi=0;
while(fi<*(49272)){rec=qsdir(16)+fi*48;
if((*(rec+40)&(1<<32))!=0){tk=0;
while(tk<*(rec+24)){
tr=qsdir(20)+(*(rec+16)+tk)*40;tag=qttag(*(tr+16));
if((100<=tag)&(tag<4196)){tr=qsdir(16)+(tag-100)*48;
if((*(tr+40)&(1<<32))==0){*(tr+40)=*(tr+40)|(1<<32);changed=1;}}
tk=tk+1;}}
fi=fi+1;}}
fi=0;while(fi<*(49272)){
if((*(qsdir(16)+fi*48+40)&(1<<32))!=0){typecount=typecount+1;if((*(qsdir(16)+fi*48+40)&(1<<37))!=0){version=7;}}fi=fi+1;}
if(0<sc){
trailer=*(49224);
q55((65|(78<<8)|(75<<16)|(65<<24)|(84<<32)|(89<<40)|(49<<48)));q55(version);q55(0);q55(typecount);q55(sc);
fi=0;while(fi<*(49272)){
rec=qsdir(16)+fi*48;
if((*(rec+40)&(1<<32))!=0){
qaname(fi+100);

count=*(rec+24);q55((0<count)&((qaarray(fi+100)==0)|(0<*(rec+32))));q55(*(rec+32));
if(count==0){q55(0);}else{q55(*(rec+40)&65535);}
q55(count);
if(qctype(fi+100)!=0){q55(((*(rec+40))>>36)&1);q55(5);}
else{if(count==0){q55(0);}else{q55(((*(rec+40))>>16)&65535);}q55((*(rec+8)==0)+qaarray(fi+100)+3*((*(rec+40)&(1<<34))!=0));}
tk=0;while(tk<count){t2=qsdir(20)+(*(rec+16)+tk)*40;
if(qctype(fi+100)!=0){payload=112;ti=0;while(ti<7){byte=(tk>>(ti*4))&15;byte=48+byte;if(57<byte){byte=byte+7;}payload=payload|(byte<<((ti+1)*8));ti=ti+1;}q55(payload);ti=1;while(ti<8){q55(0);ti=ti+1;}}
else{if(qaarray(fi+100)==1){q55(101|(108<<8)|(101<<16)|(109<<24)|(101<<32)|(110<<40)|(116<<48));ti=1;while(ti<8){q55(0);ti=ti+1;}}
else{name=*(t2);len=*(t2+8);
ti=0;while(ti<8){payload=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){payload=payload|(q0(name+byte)<<(tj*8));}tj=tj+1;}
q55(payload);ti=ti+1;}
}

}
qtref(*(t2+16));
q55(*(t2+24));q55(*(t2+32)&((1<<31)|((1<<30)-1)));tk=tk+1;}}
fi=fi+1;}
fi=0;while(fi<f){rec=qsdir(0)+fi*80;
if(*(rec+24)!=0){name=*(rec);len=*(rec+8);
ti=0;while(ti<8){payload=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){payload=payload|(q0(name+byte)<<(tj*8));}tj=tj+1;}
q55(payload);ti=ti+1;}

if(*(rec+24)==1){q55(qgbindfn(fi)|((*(rec+56))<<2));}else{q55(2|((*(rec+56))<<2));}q55(*(rec+40));tk=0;
while((tk<9)|(tk<=*(rec+40))){tref=0;
if(tk==0){tref=*(rec+32);}else{if(tk<=*(rec+40)){tref=qparam(rec,tk-1);}}
qtref(qtbare(tref));
tk=tk+1;}}
fi=fi+1;}
qgtypes(1);qpatch(trailer+16,*(49224)-trailer);
}
return 0<sc;
}
int q59(){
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

qgfinish();if(*49176!=0){return 0;}
nc=*49248;
p=0;
while(p<nc){
b=(*73240)+p*32;
fx=*(b+8);
t=(*73224)+fx*80;
if(*(t+24)==1){
q36(*b,*(t+16));}
else{
if(*(t+24)!=2){
q3(7);
return 0;}
}
p=p+1;}
ce=*49224;
if((ce<=112)&(*70112==0)&(*70040==0)){
q3(15);
return 0;}
ls=ce;
if((ls&7)!=0){if(*68456-ls<4){q3(8);return 0;}ankastore32(73728+ls,0);ls=ls+4;*49224=ls;}
litlen=0;
if(2<=*68480){
fi=0;
while(fi<*49240){
fn=(*73224)+fi*80;
if(*(fn+24)==1){frames=frames+1;}
fi=fi+1;}
q55(12343|(20529<<16));q55(7);q55(ce-112);q55(frames);
fi=0;
while(fi<*49240){
fn=(*73224)+fi*80;
if(*(fn+24)==1){
rec=(*73256)+fi*64;
if((1<<26)<=ordinal){q3(35);return 0;}qipatch(112+*rec,(44<<26)|ordinal);
q55(*rec);q55(*(rec+8));q55(*(rec+16));q55(*(rec+24));
index=0;
while(index<*(rec+24)){
local=*(rec+32);
while(*local!=index){local=*(local+8);}
q55(*(rec+16)+*(local+16));q55(*(local+24));q55(*(local+32));q55(*(local+40));
index=index+1;}
ordinal=ordinal+1;}
fi=fi+1;}
if(*49416==0){q55(0);}qlpool();
qgmanifest(q56(*49240));
qcmemit(ce-112,q56(*49240)+*70112);
litlen=*49224-ls;}
so=*49224;
f=*49240;
sc=0;
p=0;
while(p<f){
t2=(*73224)+p*80;
if(*(t2+24)!=0){
q58(p);
sc=sc+1;}
p=p+1;}
qgsymbols();sc=sc+*70112;
ro=*49224;
g=0;
p=0;
while(p<nc){
b2=(*73240)+p*32;
f2=*(b2+8);
t3=(*73224)+f2*80;
if(*(t3+24)==2){
q55(1);
q55(*b2-112);
q55(4);
q55(1+(qiget(*b2)>>26==47));
q55(q56(f2));
q55(0);
g=g+1;}
p=p+1;}
typed=q65(sc);
cg=*49224;
mg=65|(78<<8)|(75<<16)|(65<<24)|(79<<32)|(77<<40)|(49<<48);
*73728=mg;
*73736=6;
*73744=112;
*73752=cg;
*73760=112;
*73768=ce-112;
*73776=4;
*73784=ls;
*73792=litlen;
*73800=8;
*73808=so;
*73816=sc;
*73824=ro;
*73832=g;
return 0;}
int main(){
int ag=0;
int limit=0;
int be=0;
int ci=0;

ag=28672;
if(*68488!=0){ag=*68488;}
limit=20472;
if(*68496!=0){limit=*68496;}
be=*ag;
if(limit<be){
return 0-1;}
*49152=0;
*49160=be;
*49168=ag+8;
*49176=0;
if(btinit()==0){return 0-1;}
*49184=0;
*49192=0;
*49200=0;
*49208=0;
*49224=112;
*49240=0;
*49248=0;
*49264=0;
*49272=0;
*49280=0;
*49288=0;
*49296=0;
*49312=0;
*49320=0;
*49344=0;
*49352=0;
*49360=0-1;
*69880=0;*69848=0;*69856=0;*69864=0;*69872=0;qgreset();*49400=0;*49408=0;*49416=0;*49424=0;*49576=0;*49432=0;*49440=0;*49448=0;
*68456=*68472;
*69664=0;*69672=0;*69680=0;*69688=0;*69696=0;*69704=0;*69712=0;*69720=0;*69736=0;*69744=0;*69752=0;
int groups=0;int reset=0;
*69888=0;
if(qiclassify()==1){
groups=*49240;
*49152=0;reset=49184;while(reset<=49576){*reset=0;reset=reset+8;}
*49224=112;*49360=0-1;*68456=*68472;
*68504=0;*68512=0;*68520=0;
*69664=0;*69672=0;*69704=0;*69712=0;*69720=0;*69752=0;
*69832=0;*69840=0;*69848=0;*69856=0;*69864=0;*69872=0;*69888=0;
qgreset();*70040=groups;
qiclassify();}
if(*49176==0){q59();}
if(*49176!=0){
return 0-1;}
ci=syscall(5,73728,0,0);
return 0;}


int qtalloc(int bytes){
int at=*68456-q16(bytes,8);int i=0;
if((at<0)|(at<*49224+8)){q3(8);return 0;}
*68456=at;at=qsdir(32)+at;
while(i<bytes){*(at+i)=0;i=i+8;}return at;
}
int qtnode(int d){
int at=*49504;
if((d<16384)|(65535<d)){return 0;}
while(at!=0){if(*(at+8)==d){return at;}at=*at;}
q3(10);return 0;
}
int qtbare(int d){int at=qtnode(d);if(at!=0){return *(at+16);}return d;}
int qtqual(int d){int at=qtnode(d);if(at!=0){return *(at+24);}return 0;}
int qtwith(int d,int quals){
int at=*49504;int base=qtbare(d);int q=qtqual(d)|quals;
if(q==0){return d;}
if(qaarray(base)==1){return qamake(qtwith(qaelem(base),q),qacount(base));}
while(at!=0){if((*(at+16)==base)&(*(at+24)==q)){return *(at+8);}at=*at;}
if(49151<=*49512){q3(8);return 0;}
at=qtalloc(32);if(at==0){return 0;}
*at=*49504;*(at+8)=16384+*49512;*(at+16)=base;*(at+24)=q;
*49512=*49512+1;*49504=at;return *(at+8);
}
int qtint(int d){d=qtbare(d);return (d==1)|(d==2)|((5<=d)&(d<=15));}
int qtunsigned(int d){d=qtbare(d);return (d==2)|(d==5)|(d==7)|(d==9)|(d==10)|(d==12)|(d==14);}
int qtrank(int d){d=qtbare(d);if(d==5){return 0;}if((d==2)|(d==6)|(d==7)){return 1;}
if((d==8)|(d==9)){return 2;}if((d==1)|(d==10)|(d==15)){return 3;}if((d==11)|(d==12)){return 4;}return 5;}
int qtbits(int d){int rank=qtrank(d);if(rank==0){return 1;}if(rank==1){return 8;}if(rank==2){return 16;}return 64;}
int qtpromote(int d){d=qtbare(d);if((qtrank(d)<3)|(d==15)){return 1;}return d;}
int qtcommon(int a,int b){int rank=0;int u=0;a=qtpromote(a);b=qtpromote(b);
rank=qtrank(a);if(rank<qtrank(b)){rank=qtrank(b);}u=qtunsigned(a)|qtunsigned(b);
if(rank==3){if(u==1){return 10;}return 1;}return 11+(rank-4)*2+u;
}
int qtwidth(int d){int n=q24(d);if(n==4){return 2;}if(n==1){return 0;}if(n==2){return 1;}return 3;}
int qtconvert(int d){
int n=0;int jump=0;
if(qtint(d)==0){return 0;}
d=qtbare(d);n=qtbits(d);
if(n==1){q35(q32(21,0,4,0));q35(q32(22,4,0,0));q35((48<<26)|2);q35(q32(22,4,0,1));return 0;}
if(n<64){q35(q32(22,12,0,64-n));q35(q33(6,4,4,12));jump=8;if(qtunsigned(d)==1){jump=7;}q35(q33(jump,4,4,12));}
return 0;
}
int qtconstant(int value,int d){int n=qtbits(d);int mask=0;
if(n==1){return value!=0;}if(n==64){return value;}
mask=(1<<n)-1;value=value&mask;
if((qtunsigned(d)==0)&((1<<(n-1))<=value)){value=value-(1<<n);}return value;
}
int qtult(int a,int b){if((a>>1)!=(b>>1)){return (a>>1)<(b>>1);}return (a&1)<(b&1);}
int qtudiv(int a,int b){int q=0;int r=0;if(b==0){q3(33);return 0;}
if(b<0){return 1-qtult(a,b);}q=(a>>1)/b;r=(a>>1)%b;
q=q+q;r=r+r+(a&1);if(qtult(r,b)==0){q=q+1;}return q;
}
int qtprec(int token){
if(token==45){return 1;}if(token==44){return 2;}if(token==33){return 3;}
if(token==75){return 4;}if(token==12){return 5;}if((token==29)|(token==30)){return 6;}
if((token==27)|(token==28)|(token==46)|(token==47)){return 7;}
if((token==31)|(token==32)){return 8;}if((token==21)|(token==22)){return 9;}
if((token==11)|(token==51)|(token==52)){return 10;}return 0;
}

int qtnumber(){
int value=0;int base=10;int c=q1();int digit=0;int count=0;int prev=0;
int limit=((6553<<48)|(39321<<32)|(39321<<16)|39321);int last=5;int u=0;int l=0;int lc=0;int d=1;
if(c==48){base=8;limit=(1<<61)-1;last=7;
if((q0(*49152+1)==120)|(q0(*49152+1)==88)){base=16;limit=(1<<60)-1;last=15;q2();q2();}
else{if((q0(*49152+1)==98)|(q0(*49152+1)==66)){base=2;limit=(1<<63)-1;last=1;q2();q2();}}}
c=q1();digit=q9(c);
while((0<=digit)|(c==39)){
if(c==39){if(prev==0){q3(3);return 0;}prev=0;q2();}
else{if((base<=digit)|(qtult(limit,value)==1)|((value==limit)&(last<digit))){q3(3);return 0;}
value=value*base+digit;count=count+1;prev=1;q2();}
c=q1();digit=q9(c);}
if((count==0)|(prev==0)){q3(3);return 0;}
if((c==85)|(c==117)){u=1;q2();c=q1();}
if((c==76)|(c==108)){lc=c;l=1;q2();c=q1();if(c==lc){l=2;q2();c=q1();}}
if((c==85)|(c==117)){if(u!=0){q3(3);return 0;}u=1;q2();c=q1();}
if((q6(c)==1)|(c==46)|(c==39)){q3(3);return 0;}
if(value<0){if((base==10)&(u==0)){q3(3);return 0;}u=1;}
if(l==0){d=1;if(u==1){d=10;}}else{d=9+l*2+u;}
*49456=d;*49192=value;*49184=4;return 0;
}

int qtarith(int op,int a,int b){
int d=qtcommon(a,b);int u=qtunsigned(d);int code=0;int cond=0;int construction=(*68480==1)|(*68480==3);
if((qtint(a)==0)|(qtint(b)==0)){q3(9);return 0;}
if((op==31)|(op==32)){d=qtpromote(a);u=qtunsigned(d);}
if(op==21){code=24;if((u==1)|(construction==1)){code=1;}}
if(op==22){code=25;if((u==1)|(construction==1)){code=2;}}
if(op==11){code=26;if((u==1)|(construction==1)){code=11;}}
if(op==51){code=12+u*2;}if(op==52){code=13+u*2;}
if(op==31){code=27+u;if(construction==1){code=6;}}
if(op==32){code=29+u;if(construction==1){code=7;}}
if(op==12){code=3;}if(op==33){code=4;}if(op==75){code=5;}
if(code!=0){q35(q33(code,4,5,4));return d;}
if((op==27)|(op==28)|(op==29)|(op==30)|(op==46)|(op==47)){
if(u==1){q35(q32(22,12,0,1));q35(q32(22,10,0,63));q35(q33(6,12,12,10));q35(q33(5,5,5,12));q35(q33(5,4,4,12));}
q35(q33(9,0,5,4));q35(q32(22,4,0,0));
if(op==27){cond=3;}if(op==28){cond=5;}if(op==29){cond=1;}if(op==30){cond=0;}if(op==46){cond=4;}if(op==47){cond=2;}
q35((48<<26)|(cond<<22)|2);q35(q32(22,4,0,1));return 1;}
q3(9);return 0;
}
int qtunary(int op,int d){
int code=25;if((op==73)&(q18(d)==1)){qbooltruth(d);q35(q32(22,5,0,1));q35(q33(5,4,4,5));return 1;}if(qtint(d)==0){q3(9);return 0;}d=qtpromote(d);
if(op==21){return d;}
if(op==22){if((qtunsigned(d)==1)|(*68480==1)|(*68480==3)){code=2;}q35(q32(22,5,0,0));q35(q33(code,4,5,4));return d;}
if(op==73){qbooltruth(d);q35(q32(22,5,0,1));q35(q33(5,4,4,5));return 1;}
if(op==74){q35(q32(22,5,0,0-1));q35(q33(5,4,4,5));return d;}
q3(9);return 0;
}

int qtlookup(int ns,int nl,int tags){
int at=*49520;int kind=0;
while(at!=0){kind=*(at+24);if(((((kind==4)|(kind==5)|(kind==7)))==tags)&(q15(ns,nl,*(at+8),*(at+16))==1)){return at;}at=*at;}
return 0;
}
int qtbind(int name,int kind,int value){
int at=qtlookup(name>>8,name&255,((kind==4)|(kind==5)|(kind==7)));int ns=name>>8;int nl=name&255;
if((*49528==0)&((kind==1)|(kind==3))){
int fi=q38(ns,nl);if(fi>=0){if((*(qsdir(0)+fi*80+72)&16)!=0){q3(10);return 0;}}}
if(at!=0){if((*(at+40)==*49528)){
if((kind==1)&(*(at+24)==1)&(*(at+32)==value)){return 0;}
q3(10);return 0;}}
at=qtalloc(48);if(at==0){return 0;}
*at=*49520;*(at+8)=ns;*(at+16)=nl;*(at+24)=kind;*(at+32)=value;*(at+40)=*49528;*49520=at;return 0;
}
int qtfold(int packed,int a,int b){
int op=packed&255;int type=packed>>8;int u=qtunsigned(type);int r=0;int bad=0;int max=(1<<63)-1;int min=1<<63;
if(op==21){r=a+b;if((u==0)&(((a<0)==(b<0))&((r<0)!=(a<0)))){bad=1;}}
if(op==22){r=a-b;if((u==0)&(((a<0)!=(b<0))&((r<0)!=(a<0)))){bad=1;}}
if(op==11){r=a*b;if(u==0){if(((a==min)&(b==0-1))|((b==min)&(a==0-1))){bad=1;}
else{if(b!=0){if(r/b!=a){bad=1;}}}}}
if((op==51)|(op==52)){
if((b==0)|((u==0)&(a==min)&(b==0-1))){bad=1;}
else{if(u==1){r=qtudiv(a,b);if(op==52){r=a-r*b;}}
else{if(op==51){r=a/b;}else{r=a%b;}}}}
if((op==31)|(op==32)){
if((b<0)|(63<b)){bad=1;}else{
if(op==31){r=a<<b;if((u==0)&((a<0)|(max>>b<a))){bad=1;}}
else{r=a>>b;if((u==0)&(a<0)&(b!=0)){r=r|((0-1)<<(64-b));}}}}
if(op==12){r=a&b;}if(op==33){r=a|b;}if(op==75){r=(a|b)&((0-1)-(a&b));}
if(op==29){r=a==b;}if(op==30){r=a!=b;}
if((op==27)|(op==28)|(op==46)|(op==47)){
if(u==1){r=qtult(a,b);}else{r=a<b;}
if(op==28){r=r|(a==b);}if(op==46){r=(r==0)&(a!=b);}if(op==47){r=r==0;}}
if(op==44){r=(a!=0)&(b!=0);}if(op==45){r=(a!=0)|(b!=0);}
if((bad==1)&(*49488==0)&(*49424==0)&(*68480!=1)&(*68480!=3)){q3(33);}return r;
}

int qcountparse(){
int measure=*49184==23;int d=0;int count=0;int out=0;
if(*49176!=0){return 0;}
int ac0=*49224;
int ac1=*68456;
int ac2=*49296;
int ac3=*68504;
int ac4=*68512;
int ac5=*49400;
int ac6=*49408;
int ac7=*49416;
int ac8=*49424;
int ac9=*49432;
int ac10=*49440;
int ac11=*49448;
int ac12=*49272;
int ac13=*49280;
int ac14=*49504;
int ac15=*49512;
int ac16=*49520;
int ac17=*49528;
int ac18=*49536;
int ac19=*49544;
int ac20=*49480;
int ac21=*49488;
int ac22=*49496;
int ac23=*49552;
int ac24=*49560;
int ac25=*49568;
int ac26=*49368;
int ac27=*49320;
int ac28=*69672;
int ac29=*69752;
int ac30=*69832;
int ac31=*69840;
int ac32=*69848;
int ac33=*69856;
int ac34=*69864;
int ac35=*69872;
int ac36=*49576;
*49424=*49424+1;*49576=1+measure;*69752=0;*49488=0;
q14();if(*49184!=5){q3(12);}
q14();
if(qtstart()==1){
out=qtalloc(16);
if(out!=0){d=qtspec(0);d=qadecl(d,1,out);if(*(out+8)!=0){q3(10);}}
}else{d=q47(256+measure);if((measure==1)&((d&(1<<47))!=0)){q3(9);}d=d&((1<<32)-1);}
if(*49176==0){
if(measure==1){count=q24(d);if((*49184!=6)|(count<=0)){q3(33);}}
else{
if((*49184!=6)|(qaarray(d)==0)){q3(9);}
else{count=qacount(d);if((count<=0)|(qsglimit(2)<count)|(q24(d)<=0)){q3(13);}}
}}
*49224=ac0;
*68456=ac1;
*49296=ac2;
*68504=ac3;
*68512=ac4;
*49400=ac5;
*49408=ac6;
*49416=ac7;
*49424=ac8;
*49432=ac9;
*49440=ac10;
*49448=ac11;
*49272=ac12;
*49280=ac13;
*49504=ac14;
*49512=ac15;
*49520=ac16;
*49528=ac17;
*49536=ac18;
*49544=ac19;
*49480=ac20;
*49488=ac21;
*49496=ac22;
*49552=ac23;
*49560=ac24;
*49568=ac25;
*49368=ac26;
*49320=ac27;
*69672=ac28;
*69752=ac29;
*69832=ac30;
*69840=ac31;
*69848=ac32;
*69856=ac33;
*69864=ac34;
*69872=ac35;
*49576=ac36;
if(*49176!=0){return 0;}
q14();return count;
}

int qcfice(int floor){
int j=*49184;int a=0;int b=0;int type=1;int right=1;int op=0;int prec=0;int inactive=0;
if(j==106){a=qcountparse();type=12;}else{if(j==4){a=*49192;type=*49456;q14();}
else{if(j==3){a=q30(*49200,*49208);if(*49496==0){q3(33);return 0;}q14();}
else{if(j==5){q14();if(qtstart()==1){type=q26();if((qtint(type)==0)|(*49184!=6)){q3(33);return 0;}q14();a=qtice(11);a=qtconstconvert(a,type);}else{a=qtice(1);type=*49480;if(*49184!=6){q3(33);return 0;}q14();}}
else{if((j==21)|(j==22)|(j==73)|(j==74)){
q14();a=qtice(11);type=qtpromote(*49480);
if(j==22){a=qtfold(22|(type<<8),0,a);}if(j==74){a=(0-1)-a;}if(j==73){a=a==0;type=1;}}
else{if(j==23){
a=qszlit();if(*49176!=0){return 0;}
if(a==0){q4();if(q1()==40){a=qcountparse();}else{
q14();if(*49184==23){qtice(11);type=*49480;}else{if(*49184!=4){q3(33);return 0;}type=*49456;q14();}
a=q24(type);if(a<=0){q3(33);return 0;}}}
type=12;}
else{q3(33);return 0;}}}}}}
while(*49176==0){op=*49184;prec=qtprec(op);if((prec==0)|(prec<floor)){*49480=type;return a;}
q14();inactive=*49488;if(((op==44)&(a==0))|((op==45)&(a!=0))){*49488=1;}
b=qtice(prec+1);right=*49480;*49488=inactive;
if((op==31)|(op==32)){type=qtpromote(type);}else{type=qtcommon(type,right);}
a=qtfold(op|(type<<8),a,b);
if((op==27)|(op==28)|(op==29)|(op==30)|(op==46)|(op==47)|(op==44)|(op==45)){type=1;}}
*49480=type;return a;
}
int qtstart(){int j=*49184;if(j==107){return 1;}if((j==1) | (j==97)|(j==19)|(j==18)|(j==15)|(j==17)|((57<=j)&(j<=67))){return 1;}
if(j==3){return q20(*49200,*49208)>0;}return 0;}
int qtspec(int allowed){
int inl=0;int j=0;int sign=0;int shorts=0;int longs=0;int plain=0;int qual=0;int storage=0;int d=0;
int ns=0;int nl=0;int tag=0;int seen=0;
while(*49176==0){j=*49184;
if(j==107){if(allowed==0){q3(10);return 0;}inl=256;q14();}
else{if((j==62)|(j==63)){qual=qual|(1<<(j-62));q14();}
else{if((64<=j)&(j<=67)){if((storage!=0)|(*49576!=0)){q3(10);return 0;}storage=j;q14();}
else{if((j==57)|(j==58)){if(sign!=0){q3(10);return 0;}sign=j-56;seen=1;q14();}
else{if(j==59){if(shorts!=0){q3(10);return 0;}shorts=1;seen=1;q14();}
else{if(j==60){longs=longs+1;seen=1;q14();}
else{if((j==1)|(j==19)|(j==18)|(j==61)){if((plain!=0)|(d!=0)){q3(10);return 0;}plain=j;seen=1;q14();}
else{if((j==15)|(j==17)|(j==97)){
if((seen!=0)|(d!=0)){q3(10);return 0;}q14();ns=*49200;nl=*49208;tag=0-1;
if(*49184==3){q14();tag=qtlookup(ns,nl,1);}else{ns=*49152;nl=0;}
if((*49576!=0)&((*49184==7)|(tag<=0))&((*49576!=2)|(nl!=0)|(j!=15)|(*49184!=7))){q3(10);return 0;}
if((j==15)|(j==97)){
if(*49184==7){tag=q28(ns,nl,j==97);d=100+tag;}
else{if(tag==0){tag=q23(ns,nl,j==97);d=100+tag;}
else{if(*(tag+24)!=(4+(j==97)*3)){q3(10);return 0;}d=100+*(tag+32);}}}
else{
if(*49184==7){q31(ns,nl);d=15;}
else{if(tag==0){q3(10);return 0;}if(*(tag+24)!=5){q3(10);return 0;}d=15;}}
seen=1;
}
else{if((j==3)&(seen==0)&(d==0)){d=q20(*49200,*49208);if(d<=0){q3(10);return 0;}seen=1;q14();}
else{j=0;}}}}}}}}
if(j==0){
if((seen==0)|(2<longs)|((shorts!=0)&(longs!=0))){q3(10);return 0;}
if(d==0){
if((plain==18)|(plain==61)|(plain==19)){
if((shorts!=0)|(longs!=0)|((plain!=19)&(sign!=0))){q3(10);return 0;}
if(plain==18){d=3;}if(plain==61){d=5;}if(plain==19){d=2;if(sign!=0){d=5+sign;}}}
else{d=1;if(sign==2){d=10;}if(shorts==1){d=8+(sign==2);}if(longs!=0){d=9+longs*2+(sign==2);}}}
else{if((sign!=0)|(shorts!=0)|(longs!=0)|(plain!=0)){q3(10);return 0;}}
*49544=storage|inl;return qtwith(d,qual);
}}}
return 0;
}
int qtdeclarator(int base){int qual=0;
while((*49184==11)&(*49176==0)){q14();base=q17(base);qual=0;
while((*49184==62)|(*49184==63)){qual=qual|(1<<(*49184-62));q14();}base=qtwith(base,qual);}
return base;}

int qtlocal(int isalias){
int base=0;int d=0;int ns=0;int nl=0;int slot=0;int type=0;int out=0;int count=0;int storage=0;
if(isalias==1){q14();}base=qtspec(1);
storage=*49544;if((isalias==1)&(storage!=0)){q3(10);return 0;}
if(*49184==9){if((storage&256)!=0){q3(10);return 0;}q14();return 0;}
while(*49176==0){
out=qtalloc(16);if(out==0){return 0;}d=qadecl(base,0,out);ns=*out;nl=*(out+8);
if(*49176!=0){return 0;}
if(isalias==1){q21(ns,nl,d);}
else{if(*49184==5){q53(d,(ns<<8)|nl,storage);}
else{
if((storage&256)!=0){q3(10);return 0;}
if((storage==64)|(storage==65)){qgdecl((ns<<8)|nl,d,storage);}else{
if((qaarray(d)==1)&(qacount(d)==0)){count=qainfer(qaelem(d));d=qamake(qaelem(d),count);if(*49176!=0){return 0;}}
slot=q43(ns,nl,d,1);if(*49176!=0){return 0;}
if((100<=qtbare(d))&(qtbare(d)<4196)){if(2<=*68480){qsgdecl(slot,qtbare(d),1);}else{if(*49184==20){q3(9);return 0;}}}
else{if(*49184==20){q14();type=q47(1);if(q42(d,type)==0){q3(9);return 0;}q46(slot,d);}}
}}}
if(*49176!=0){return 0;}
if(*49184==9){q14();return 0;}if(*49184!=10){q3(10);return 0;}q14();
}return 0;}

int qtdepth(int d){int n=0;while(q18(d)==1){n=n+1;if(63<n){q3(16);return 0;}d=q19(d);}return n;}
int qttag(int d){int n=0;while(q18(d)==1){n=n+1;if(63<n){q3(16);return 0;}d=q19(d);}d=qtbare(d);if(d==15){return 1;}return d;}
int qtquals(int d,int part){int n=0;int result=0;int q=0;
while(n<64){q=qtqual(d);if((n>>5)==part){result=result|(q<<((n&31)*2));}
if(q18(d)==0){return result;}d=q19(d);n=n+1;}q3(16);return 0;}
int qtref(int d){int tag=qttag(d);int depth=qtdepth(d);int rec=0;int name=0;int len=0;int i=0;int j=0;int byte=0;int payload=0;
if((100<=tag)&(tag<4196)){q55(4);q55(depth);qaname(tag);}else{q55(tag);q55(depth);while(i<8){q55(0);i=i+1;}}
q55(qtquals(d,0));q55(qtquals(d,1));return 0;}

int qtregconvert(int reg,int d){
if((reg!=4)&(qtbare(d)==5)){
q35(q32(21,0,reg,0));q35(q32(22,reg,0,0));q35((48<<26)|2);q35(q32(22,reg,0,1));return 0;}

if((qtint(d)==0)|(qtbits(d)==64)){return 0;}
if(reg!=4){q35(q33(10,11,4,0));q35(q33(10,4,reg,0));}
qtconvert(d);if(reg!=4){q35(q33(10,reg,4,0));q35(q33(10,4,11,0));}return 0;}
int qtrawop(int d,int write){int size=q24(d);if(size==1){return 36+write;}if(size==2){return 23+write*8;}return 32+write;}

int qtconstconvert(int value,int d){int bits=qtbits(d);if(qtbare(d)==5){return value!=0;}if(bits<64){value=value&((1<<bits)-1);if((qtunsigned(d)==0)&((value>>(bits-1))!=0)){value=value|((0-1)<<bits);}}return value;}
int qtconstbinary(int op,int a,int b){int d=qtcommon(a,b);if((op==31)|(op==32)){d=qtpromote(a);}return qtfold(op|(d<<8),*49560,*49568);}

int qcfword(int token){
if(token==76){return 21;}if(token==77){return 22;}
if(token==78){return 11;}if(token==79){return 51;}if(token==80){return 52;}
if(token==81){return 31;}if(token==82){return 32;}if(token==83){return 12;}
if(token==84){return 75;}if(token==85){return 33;}return 0;
}
int qcfcharge(int kind){
int at=69664+kind*8;int cap=*(69600+kind*8);
if((cap<=0)|(*at>=cap)){q3(34);return 0;}
*at=*at+1;if(kind<2){if(*(69736+kind*8)<*at){*(69736+kind*8)=*at;}}return 1;
}
int qcfbranch(int cond){
int at=*49224;
if(qcfcharge(3)==0){return at;}
q35((48<<26)|(cond<<22));return at;
}
int qcfpatch(int at,int target){
int delta=target-at;int insn=0;int end=*49224;
if(*49176!=0){return 0;}
if((at<112)|(end<116)|((at&3)!=0)|(end-4<at)|(*68456<end)|(*68472<end)|(target<112)|(end<target)|((delta&3)!=0)|((0-(1<<23))>delta)|((1<<23)-4<delta)){q3(35);return 0;}
insn=qiget(at);insn=(insn&((63<<26)|(15<<22)))|((delta>>2)&((1<<22)-1));
return qipatch(at,insn);
}
int qcfjump(int target){int at=qcfbranch(15);return qcfpatch(at,target);}
int qcfsave(int d){
int slot=0;
if((100<=qtbare(d))&(qtbare(d)<4196)){d=q17(3);}
if(2<=*68480){slot=q60(d,1);q61(4,d,slot);return slot;}
*49296=*49296+8;if(qsglimit(1)<*49296){q3(13);return 0;}slot=0-*49296;q35(q32(33,4,13,slot));return slot;
}
int qcfload(int reg,int d,int slot){
if((100<=qtbare(d))&(qtbare(d)<4196)){d=q17(3);}
if(2<=*68480){q62(reg,d,slot);return 0;}
q35(q32(32,reg,13,slot));return 0;
}
int qcfstore(int d,int slot){
qtconvert(d);qcfload(6,q17(d),slot);
if(2<=*68480){if(q18(d)==1){q35(q32(41,4,6,0));}else{q35(q33(43,4,6,0)+qtwidth(d));}}
else{q35(q32(qtrawop(d,1),4,6,0));}
return qtbare(d);
}
int qcfcalc(int op,int left,int right){
int size=0;int checked=0;
if(q18(left)==1){
if(((op!=21)&(op!=22))|(qtint(right)==0)){q3(9);return 0;}
size=q24(q19(left));if(size<=0){q3(9);return 0;}
q35(q33(10,12,4,0));
if(qtunsigned(right)==1){q35(q32(21,0,12,0));checked=qcfbranch(3);q35(q32(22,0,0,0));q35(q33(39,4,0,12));qcfpatch(checked,*49224);}
if(op==22){q35(q32(22,4,0,0));q35(q33(25,12,4,12));}
qsgscale(size);return qtbare(left);
}
q35(q33(10,5,6,0));return qtarith(op,left,right);
}
int qcfupdate(int packed,int op,int post){
int d=packed&((1<<32)-1);int dst=0;int old=0;int value=0;
if(((((packed>>33)&1))!=1)|((qtqual(d)&1)!=0)|((qtint(d)==0)&(q18(d)==0))){q3(9);return 0;}
qcfaccess(((packed>>48)&65535),1);dst=qcfsave(q17(d));if((packed&(1<<47))!=0){q37(1);d=qbfapply(packed,dst,op,1|(post<<32));*(49552)=0;*(49368)=0;return d;}qvalue(packed);old=qcfsave(d);
q37(1);qcfload(6,d,old);qcfcalc(op,d,1);
if(post==1){value=qcfsave(d);qcfload(4,d,old);old=qcfsave(d);qcfload(4,d,value);}

qcfstore(d,dst);if(post==1){qcfload(4,d,old);}
*49552=0;*49368=0;return qtbare(d);
}
int qcfcommon(int left,int right){
int a=left&((1<<32)-1);int b=right&((1<<32)-1);int aq=0;int bq=0;int base=0;
if((qtint(a)==1)&(qtint(b)==1)){return qtcommon(a,b);}
if((q18(a)==1)&((right>>32)&1)){return a;}
if((q18(b)==1)&((left>>32)&1)){return b;}
if((q18(a)==1)&(q18(b)==1)){
if((qctype(a)!=0)|(qctype(b)!=0)){if(qacompat(a,b)==0){q3(9);return 0;}return a;}
aq=q19(a);bq=q19(b);base=qtbare(aq);
if((base!=qtbare(bq))&(base!=3)&(qtbare(bq)!=3)){q3(9);return 0;}
if(qtbare(bq)==3){base=3;}
return q17(qtwith(base,qtqual(aq)|qtqual(bq)));
}
if((qtbare(a)==qtbare(b))&((qtbare(a)==3)|((100<=qtbare(a))&(qtbare(a)<4196)))){return qtbare(a);}
q3(9);return 0;
}
int qcfsnapshot(int d){
int source=0;int destination=0;int slot=0;
if((100<=qtbare(d))&(qtbare(d)<4196)){
source=qcfsave(q17(3));slot=q60(d,1);q35(q32(45,4,0,slot));destination=qcfsave(q17(3));
qsgcopy(destination,d|(1<<32),source);qcfload(4,q17(3),destination);
}return qcfsave(d);
}
int qcfconditional(int packed){
int a=0;int b=0;int sa=0;int sb=0;int z=0;int aj=0;int bj=0;int end=0;int type=0;
int inactive=*49488;int known=*49552;int value=*49560;int ak=0;int av=0;int bk=0;int bv=0;int effects=0;int trueeffects=0;
qbooltruth(qvalue(packed));q35(q32(21,0,4,0));z=qcfbranch(0);effects=*69752;*69752=0;q14();
if((known==1)&(value==0)){*49488=1;}
a=q47(0);a=a|((*49368)<<32);ak=*49552;av=*49560;
if((a&((1<<32)-1))!=3){sa=qcfsnapshot(a&((1<<32)-1));}
aj=qcfbranch(15);trueeffects=*69752;*69752=0;
if(*49184!=89){q3(4);return 0;}q14();qcfpatch(z,*49224);
*49488=inactive;if((known==1)&(value!=0)){*49488=1;}
b=qcfparse(2);b=qvalue(b)|(b&(1<<32));bk=*49552;bv=*49560;
if((b&((1<<32)-1))!=3){sb=qcfsnapshot(b&((1<<32)-1));}
bj=qcfbranch(15);*49488=inactive;qcfmerge(trueeffects,0);qcfmerge(effects,0);type=qcfcommon(a,b);
qcfpatch(aj,*49224);if(type!=3){qcfload(4,a&((1<<32)-1),sa);qtconvert(type);if((q18(type)==1)&(q18(a&((1<<32)-1))==0)){q35(q32(22,5,0,0));}}
end=qcfbranch(15);qcfpatch(bj,*49224);if(type!=3){qcfload(4,b&((1<<32)-1),sb);qtconvert(type);if((q18(type)==1)&(q18(b&((1<<32)-1))==0)){q35(q32(22,5,0,0));}}
qcfpatch(end,*49224);
*49552=known&ak&bk;*49560=bv;if(value!=0){*49560=av;}
*49368=(*49552==1)&(*49560==0)&(qtint(type)==1);return type|((*49368)<<32);
}
int qcfexpr(int floor){
int packed=qcfbinary(257);int d=0;int dst=0;int old=0;int right=0;int op=0;int type=0;int temp=0;int effects=0;int identity=0;
if(*49176!=0){return 0;}
if((*49184==88)&(floor<=2)){packed=qcfconditional(packed);}
if((floor<=1)&((*49184==20)|((76<=*49184)&(*49184<=85)))){
op=*49184;identity=((packed>>48)&65535);d=packed&((1<<32)-1);
if(((((packed>>33)&1))!=1)|((qtqual(d)&1)!=0)){q3(9);return 0;}
dst=qcfsave(q17(d));
if((op!=20)&((packed&(1<<47))==0)){if((qtint(d)==0)&(q18(d)==0)){q3(9);return 0;}qvalue(packed);old=qcfsave(d);}
effects=*69752;*69752=0;q14();right=q47(1);
if(qcfwritten(identity)==1){q3(37);return 0;}qcfmerge(effects,1);qcfaccess(identity,1);
if((packed&(1<<47))!=0){if(op==20){if(q42(d,right)==0){q3(9);return 0;}}else{if(qtint(right)==0){q3(9);return 0;}}if(op!=20){d=qbfapply(packed,dst,qcfword(op),right);}else{d=qbfstore(packed,dst);}}else{if(op==20){
if(q42(d,right)==0){q3(9);return 0;}
if((100<=qtbare(d))&(qtbare(d)<4196)){
temp=qcfsave(right);qsgcopy(dst,qtbare(d)|(1<<32),temp);qcfload(4,q17(d),dst);
}else{qcfstore(d,dst);}
}else{qcfload(6,d,old);type=qcfcalc(qcfword(op),d,right);if(q42(d,type)==0){q3(9);return 0;}qcfstore(d,dst);}
}packed=qtbare(d);*49552=0;*49368=0;
}
while((floor==0)&(*49184==10)&(*49176==0)){qvalue(packed);effects=*69752;*69752=0;q14();packed=qcfparse(1);packed=qvalue(packed);qcfmerge(effects,0);*49552=0;*49368=0;}
return packed;
}
int qcfparse(int floor){int result=0;if(qcfcharge(1)==0){return 0;}result=qcfexpr(floor);*69672=*69672-1;return result;}
int q47(int bu){
int result=0;int floor=bu&255;
if(*69672==0){*69752=0;}
if(qcfcharge(1)==0){return 0;}
if(floor<=1){result=qcfexpr(floor);if((bu&256)==0){result=qvalue(result);}}
else{result=qcfbinary(bu);}
*69672=*69672-1;return result;
}
int qcflink(int head){int at=qtalloc(24);if(at==0){return head;}*at=head;*(at+16)=*69720;*(at+8)=qcfbranch(15);return at;}
int qcffinish(int head,int target,int scope){
int skip=0;if(head==0){return 0;}skip=qcfbranch(15);
while((head!=0)&(*49176==0)){qcfpatch(*(head+8),*49224);qcfleave(*(head+16),scope,5);qcfjump(target);head=*head;}
qcfpatch(skip,*49224);return 0;
}
int qcfexpect(int token){if(*49184!=token){q3(4);return 0;}q14();return 1;}
int qcfcondition(){int type=q47(0);return qbooltruth(type);}
int qcfcontrol(int kind){
int at=qtalloc(80);if(at==0){return 0;}
*at=*69704;*(at+8)=kind;*(at+32)=*49520;*(at+64)=0-1;
*(at+56)=*69720;*69704=at;return at;
}
int qcfbreak(int token){
int at=*69704;int skip=1;
if(token==94){while((at!=0)&(skip==1)){if(*(at+8)==92){at=*at;}else{skip=0;}}}
if(at==0){q3(36);return 0;}
q14();qcfexpect(9);

if(token==93){*(at+16)=qcflink(*(at+16));}else{*(at+24)=qcflink(*(at+24));}
return 0;
}
int qcfloop(int kind){
int scope=*49520;int at=0;int test=0;int step=0;int body=0;int stop=0;int skip=0;int exit=0;
*49528=*49528+1;*68520=*68520+1;
if(qcfblock(1)==0){return 0;}q14();
if(kind==90){qcfexpect(5);if(qtstart()==1){qtlocal(0);}else{if(*49184!=9){q47(0);}qcfexpect(9);}}
else{if(kind==26){qcfexpect(5);}}
at=qcfcontrol(kind);if(at==0){return 0;}
if(kind!=91){
test=*49224;
if((kind==26)|(*49184!=9)){qcfcondition();q35(q32(21,0,4,0));stop=qcfbranch(0);}
if(kind==90){qcfexpect(9);skip=qcfbranch(15);step=*49224;if(*49184!=6){q47(0);}qcfexpect(6);qcfjump(test);qcfpatch(skip,*49224);}
else{qcfexpect(6);step=test;}
body=*49224;q50(0);qcffinish(*(at+24),step,*(at+56));qcfjump(step);
}else{
body=*49224;q50(0);qcfexpect(26);qcfexpect(5);test=*49224;qcffinish(*(at+24),test,*(at+56));
qcfcondition();qcfexpect(6);qcfexpect(9);q35(q32(21,0,4,0));skip=qcfbranch(1);qcfpatch(skip,body);
}
exit=qcfbranch(15);qcffinish(*(at+16),exit,*(at+56));qcfpatch(exit,*49224);if(stop!=0){qcfpatch(stop,*49224);}
*69704=*at;qcfleave(*69720,(*(*69720)),5);*69720=(*(*69720));*49520=scope;*49528=*49528-1;*68520=*68520-1;
return (kind==90)&(stop==0)&(*(at+16)==0);
}
int qcfswitch(){
int at=0;int value=0;int slot=0;int skip=0;int end=0;int label=0;int jump=0;int depth=0;int returned=0;int parent=*69712;
q14();qcfexpect(5);value=q47(0);if(qtint(value)==0){q3(9);return 0;}value=qtpromote(value);slot=qcfsave(value);qcfexpect(6);
at=qcfcontrol(92);if(at==0){return 0;}*(at+48)=value;*69712=at;
skip=qcfbranch(15);returned=q50(0);end=qcfbranch(15);qcfpatch(skip,*49224);
label=*(at+40);
while((label!=0)&(*49176==0)){
q37(*(label+8));qcfload(6,value,slot);q35(q33(9,0,6,4));jump=qcfbranch(1);qcfleave(*(label+24),*(at+56),4);qcfjump(*(label+16));qcfpatch(jump,*49224);label=*label;
}
if(0<=*(at+64)){qcfleave(*(at+72),*(at+56),4);qcfjump(*(at+64));}
jump=qcfbranch(15);qcffinish(*(at+16),jump,*(at+56));qcfpatch(jump,*49224);qcfpatch(end,*49224);*69704=*at;*69712=parent;return 3*(returned==3);
}
int qcfcase(int token,int compound){
int at=*69712;int value=0;int label=0;int old=0;
if(at==0){q3(36);return 0;}q14();
if(token==95){
value=qtice(1);value=qtconstconvert(value,*(at+48));old=*(at+40);
while((old!=0)&(*49176==0)){if(qcfcharge(4)==0){return 0;}if(*(old+8)==value){q3(36);return 0;}old=*old;}
if(qcfcharge(2)==0){return 0;}label=qtalloc(32);if(label==0){return 0;}
*label=*(at+40);*(label+8)=value;*(label+16)=*49224;*(label+24)=*69720;*(at+40)=label;
}else{if(0<=*(at+64)){q3(36);return 0;}*(at+64)=*49224;*(at+72)=*69720;}
qcfexpect(89);return q50(compound);
}
int qcfblock(int direct){
int at=qtalloc(24);if(at==0){return 0;}*at=*69720;*(at+16)=direct;*69720=at;return at;
}
int qcfdecl(int slot){
int block=*69720;int entry=0;
if(block==0){return 0;}
entry=qtalloc(16);if(entry==0){return 0;}*entry=*(block+8);*(entry+8)=slot;*(block+8)=entry;
if(*(block+16)==1){qcfalive(slot,4);}return 0;
}
int qcfleave(int block,int stop,int mode){
int entry=0;
while((block!=stop)&(block!=0)&(*49176==0)){
entry=*(block+8);while((entry!=0)&(*49176==0)){qcfalive(*(entry+8),mode);entry=*entry;}
block=*block;
}return 0;
}
int qcfalive(int slot,int mode){
if(2<=*68480){q35(q32(22,0,0,33));q35(q32(22,1,0,mode));q35(q32(22,2,0,slot));q35(q32(22,3,0,0));q35(q34(57));}
return 0;
}
int qcfstatement(int compound){
int j=*49184;int scope=0;int returned=0;int type=0;int stop=0;int end=0;int yes=0;int no=0;

int labelled=0;int scan=1;
while((j==3)&(scan==1)&(*49176==0)){
 q4();
 if(q1()==58){
  if(qnamed(0,0)==0){return 0;}
  q14();qcfexpect(89);j=*49184;labelled=1;
 }else{scan=0;}
}
if(*49176!=0){return 0;}
if(labelled==1){
 if((j==8)&(compound==1)){return 0;}
 if((compound==0)&((j==8)|(j==16)|(qtstart()==1))){q3(9);return 0;}
}
if(j==109){
 q14();if(*49184!=3){q3(9);return 0;}
 if(qnamed(1,0)==0){return 0;}
 q14();if(*49184!=9){q3(9);return 0;}
 q14();return 0;
}
if(j==7){
scope=*49520;*49528=*49528+1;*68520=*68520+1;if(qcfblock(0)==0){return 0;}
stop=qcfbranch(15);yes=*49224;q14();
while((*49184!=8)&(*49184!=0)&(*49176==0)){returned=returned|q50(1);}
qcfexpect(8);qcfleave(*69720,(*(*69720)),5);end=qcfbranch(15);
qcfpatch(stop,*49224);qcfleave(*69720,(*(*69720)),4);qcfjump(yes);qcfpatch(end,*49224);
*69720=(*(*69720));*49520=scope;*49528=*49528-1;*68520=*68520-1;return returned;
}
if((j==16)|(qtstart()==1)){return qtlocal(j==16);}
if(j==9){q14();return 0;}
if(j==2){q14();if(*49344==3){if(*49184!=9){q3(9);return 0;}q35(q32(22,0,0,0));}
else{type=q47(0);if(q42(*49344,type)==0){q3(9);return 0;}qtconvert(*49344);if((2<=*68480)&(q18(*49344)==1)){q35(q33(38,0,4,0));}else{q35(q33(10,0,4,0));if(qtbare(*49344)==19){q35(q33(10,1,5,0));}}}
qcfexpect(9);q49(0);return 3;
}
if(j==24){q14();qcfexpect(5);qcfcondition();qcfexpect(6);q35(q32(21,0,4,0));stop=qcfbranch(0);
yes=q50(0);if(*49184==25){end=qcfbranch(15);qcfpatch(stop,*49224);q14();no=q50(0);qcfpatch(end,*49224);return yes&no;}
qcfpatch(stop,*49224);return 0;}
if((j==26)|(j==90)|(j==91)){return qcfloop(j);}
if(j==92){return qcfswitch();}if((j==93)|(j==94)){return qcfbreak(j);}
if((j==95)|(j==96)){return qcfcase(j,compound);}
q47(0);qcfexpect(9);return 3*(j==111);
}


int qtice(int floor){
int a=0;int type=0;int b=0;int c=0;int left=0;int right=0;int inactive=0;
if(qcfcharge(1)==0){return 0;}
a=qcfice(floor);type=*49480;
if((floor==1)&(*49184==88)){
q14();inactive=*49488;if(a==0){*49488=1;}b=qtice(1);left=*49480;
qcfexpect(89);*49488=inactive;if(a!=0){*49488=1;}c=qtice(1);right=*49480;*49488=inactive;
type=qtcommon(left,right);if(a!=0){a=qtconstconvert(b,type);}else{a=qtconstconvert(c,type);}
}
*49480=type;*69672=*69672-1;return a;
}

int qcfaccess(int identity,int write){
int at=*69752;int node=0;
if((identity==0)|(*49424!=0)|(*49488!=0)){return 0;}
while(at!=0){if(qcfcharge(4)==0){return 0;}if(*(at+8)==identity){*(at+16)=*(at+16)|write;return 0;}at=*at;}
node=qtalloc(24);if(node==0){return 0;}*node=*69752;*(node+8)=identity;*(node+16)=write;*69752=node;return 0;
}
int qcfmerge(int left,int check){
int right=*69752;int a=left;int b=0;
if(check==1){while((a!=0)&(*49176==0)){b=right;while((b!=0)&(*49176==0)){
if(qcfcharge(4)==0){return 0;}if((*(a+8)==*(b+8))&((*(a+16)|*(b+16))!=0)){q3(37);return 0;}b=*b;}a=*a;}}
a=left;while((a!=0)&(*49176==0)){qcfaccess(*(a+8),*(a+16));a=*a;}return 0;
}
int qcfwritten(int identity){int a=*69752;if(identity==0){return 0;}
while(a!=0){if(qcfcharge(4)==0){return 0;}if((*(a+8)==identity)&(*(a+16)!=0)){return 1;}a=*a;}return 0;}


int qaarray(int d){
d=qtbare(d);if((d<100)|(4196<=d)){return 0;}
return (*(qsdir(16)+(d-100)*48+40)&(1<<33))!=0;
}
int qaelem(int d){if(qaarray(d)==0){return 0;}d=qtbare(d);return *(qsdir(20)+(*(qsdir(16)+(d-100)*48+16))*40+16);}
int qacount(int d){if(qaarray(d)==0){return 0;}d=qtbare(d);return *(qsdir(20)+(*(qsdir(16)+(d-100)*48+16))*40+32)&((1<<30)-1);}
int qamake(int d,int count){
int i=0;int rec=0;int field=0;int size=q24(d);int depth=1;int base=qtbare(d);
if((count<0)|(qsglimit(2)<count)|(size<=0)){q3(13);return 0;}
if(qsglimit(0)/size<count){q3(13);return 0;}
if((100<=base)&(base<4196)){depth=1+(((*(qsdir(16)+(base-100)*48+40))>>16)&65535);}
if(qsglimit(4)<depth){q3(13);return 0;}
while(i<*49272){rec=qsdir(16)+i*48;
if((*(rec+40)&(1<<33))!=0){field=qsdir(20)+*(rec+16)*40;
if((*(field+16)==d)&((*(field+32)&((1<<30)-1))==count)){return i+100;}}
i=i+1;}
if((qsdir(17)<=i)|(qsdir(21)<=*49280)){q3(8);return 0;}
rec=qsdir(16)+i*48;field=qsdir(20)+*49280*40;
*rec=0;*(rec+8)=0;*(rec+16)=*49280;*(rec+24)=1;
*(rec+32)=size*count;*(rec+40)=q25(d)|(depth<<16)|(1<<33);
*field=0;*(field+8)=0;*(field+16)=d;*(field+24)=0;*(field+32)=count+(1<<30);
*49272=i+1;*49280=*49280+1;return i+100;
}
int qarehome(int rec){
int count=*(rec+24);int old=*(rec+16);int start=*49280;int i=0;int j=0;
if(old+count==start){return 0;}
if(qsdir(21)-start<count){q3(8);return 0;}
while(i<count){j=0;while(j<40){*(qsdir(20)+(start+i)*40+j)=*(qsdir(20)+(old+i)*40+j);j=j+8;}i=i+1;}
*(rec+16)=start;*49280=start+count;return 0;
}

int qachain(int mode,int out){
int opened=0;int params=0;int total=0;int vararg=0;int oldparams=0;int oldvar=0;int pointers=0;int head=0;int tail=0;int node=0;int qual=0;int count=0;int olduneval=0;int oldinactive=0;
if(qcfcharge(1)==0){return 0;}
while((*49184==11)&(*49176==0)){
q14();qual=0;while((*49184==62)|(*49184==63)){qual=qual|(1<<(*49184-62));q14();}
node=qtalloc(24);if(node==0){return 0;}*node=pointers;*(node+8)=1;*(node+16)=qual;pointers=node;
}
if(*49184==5){q14();
if(mode==2){opened=(*49184==6)|qtstart();}
if(opened==0){head=qachain(mode+(mode==3),out);if(*49184!=6){q3(10);return 0;}q14();}}
else{if(*49184==3){*out=*49200;*(out+8)=*49208;q14();}else{if(mode==0){q3(10);return 0;}}}

if((mode==4)&(head==0)&(pointers!=0)&(*(out+8)!=0)&(*49184==5)){
oldparams=*69832;oldvar=*69840;q14();total=q48();
params=*69832;vararg=*69840;*69832=oldparams;*69840=oldvar;
if((*49176!=0)|(*49184!=6)){q3(12);return 0;}
q14();if(*49184!=6){q3(10);return 0;}
node=qtalloc(32);if(node==0){return 0;}
*(node+8)=4;*(node+16)=params;*(node+24)=total*2+vararg;head=node;
}
tail=head;if(tail!=0){while(*tail!=0){tail=*tail;}}
while((*49184==13)&(*49176==0)){
q14();count=0;if(*49184!=14){olduneval=*49424;oldinactive=*49488;if(*49576!=0){*49424=0;*49488=0;}count=qtice(1);*49424=olduneval;*49488=oldinactive;if((count<=0)|(qsglimit(2)<count)){q3(13);return 0;}}
if(*49184!=14){q3(10);return 0;}q14();
node=qtalloc(24);if(node==0){return 0;}*(node+8)=2;*(node+16)=count;
if(tail==0){head=node;}else{*tail=node;}tail=node;
}
if((opened==1)|((*49184==5)&((head!=0)|(mode==2)))){
if(head==0){
node=qtalloc(24);if(node==0){return 0;}*(node+8)=1;head=node;tail=node;}
oldparams=*69832;oldvar=*69840;if(opened==0){q14();}total=q48();params=*69832;vararg=*69840;*69832=oldparams;*69840=oldvar;
if(*49184!=6){q3(12);return 0;}q14();node=qtalloc(40);if(node==0){return 0;}
*(node+8)=3;*(node+16)=params;*(node+24)=total*2+vararg;
if(tail==0){head=node;}else{*tail=node;}tail=node;
}
if(tail==0){head=pointers;}else{*tail=pointers;}
*69672=*69672-1;return head;
}
int qaapply(int base,int head){
int d=base;if(head==0){return d;}if(qcfcharge(1)==0){return 0;}
d=qaapply(base,*head);if(*49176!=0){return 0;}
if(*(head+8)==1){d=qtwith(q17(d),*(head+16));}else{if(*(head+8)==3){d=qfnmake(d,*(head+16),*(head+24));}else{d=qamake(d,*(head+16));}}
*69672=*69672-1;return d;
}
int qadecl(int base,int mode,int out){int head=qachain(mode,out);if(*49176!=0){return 0;}return qaapply(base,head);}

int qaname(int d){
int rec=qsdir(16)+(d-100)*48;int name=*rec;int len=*(rec+8);int i=0;int j=0;int byte=0;int payload=0;
if(len==0){payload=64;i=0;while(i<7){byte=(d>>(i*4))&15;byte=48+byte;if(57<byte){byte=byte+7;}payload=payload|(byte<<((i+1)*8));i=i+1;}q55(payload);i=1;while(i<8){q55(0);i=i+1;}return 0;}
while(i<8){payload=0;j=0;while(j<8){byte=i*8+j;if(byte<len){payload=payload|(q0(name+byte)<<(j*8));}j=j+1;}q55(payload);i=i+1;}return 0;}

int qacompat(int to,int from){
if((qtqual(from)&(3-qtqual(to)))!=0){return 0;}
if(qtbare(to)==qtbare(from)){return 1;}
if(((qtbare(to)==15)&(qtbare(from)==1))|((qtbare(to)==1)&(qtbare(from)==15))){return 1;}
if((qctype(to)!=0)|(qctype(from)!=0)){
if((q18(to)!=q18(from))|(qctype(to)==0)|(qctype(from)==0)){return 0;}
int a=qsdir(16)+(qctype(to)-100)*48;int b=qsdir(16)+(qctype(from)-100)*48;int i=0;
if((*(a+24)!=*(b+24))|((*(a+40)&(1<<36))!=(*(b+40)&(1<<36)))){return 0;}
if(qcfcharge(1)==0){return 0;}
while(i<*(a+24)){if(qacompat(*(qsdir(20)+(*(a+16)+i)*40+16),*(qsdir(20)+(*(b+16)+i)*40+16))==0){*69672=*69672-1;return 0;}i=i+1;}
*69672=*69672-1;return 1;
}
if((qaarray(to)==0)|(qaarray(from)==0)){return 0;}
if(qacount(to)!=qacount(from)){if((qacount(to)!=0)&(qacount(from)!=0)){return 0;}}
if(qcfcharge(1)==0){return 0;}int answer=qacompat(qaelem(to),qaelem(from));*69672=*69672-1;return answer;
}
int qbslit(int d,int brace){
if((*49184!=56)|(qtrank(d)!=1)){return 0;}
if(brace==0){return 1;}
return (q1()==44)|(q1()==125);
}
int qainfer(int elem){
int cursor=*49152;int token=*49184;int ns=*49200;int nl=*49208;int literal=*49408;int value=*49192;int type=*49456;
int depth=0;int parens=0;int next=0;int total=0;int fresh=1;int j=0;
if(token!=20){q3(13);return 0;}q14();
if(*49184==56){total=*( *49408+8);}
else{
if(*49184!=7){q3(13);return 0;}q14();
if(qbslit(elem,1)==1){total=*(*49408+8);}
while((*49176==0)&((*49184!=8)|(depth!=0))){
if((qcfcharge(4)==0)|(*49184==0)){q3(10);return 0;}
j=*49184;
if((depth==0)&(parens==0)&(fresh==1)){
if(j==13){q14();next=qtice(1);if((next<0)|(qsglimit(2)<=next)|(*49184!=14)){q3(13);return 0;}q14();if(*49184!=20){q3(10);return 0;}q14();j=*49184;}
fresh=0;if(total<next+1){total=next+1;}
}
if(j==7){depth=depth+1;}if(j==8){depth=depth-1;}
if(j==5){parens=parens+1;}if(j==6){parens=parens-1;}
if((depth<0)|(parens<0)){q3(10);return 0;}
if((j==10)&(depth==0)&(parens==0)){next=next+1;fresh=1;}
q14();
}}
*49152=cursor;*49184=token;*49200=ns;*49208=nl;*49408=literal;*49192=value;*49456=type;
if((total<=0)|(qsglimit(2)<total)){q3(13);return 0;}return total;
}


int qgreset(){int i=70000;while(i<70144){*i=0;i=i+8;}return 0;}
int qgnew(int name,int d,int binding){
int r=0;
if((*68480<2)|(qsglimit(3)<=*70016)){q3(13);return 0;}
r=qtalloc(144);if(r==0){return 0;}
*(r+8)=name>>8;*(r+16)=name&255;*(r+24)=d;*(r+32)=binding;
*(r+104)=*70016;*70016=*70016+1;
if(*70008==0){*70000=r;}else{*(*70008)=r;}*70008=r;return r;
}
int qglookup(int ns,int nl){
int b=qtlookup(ns,nl,0);int r=0;
if(b!=0){if(*(b+24)==6){
r=*(b+32);
if((*(r+32)==3)&(*(r+112)==0)){qirestrict();}
return r;}}
return 0;}
int qgfind(int ns,int nl){int r=*70000;while(r!=0){if(qcfcharge(4)==0){return 0;}
if((*(r+112)==0)&(qgequal(ns,nl,r)==1)){return r;}r=*r;}return 0;}
int qgbyte(int r,int at){int n=0;
if(*(r+112)==0){if(at<*(r+16)){return q0(*(r+8)+at);}return 0;}
if(at<8){n=95|(95<<8)|(97<<16)|(110<<24)|(107<<32)|(97<<40)|(83<<48)|(95<<56);return (n>>(at*8))&255;}
if(at<24){n=((*(r+104))>>((at-8)*4))&15;return 48+n+7*(9<n);}return 0;
}
int qgname(int r){int i=0;int j=0;int payload=0;int byte=0;while(i<8){payload=0;j=0;
while(j<8){byte=qgbyte(r,i*8+j);payload=payload|(byte<<(j*8));j=j+1;}q55(payload);i=i+1;}return 0;}
int qirestrict(){
int f=*69888;
if(f!=0){*(f+72)=*(f+72)|8;}
return 0;}

int qivisible(int ns,int nl){
int b=qtlookup(ns,nl,0);int fi=0;int f=0;
if(b!=0){
if(*(b+24)!=8){return 0-1;}
fi=*(b+32);}
else{
fi=q38(ns,nl);if(fi<0){return 0-1;}
f=qsdir(0)+fi*80;
if((*(f+72)&16)==0){return 0-1;}}
f=qsdir(0)+fi*80;
if((*(f+72)&1)!=0){qirestrict();}
if(*49424==0){*(f+72)=*(f+72)|32;}
return fi;}

int qgfun(int fi,int storage){
int f=qsdir(0)+fi*80;int flags=*(f+72);int ns=*f;int nl=*(f+8);
int b=qtlookup(ns,nl,0);int block=*49528!=0;int inl=storage&256;int bind=0;
storage=storage&255;
if((storage==66)|(storage==67)|((storage==64)&block)){q3(10);return 0;}
if((inl!=0)&(nl==4)){
if((q0(ns)==109)&(q0(ns+1)==97)&(q0(ns+2)==105)&(q0(ns+3)==110)){q3(10);return 0;}}
if(qgfind(ns,nl)!=0){q3(10);return 0;}
bind=block;
if(b!=0){
if(*(b+24)==8){
if(*(b+32)!=fi){q3(10);return 0;}
if(*(b+40)==*49528){bind=0;}}
else{if((*(b+40)==*49528)|((flags&1)!=0)){q3(10);return 0;}}}
if(storage==64){
if(((flags&128)!=0)&((flags&1)==0)){q3(10);return 0;}
flags=flags|1;}
if(inl!=0){flags=flags|2;}
if(block==0){
flags=flags|16;
if((inl==0)|(storage==65)){flags=flags|4;}}
if(bind!=0){qtbind((ns<<8)|nl,8,fi);if(*49176!=0){return 0;}}
*(f+72)=flags|128;
return 1;}

int qgbindfn(int fi){
int f=qsdir(0)+fi*80;
if((*(f+72)&1)!=0){return 3;}return 1;}

int qiclassify(){
q14();
while((*49184!=0)&(*49176==0)){q54();}
if(*49176!=0){return 0;}
int n=*49240;int i=0;int f=0;int flags=0;int body=0;int drop=0;int replay=0;
if((*70040!=0)&(*70040!=n)){q3(10);return 0;}
while(i<n){
if(qcfcharge(4)==0){return 0;}
f=qsdir(0)+i*80;flags=*(f+72);body=*(f+24)==1;
if((flags&128)==0){q3(10);return 0;}
if(((flags&3)==2)&(body==0)){q3(10);return 0;}
drop=((flags&7)==2)&body;
if(drop!=0){
if((flags&8)!=0){q3(10);return 0;}
if(*70040==0){*(f+72)=flags|64;replay=1;}
else{
if((flags&64)==0){q3(10);return 0;}
if((flags&32)!=0){*(f+24)=2;}else{*(f+24)=3;}
*(f+16)=0;}}
else{if((flags&64)!=0){q3(10);return 0;}}
i=i+1;}
return replay;}

int qgleaves(int r,int packed,int offset){int d=qtbare(packed&((1<<32)-1));int e=packed>>32;if((packed&(1<<63))!=0){return 0;}int i=0;int last=0;int f=0;int node=0;
 if(qcfcharge(1)==0){return 0;}if((e==1)&(qaarray(d)==1)){e=qacount(d)+(1<<30);d=qaelem(d);}
 if((1<<30)<=e){while((i<(e&((1<<30)-1)))&(*(49176)==0)){qgleaves(r,d|(1<<32),offset+i*q24(d));i=i+1;}}
 else{if((100<=d)&(d<4196)){last=(*(qsdir(16)+(d-100)*48+24));if(quunion(d)==1){i=quchoice(r,d,offset);last=i+1;}while((i<last)&(*(49176)==0)){f=qsgfield(d,i);qgleaves(r,(*(f+16))|((*(f+32))<<32),offset+(*(f+24)));i=i+1;}}
 else{if(q18(d)==1){if(qsglimit(3)<=(*(70072))){q3(13);return 0;}*(70072)=(*(70072))+1;node=qtalloc(16);if(node==0){return 0;}*(node)=(*(r+80));*(node+8)=offset;*(r+80)=node;}}}*(69672)=(*(69672))-1;return 0;}
int qgallocate(int r){int d=*(r+24);int size=q24(d);
if((size<=0)|(qsglimit(0)<size)){q3(13);return 0;}
*(r+64)=size;*(r+72)=q25(d);*(r+56)=qtalloc(q16(size,8));if(*49176!=0){return 0;}
return qgleaves(r,d|(1<<32),0);
}
int qgstring(int literal){int r=qgnew(0,qamake(qtwith(2,1),*(literal+8)),3);int i=0;
if(r==0){return 0;}*(r+112)=1;*(r+40)=2;*(r+48)=1;*(r+120)=1;qgallocate(r);
while((i<q16(*(r+64),8))&(*49176==0)){*(*(r+56)+i)=*(literal+32+i);i=i+8;}return r;
}
int qgreloc(int r,int offset,int target){int a=*(r+88);int n=0;
while(a!=0){if(qcfcharge(4)==0){return 0;}if(*(a+8)==offset){n=a;}a=*a;}
if(n==0){if(qsglimit(3)<=*70080){q3(13);return 0;}*70080=*70080+1;n=qtalloc(56);if(n==0){return 0;}*n=*(r+88);*(r+88)=n;*(n+8)=offset;}
*(n+16)=target;*(n+24)=*70088;*(n+32)=*70096;*(n+40)=*70104;*(n+48)=(*(70136));return 0;
}
int qgaddrbody(int d){*(70136)=0;
int r=0;int type=0;int pos=0;int base=0;int length=0;int amp=0;int field=0;int op=0;int index=0;int b=0;
*70088=0;*70096=0;*70104=0;
if(*49184==5){q14();if(qtstart()==1){type=q26();if(q18(type)==0){q3(9);return 0;}if(*49184!=6){q3(10);return 0;}q14();
if(qctype(type)!=0){
if((*49184!=4)|(*49192!=0)|(*49456==5)|(q0(*49152-1)==39)){q3(9);return 0;}
if(qacompat(d,type)==0){q3(9);return 0;}
*49480=type;q14();return 0;}
r=qgaddress(type,1);if(qctype(*49480)!=0){q3(9);return 0;}*49480=type;return r;}
r=qgaddress(d,2);if(*49184!=6){q3(10);return 0;}type=*49480;q14();*49480=type;return r;}
if(*49184==56){r=qgstring(*49408);type=q17(2);q14();length=*(r+64);}
else{
amp=*49184==12;if(amp==1){q14();}
if(*49184!=3){index=qtice(1);if(index!=0){q3(9);}return 0;}
if(qctype(d)!=0){index=qivisible(*49200,*49208);if(index<0){q3(9);return 0;}
type=q17(*(qsdir(0)+index*80+64));if(qacompat(d,type)==0){q3(9);return 0;}
if(*(qsdir(0)+index*80+24)==0){*(qsdir(0)+index*80+24)=2;}
q14();return 0-index-1;}
r=qglookup(*49200,*49208);if(r==0){if(amp==1){q3(9);return 0;}index=qtice(1);if(index!=0){q3(9);}return 0;}
type=*(r+24);length=q24(type);q14();
while(((*49184==40)|(*49184==13))&(*49176==0)){
if(*49184==40){q14();if(*49184!=3){q3(10);return 0;}
index=qsgfind(qtbare(type),((*(49200))<<8)|(*(49208)));if(quunion(type)==1){quaddr(type,pos,index);}field=qsgfield(qtbare(type),index);
if(*49176!=0){return 0;}if((*(field+32)&(1<<31))!=0){q3(9);return 0;}pos=pos+*(field+24);type=*(field+16);if((1<<30)<=*(field+32)){type=qamake(type,*(field+32)&((1<<30)-1));}base=pos;length=q24(type);q14();}
else{if(qaarray(type)==0){q3(9);return 0;}q14();index=qtice(1);
if((index<0)|(qacount(type)<index)|(*49184!=14)){q3(13);return 0;}
base=pos;length=q24(type);type=qaelem(type);pos=pos+index*q24(type);q14();}
}
if(amp==1){type=q17(type);}else{if(qaarray(type)==0){q3(9);return 0;}type=q17(qaelem(type));}
}
*49480=type;*(r+48)=1;*70088=pos;*70096=base;*70104=length;return r;
}
int qginit(int r,int packed,int offset){int d=packed&((1<<32)-1);int e=packed>>32;int index=0;int count=0;int field=0;int cd=0;int ce=0;int at=0;int temp=0;int brace=0;int i=0;int rec=0;int byte=0;int value=0;int mask=0;int shift=0;int word=0;int width=0;int unit=0;int old=0;
if(((packed>>63)&1)!=0){if(qcfcharge(1)==0){return 0;}brace=*49184==7;if(brace==1){q14();}value=qtconstconvert(qtice(1),d);width=(packed>>32)&127;shift=(packed>>39)&63;mask=0-1;if(width<64){mask=(1<<width)-1;}mask=mask<<shift;value=value<<shift;unit=*(r+56);i=0;while(i<q24(d)){word=unit+((offset+i)&(0-8));old=((offset+i)&7)*8;byte=((mask>>(i*8))&255)<<old;*word=(*word&((0-1)-byte))|((((value>>(i*8))&255)<<old)&byte);i=i+1;}if(brace==1){if(*49184==10){q14();}if(*49184!=8){q3(10);return 0;}q14();}*69672=*69672-1;return 0;}
if(qcfcharge(1)==0){return 0;}*70064=*70064+1;if(qsglimit(4)<*70064){q3(13);return 0;}if((e==1)&(qaarray(d)==1)){e=qacount(d)+(1<<30);d=qaelem(d);}if(((1<<30)<=e)&(*49184==7)){brace=1;q14();}
if(((1<<30)<=e)&(qbslit(d,brace)==1)){rec=*49408;count=*(rec+8);if((e&((1<<30)-1))<count-1){q3(9);return 0;}while((i<count)&(i<(e&((1<<30)-1)))&(*49176==0)){byte=((*(rec+32+(i&(0-8))))>>((i&7)*8))&255;qlput(*(r+56),offset+i,byte);i=i+1;}q14();
if(brace==1){if(*49184==10){q14();}if(*49184!=8){q3(10);return 0;}q14();}
*70064=*70064-1;*69672=*69672-1;return 0;}if((e==1)&((qtbare(d)<100)|(4196<=qtbare(d)))){brace=*49184==7;if(brace==1){q14();}if(q18(d)==1){temp=qgaddress(d,0);if(*49176!=0){return 0;}qgreloc(r,offset,temp);}else{value=qtconstconvert(qtice(1),d);count=q24(d);while(i<count){qlput(*(r+56),offset+i,(value>>(i*8))&255);i=i+1;}}if(brace==1){if(*49184==10){q14();}if(*49184!=8){q3(10);return 0;}q14();}*70064=*70064-1;*69672=*69672-1;return 0;}if(brace==0){if(*49184!=7){q3(33);return 0;}q14();}
count=e&((1<<30)-1);if(e==1){count=*(qsdir(16)+(qtbare(d)-100)*48+24);}while((*49184!=8)&(*49176==0)){cd=d;ce=e;at=offset;if((*49184==40)|(*49184==13)){i=0;while(((*49184==40)|(*49184==13))&(*49176==0)){if((ce==1)&(qaarray(cd)==1)){ce=qacount(cd)+(1<<30);cd=qaelem(cd);}if(*49184==40){if(ce!=1){q3(9);return 0;}q14();if(*49184!=3){q3(10);return 0;}temp=qsgfind(qtbare(cd),((*49200)<<8)|*49208);field=qsgfield(qtbare(cd),temp);if(i==0){index=temp;}if(quunion(cd)==1){quchoose(r,qtbare(cd)|(temp<<32),at);}at=at+*(field+24);cd=*(field+16);ce=*(field+32);q14();}else{if((ce<(1<<30))|((ce&(1<<31))!=0)){q3(9);return 0;}q14();temp=qtice(1);if((temp<0)|((ce&((1<<30)-1))<=temp)){q3(13);return 0;}if(i==0){index=temp;}at=at+temp*q24(cd);ce=1;if(*49184!=14){q3(10);return 0;}q14();}i=i+1;}if(*49184!=20){q3(10);return 0;}q14();}else{if(e==1){i=0;while((index<count)&(i==0)){field=qsgfield(qtbare(d),index);if(*(field+8)!=0){i=1;}else{index=index+1;}}}if(count<=index){q3(13);return 0;}if(e==1){field=qsgfield(qtbare(d),index);cd=*(field+16);ce=*(field+32);at=at+*(field+24);}else{ce=1;at=at+index*q24(d);}}if((e==1)&(quunion(d)==1)){quchoose(r,qtbare(d)|(index<<32),offset);}qginit(r,cd|(ce<<32),at);index=index+1;if((e==1)&(quunion(d)==1)){if(*49184==10){q14();}if(*49184!=8){q3(10);return 0;}}if(*49184==10){q14();}else{if(*49184!=8){q3(10);return 0;}}}q14();*70064=*70064-1;*69672=*69672-1;return 0;}
int qgdecl(int name,int d,int storage){
int ns=name>>8;int nl=name&255;int b=qtlookup(ns,nl,0);int r=0;int binding=1;int def=0;int init=*49184==20;
if((storage==66)|(storage==67)|(d==3)|((storage==65)&(*49528!=0)&(init==1))){q3(10);return 0;}
if((*49528!=0)&(storage==64)){
if(qgreadonly(d)==0){qirestrict();}}
if(storage==64){binding=3;}
if((init==1)&(qaarray(d)==1)&(qacount(d)==0)){d=qamake(qaelem(d),qainfer(qaelem(d)));}
if((b!=0)&((storage==65)|(*49528==0))){if(*(b+24)!=6){q3(10);return 0;}r=*(b+32);binding=*(r+32);
if((*49528!=0)&(binding==3)){qirestrict();}
if((storage==64)&(binding!=3)){q3(10);return 0;}}
if((r==0)&((storage==65)|(*49528==0))){r=qgfind(ns,nl);}
if(r!=0){if((qacompat(d,*(r+24))==0)|(qacompat(*(r+24),d)==0)){q3(9);return 0;}
if((qaarray(d)==1)&(qacount(d)==0)){d=*(r+24);}*(r+24)=d;}
else{if(((storage!=64)|(*49528==0))&(q38(ns,nl)>=0)){q3(10);return 0;}r=qgnew(name,d,binding);if(r==0){return 0;}
if((*49528!=0)&(storage==64)){*(r+112)=1;}}
if(b==0){qtbind(name,6,r);}else{if(*(b+40)!=*49528){qtbind(name,6,r);}else{if((*(b+24)!=6)|(*(b+32)!=r)){q3(10);return 0;}}}
if((storage!=65)|(init==1)){def=1;if((init==1)|(*49528!=0)){def=2;}
if((def==2)&(*(r+40)==2)){q3(10);return 0;}
if(*(r+40)<def){*(r+40)=def;}
if((qaarray(d)==1)&(qacount(d)==0)&(binding==3)){q3(13);return 0;}
if(def==2){qgallocate(r);if(*49176!=0){return 0;}if(init==1){q14();qginit(r,d|(1<<32),0);}}}
return r;
}
int qgexpr(int r){int n=0;int d=*(r+24);
if(*49424==0){*(r+48)=1;n=qtalloc(24);if(n==0){return 0;}
*n=*70024;*(n+8)=*49224+4-112;*(n+16)=r;*70024=n;*70032=*70032+1;
q35(q32(22,0,0,29));q35(57<<26);q35(q33(38,4,0,0));}
return d|(1<<33)|((32768+*(r+104))<<48);
}
int qgfinish(){int r=*70000;int n=0;int f=0;
while(r!=0){if(qcfcharge(4)==0){return 0;}
if(*(r+40)==1){if((qaarray(*(r+24))==1)&(qacount(*(r+24))==0)){*(r+24)=qamake(qaelem(*(r+24)),1);}qgallocate(r);}
if((*(r+40)!=0)|(*(r+48)!=0)){*(r+96)=n;n=n+1;}r=*r;}
*70112=n;f=0;while(f<*49240){r=qsdir(0)+f*80;if((*(r+24)==2)&(qgbindfn(f)==3)){q3(7);return 0;}f=f+1;}return n;
}
int qgmanifest(int functions){int r=(*(70000));int n=0;int p=0;int cells=0;int rels=0;int i=0;int target=0;int rec=0;int length=0;
 while(r!=0){if((*(r+40))!=0){n=n+1;}r=(*(r));}q55(n);q55((*(70032)));r=(*(70000));
 while((r!=0)&(*(49176)==0)){if((*(r+40))!=0){rec=0;length=0;
 if(quhas((*(r+24)))==1){*(r+80)=0;qgleaves(r,(*(r+24))|(1<<32),0);*(70128)=r;rec=qsgdesc((*(r+24)),1);*(70128)=0;if(rec!=0){length=(*(rec+8));}}
 cells=0;rels=0;p=(*(r+80));while(p!=0){cells=cells+1;p=(*(p));}p=(*(r+88));while(p!=0){if((*(p+16))!=0){rels=rels+1;}p=(*(p));}
 q55(functions+(*(r+96)));q55((*(r+64)));q55((*(r+72)));q55((qgreadonly((*(r+24)))==0)&(*(r+120)==0));q55(cells);q55(rels);q55(length);
 i=0;while(i<q16((*(r+64)),8)){q55((*((*(r+56))+i)));i=i+8;}
 p=(*(r+80));while(p!=0){q55((*(p+8)));p=(*(p));}p=(*(r+88));while(p!=0){target=(*(p+16));if(target!=0){q55((*(p+8)));if(target<0){q55(q56(0-target-1));}else{q55(functions+(*(target+96)));}q55((*(p+24)));q55((*(p+32)));q55((*(p+40)));q55(qurelbytes((*(p+48))));qurelout((*(p+48)));}p=(*(p));}
 i=0;while(i<q16(length,8)){q55((*(rec+32+i)));i=i+8;}}
 r=(*(r));}p=(*(70024));while(p!=0){q55((*(p+8)));q55(functions+(*((*(p+16))+96)));p=(*(p));}return 0;}
int qgsymbols(){int r=*70000;while((r!=0)&(*49176==0)){
if((*(r+40)!=0)|(*(r+48)!=0)){if(*(r+112)==1){q55(24);}else{q55(*(r+16));}qgname(r);
if(*(r+40)==0){q55(2);}else{q55(*(r+32));}q55(2);
if(*(r+40)==0){q55(0);q55(0);q55(0);}else{q55(3);q55(q56(*49240)+*(r+96));q55(*(r+64));}
q55(qsgwire(q17(*(r+24))));q55(0);q55(0);q55(0);q55(0);q55(0);q55(0);q55(0);q55(0);q55(0);}
r=*r;}return 0;}
int qgtypes(int emit){int r=*70000;int tag=0;int i=0;
while((r!=0)&(*49176==0)){if((*(r+40)!=0)|(*(r+48)!=0)){
if(emit==0){tag=qttag(*(r+24));if((100<=tag)&(tag<4196)){i=qsdir(16)+(tag-100)*48;*(i+40)=*(i+40)|(1<<32);}}
else{qgname(r);if(*(r+40)==0){q55(2);}else{q55(*(r+32));}q55(0);qtref(q17(*(r+24)));i=0;while(i<8){qtref(0);i=i+1;}}}
r=*r;}return 0;}

int qgreadonly(int d){while(qaarray(d)==1){if(qcfcharge(4)==0){return 1;}d=qaelem(d);}return (qtqual(d)&1)!=0;}

int qgaddress(int d,int mode){
int r=0;int type=0;
if(qcfcharge(1)==0){return 0;}
*49480=d;r=qgaddrbody(d);type=*49480;
if((*49176==0)&(r>0)){
if(mode!=1){r=qgshift(r,type);}
if(mode==0){if(q42(d,type)==0){q3(9);}}
}
*49480=type;*69672=*69672-1;return r;
}
int qgshift(int r,int type){int op=0;int index=0;int b=0;int pos=*70088;int base=*70096;int length=*70104;
if((*49184==21)|(*49184==22)){if(r==0){q3(9);return 0;}op=*49184;q14();index=qtice(1);
if(op==22){index=0-index;}b=q24(q19(type));if((b<=0)|(index>(length/b))|(index<(0-length/b))){q3(13);return 0;}pos=pos+index*b;}
if((pos<base)|(length<pos-base)){q3(13);return 0;}*70088=pos;return r;}

int qgequal(int ns,int nl,int r){int i=0;if(nl!=*(r+16)){return 0;}
while(i<nl){if(qcfcharge(4)==0){return 0;}if(q0(ns+i)!=q0(*(r+8)+i)){return 0;}i=i+1;}return 1;}


int quaddr(int d,int offset,int member){int node=qtalloc(32);int tail=(*(70136));int rec=qsgdesc(d,1);if((node==0)|(rec==0)){return 0;}*(node)=0;*(node+8)=offset;*(node+16)=member;*(node+24)=rec;if(tail==0){*(70136)=node;}else{while((*(tail))!=0){if(qcfcharge(4)==0){return 0;}tail=(*(tail));}*(tail)=node;}return 0;}
int qurelbytes(int p){int n=0;while(p!=0){if(qcfcharge(4)==0){return 0;}n=n+24+q16((*((*(p+24))+8)),8);p=(*(p));}return n;}
int qurelout(int p){int rec=0;int i=0;while(p!=0){rec=(*(p+24));q55((*(p+8)));q55((*(p+16)));q55((*(rec+8)));i=0;while(i<q16((*(rec+8)),8)){q55((*(rec+32+i)));i=i+8;}p=(*(p));}return 0;}

int qrawname(int ns,int nl){if((nl==11)&(q0(ns+0)==97)&(q0(ns+1)==110)&(q0(ns+2)==107)&(q0(ns+3)==97)&(q0(ns+4)==115)&(q0(ns+5)==116)&(q0(ns+6)==111)&(q0(ns+7)==114)&(q0(ns+8)==101)&(q0(ns+9)==51)&(q0(ns+10)==50)){return 1;}if((nl==10)&(q0(ns+0)==97)&(q0(ns+1)==110)&(q0(ns+2)==107)&(q0(ns+3)==97)&(q0(ns+4)==108)&(q0(ns+5)==111)&(q0(ns+6)==97)&(q0(ns+7)==100)&(q0(ns+8)==51)&(q0(ns+9)==50)){return 2;}return 0;}

int qctype(int d){
d=qtbare(d);if(q18(d)==1){d=qtbare(q19(d));}
if((d<100)|(4196<=d)){return 0;}
if((*(qsdir(16)+(d-100)*48+40)&(1<<35))==0){return 0;}return d;}
int qfnmake(int result,int params,int packed){if(qcw()==0){return 0;}
if(qaplane(result)!=result){q3(12);return 0;}
int count=packed>>1;int variadic=packed&1;int i=0;int j=0;int rec=0;int field=0;int same=0;int type=0;
if((*69800<count)|((variadic==1)&(count==0))){q3(36);return 0;}
while(i<*49272){if(qcw()==0){return 0;}rec=qsdir(16)+i*48;
if(((*(rec+40)&(1<<35))!=0)&(*(rec+24)==count+1)&((*(rec+40)&(1<<36))==(variadic<<36))){
same=1;j=0;while(j<=count){if(qcw()==0){return 0;}type=result;if(j!=0){type=*(params+(j-1)*32);}
if(qacompat(*(qsdir(20)+(*(rec+16)+j)*40+16),type)==0){same=0;}j=j+1;}
if(same==1){return i+100;}}
i=i+1;}
if((qsdir(17)<=i)|(qsdir(21)-*49280<count+1)){q3(8);return 0;}
rec=qsdir(16)+i*48;*rec=0;*(rec+8)=0;*(rec+16)=*49280;*(rec+24)=count+1;*(rec+32)=0;*(rec+40)=(1<<35)|(variadic<<36);
j=0;while(j<=count){type=result;if(j!=0){type=*(params+(j-1)*32);}
field=qsdir(20)+(*49280+j)*40;*field=0;*(field+8)=0;*(field+16)=qtbare(type);*(field+24)=j;*(field+32)=1;j=j+1;}
*49280=*49280+count+1;*49272=i+1;return i+100;}

int qfnarg(int type,int index){int rec=qsdir(16)+(qctype(type)-100)*48;return *(qsdir(20)+(*(rec+16)+index)*40+16);}
int qcallsite(int pc,int type,int args){
int rec=qtalloc(56);if(rec==0){return 0;}*rec=*69848;*(rec+8)=pc-112;*(rec+16)=type;*(rec+24)=args;*(rec+32)=*69864;*(rec+40)=*69872;
*69848=rec;*69856=*69856+1;return 0;}
int qcall(int type,int fi,int target){
int search=0;int first=0;int result=0;int base=2;

int rec=0;int fixed=0;int variadic=0;
int head=0;int tail=0;int node=0;int count=0;int d=0;int at=0;int effects=0;int lane=0;int spill=0;int bytes=0;int slot=0;int packet=0-1;int pc=0;int i=0;int c6=0;
if((qctype(type)==0)|(*49184!=5)){q3(12);return 0;}rec=qsdir(16)+(qctype(type)-100)*48;fixed=*(rec+24)-1;variadic=(*(rec+40)&(1<<36))!=0;
result=qfnarg(type,0);
if(fi>=0){search=0-1-target;}
if(search!=0){
if(search==1){base=3;}
if((fixed!=2+(search==1))|(variadic!=0)){q3(9);return 0;}
if((result!=q17(base))|(qfnarg(type,1)!=q17(qtwith(base,1)))){q3(9);return 0;}
if(search==3){if(qfnarg(type,2)!=q17(qtwith(2,1))){q3(9);return 0;}}
else{if(qfnarg(type,2)!=1){q3(9);return 0;}}
if(search==1){if(qfnarg(type,3)!=12){q3(9);return 0;}}
}
q14();
while((*49184!=6)&(*49176==0)){
if((*69800<=count)|((variadic==0)&(fixed<=count))){q3(12);return 0;}
effects=*69752;*69752=0;at=q47(1);qcfmerge(effects,1);d=0;
if(count<fixed){d=qfnarg(type,count+1);if(q42(d,at)==0){q3(9);return 0;}}
else{if(qtint(at)==1){d=qtpromote(at);}else{if(q18(at)==1){d=qtbare(at);}else{q3(12);return 0;}}}
if((count==0)&(search!=0)){
if(q18(at)==1){first=q19(at);if((qtqual(first)&1)!=0){result=q17(qtwith(base,1));}}
}
qtconvert(d);node=qtalloc(40);if(node==0){return 0;}*(node+8)=d;
if(2<=*68480){
if(qaplane(d)!=d){if(*49424==0){slot=qapcopy(d,0-1);}d=65539;}
else{slot=q60(d,1);q61(4,d,slot);}
}else{q35(q32(17,15,15,8));q35(q32(33,4,15,0));}
*(node+16)=slot;
if(q18(d)==1){lane=q16(lane,2);}
if((count>=fixed)|(8<lane+1+q18(d)+(qtbare(d)==19))){spill=1;}
if((16<=qtbare(d))&(qtbare(d)<=19)&((spill!=0)|(variadic!=0)|(fi<0))){q3(12);return 0;}
if(spill==1){bytes=q16(bytes,8+8*q18(d));*(node+24)=bytes;*(node+32)=1;bytes=bytes+8+8*q18(d);}
else{*(node+24)=lane;lane=lane+1+q18(d)+(qtbare(d)==19);}
if(tail==0){head=node;}else{*tail=node;}tail=node;count=count+1;
if(*49184==10){q14();if(*49184==6){q3(12);return 0;}}else{if(*49184!=6){q3(12);return 0;}}
}
if((count<fixed)|(*49184!=6)){q3(12);return 0;}q14();if(*49424!=0){return result;}bytes=q16(bytes,16);
if(*69808<bytes){q3(36);return 0;}
if(2<=*68480){
if(bytes!=0){packet=q60(q17(3),bytes/16);if(*49176!=0){return 0;}*(*68504+40)=1;}
node=head;
while(node!=0){d=qaplane(*(node+8));slot=*(node+16);
if(*(node+32)==1){q62(4,d,slot);q35(q32(45,6,0,packet));q37(*(node+24));q35(q33(10,12,4,0));q62(4,d,slot);q35(q33(39,6,6,12));
if(q18(d)==1){q35(q32(41,4,6,0));}else{q35(q33(43,4,6,0)+3);}}
node=*node;}
node=head;while(node!=0){if(*(node+32)==0){q62(*(node+24),qaplane(*(node+8)),*(node+16));}node=*node;}
if(fi<0){q62(8,type,target);}
if(packet<0){q35(q32(22,10,0,0));q35(q32(22,11,0,0));}else{q35(q32(45,10,0,packet));}
}else{if(fi<0){q3(12);return 0;}q35(q33(10,10,15,0));i=0;while((i<count)&(i<8)){q35(q32(32,i,15,(count-1-i)*8));i=i+1;}}
pc=*49224;if(fi<0){q35(49<<26);}else{c6=qsdir(0)+fi*80;q35(50<<26);if((*(c6+24)==1)&(( *(c6+72)&64)==0)){q36(pc,*(c6+16));}else{q41(pc,fi);}}
if(2<=*68480){*69864=count;*69872=packet;qcallsite(pc,type,head);}
else{if(count!=0){q35(q32(16,15,15,count*8));}}
d=result;if((2<=*68480)&(q18(d)==1)){q35(q33(38,4,0,0));}else{q35(q33(10,4,0,0));if(qtbare(d)==19){q35(q33(10,5,1,0));}if((2<=*68480)&(d==5)){qubool(d);}}return d;}

int qcmemit(int codebytes,int symbols){
int start=*49224;int at=0;int f=0;int rec=0;int entries=0;int site=0;int args=0;int types=0;
while(f<*49240){rec=qsdir(0)+f*80;if(*(rec+24)==1){entries=entries+1;}f=f+1;}
q55(144);q55(1);q55(0);q55(1);q55(0);q55(codebytes);q55(entries);q55(*69856);at=*49224;q55(0);
f=0;while(f<*49240){rec=qsdir(0)+f*80;if(*(rec+24)==1){q55(*(rec+16)-112);q55(q56(f));}f=f+1;}
site=*69848;while(site!=0){q55(*(site+8));q55(*(site+48));qtref(*(site+16));q55(*(site+32));q55(*(site+40));
args=*(site+24);while(args!=0){qtref(*(args+8));args=*args;}site=*site;}
types=*49224;q65(symbols);if(*69816<*49224-types){q3(36);return 0;}qpatch(at,*49224-types);qpatch(start+16,*49224-start);return 0;}

int qfvalue(int fi){int rec=qsdir(0)+fi*80;int pc=*49224;if(*49424!=0){return q17(*(rec+64));}
if(*68480<2){q3(9);return 0;}q35(47<<26);
if((*(rec+24)==1)&(( *(rec+72)&64)==0)){q36(pc,*(rec+16));}else{q41(pc,fi);}return q17(*(rec+64));}
int qvaname(int ns,int nl){
if((nl==15)&((q0(ns+0)==95)&(q0(ns+1)==95)&(q0(ns+2)==97)&(q0(ns+3)==110)&(q0(ns+4)==107)&(q0(ns+5)==97)&(q0(ns+6)==95)&(q0(ns+7)==118)&(q0(ns+8)==97)&(q0(ns+9)==95)&(q0(ns+10)==115)&(q0(ns+11)==116)&(q0(ns+12)==97)&(q0(ns+13)==114)&(q0(ns+14)==116))){return 1;}
if((nl==13)&((q0(ns+0)==95)&(q0(ns+1)==95)&(q0(ns+2)==97)&(q0(ns+3)==110)&(q0(ns+4)==107)&(q0(ns+5)==97)&(q0(ns+6)==95)&(q0(ns+7)==118)&(q0(ns+8)==97)&(q0(ns+9)==95)&(q0(ns+10)==97)&(q0(ns+11)==114)&(q0(ns+12)==103))){return 2;}
if((nl==14)&((q0(ns+0)==95)&(q0(ns+1)==95)&(q0(ns+2)==97)&(q0(ns+3)==110)&(q0(ns+4)==107)&(q0(ns+5)==97)&(q0(ns+6)==95)&(q0(ns+7)==118)&(q0(ns+8)==97)&(q0(ns+9)==95)&(q0(ns+10)==99)&(q0(ns+11)==111)&(q0(ns+12)==112)&(q0(ns+13)==121))){return 3;}
if((nl==13)&((q0(ns+0)==95)&(q0(ns+1)==95)&(q0(ns+2)==97)&(q0(ns+3)==110)&(q0(ns+4)==107)&(q0(ns+5)==97)&(q0(ns+6)==95)&(q0(ns+7)==118)&(q0(ns+8)==97)&(q0(ns+9)==95)&(q0(ns+10)==101)&(q0(ns+11)==110)&(q0(ns+12)==100))){return 4;}
return 0;}
int qva(int mode){int d=0;int at=0;int slot=0;int src=0;int type=0;int out=0;int pc=0;int current=0;int last=0;
if(*68480<2){q3(9);return 0;}if(*49184!=5){q3(12);return 0;}q14();
if((mode==1)|(mode==3)){
at=q47(257);d=at&((1<<32)-1);
if((d!=q17(3))|(((at>>33)&1)==0)){q3(9);return 0;}slot=qcfsave(q17(d));
if(mode==1){current=*69888;if((current==0)|(*(current+56)!=1)|(*(current+40)==0)){q3(12);return 0;}
if(*49184!=10){q3(12);return 0;}q14();last=*(current+48)+(*(current+40)-1)*32;
if((*49184!=3)|(q15(*49200,*49208,*(last+8),*(last+16))==0)){q3(12);return 0;}q14();}
if(mode==3){if(*49184!=10){q3(12);return 0;}q14();src=q47(1);if(src!=q17(3)){q3(9);return 0;}q35(q33(38,6,4,0));}
if(*49184!=6){q3(12);return 0;}q14();q35(q33(53,4,6,0)+2*(mode==3));qcfstore(d,slot);return 3;
}
src=q47(1);if(src!=q17(3)){q3(9);return 0;}
if(mode==4){if(*49184!=6){q3(12);return 0;}q14();q35(q33(53,4,4,0)+3);return 3;}
slot=qcfsave(src);if(*49184!=10){q3(12);return 0;}q14();out=qtalloc(16);if(out==0){return 0;}type=qtspec(0);type=qadecl(type,1,out);
if((qtint(type)==0)&(q18(type)==0)){q3(12);return 0;}if((qtint(type)==1)&(qtpromote(type)!=qtbare(type))){q3(12);return 0;}
if(*49184!=6){q3(12);return 0;}q14();qcfload(6,src,slot);pc=*49224;q35(q33(53,4,6,0)+1);
*69864=0;*69872=0-1;qcallsite(pc,type,0);*(*69848+48)=1;return type;}

int qcw(){if((*69824<=0)|(*69824<=*69880)){q3(36);return 0;}*69880=*69880+1;return 1;}

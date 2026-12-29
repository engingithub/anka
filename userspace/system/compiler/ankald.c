int psfunresolve(int m,int si);
int cmvalid(int m,int q);
int cmmerge(int dest);
int cmstart(int m);
int cmbytes(int m);
int ssize(int p){int n=*(p+120);if(n<8){n=8;}return 128+n*8;}
int tsize(int p){int n=*(p+72);if(n<8){n=8;}return 80+(n+1)*96;}
int symraw(int b,int i){int p=b+*(b+80);int j=0;while(j<i){p=p+ssize(p);j=j+1;}return p;}
int tfunsymbol(int b,int i);
int psrelend(int p);
int psshape(int d,int bytes,int size);
int pssequence(int d,int i,int low,int high);
int psnext(int q);
int psstart(int m);
int pshas();
int pscount(int m,int which);
int pstotal(int which);
int pssites(int m);
int psvalid(int m,int q);
int psresolve(int m,int si);
int psmerge(int dest);
int psdefinition(int m,int si);
int pslinks();
int pspublic(int b,int wanted);
int tdname(int a);
int tgwork();
int tgadd(int c,int a,int b);
int tgref(int c,int a,int b);
int tgwalk(int c);
int tgstart(int a,int b);
int tmodule(int symbol);
int rb(int addr){
int a=addr&(0-8);
int w=*a;
int s=(addr&7)*8;
return(w>>s)&255;
}

int wb(int addr,int byte){
int a=addr&(0-8);
int s=(addr&7)*8;
int w=*a;
int mask=255<<s;
w=(w&((0-1)-mask))|((byte&255)<<s);
*a=w;
return 0;
}

int pow2(int a){
if(a<=0){return 0;}
if((a&(a-1))!=0){return 0;}
return 1;
}

int alignup(int value,int a){
if(pow2(a)==0){return 0-1;}
int x=value+a-1;
if(x<value){return 0-1;}
return x&((0-1)-(a-1));
}

int fpword(int t){return (16<=t)&(t<=21);}
int fpnumber(int t){return ((6<=t)&(t<=9))|(t==11)|(t==12)|fpword(t);}
int fpvalid(int q){
int rt=*(q+112);int n=*(q+120);int i=0;int lane=0;int usefp=fpword(rt);
int hasfloat=(16<=rt)&(rt<=19);int ok=(rt==3)|fpnumber(rt);
while(i<n){
int t=*(q+128+i*8);usefp=usefp|fpword(t);hasfloat=hasfloat|((16<=t)&(t<=19));
if(t==1007){lane=((lane+1)&(0-2))+2;}
else{ok=ok&fpnumber(t);lane=lane+1+(t==19);}
i=i+1;}
if(usefp==0){return 1;}
return ok&hasfloat&(lane<=8)&(*(q+104)==0)&(*(q+80)==1);}

int pubtype(int t){
if(fpword(t)){return 1;}
if(t<0){return 0;}
int scale=1000;
while(scale<=(t>>1)){scale=scale<<1;}
while(1000<=scale){if(scale<=t){t=t-scale;}scale=scale>>1;}
if(t==1){return 1;}
if(t==2){return 1;}
if(t==3){return 1;}
if((5<=t)&(t<=14)){return 1;}
return 0;
}

int firstc(int ch){
if((65<=ch)&(ch<=90)){return 1;}
if((97<=ch)&(ch<=122)){return 1;}
if(ch==95){return 1;}
return 0;
}

int restc(int ch){
if(firstc(ch)==1){return 1;}
if((48<=ch)&(ch<=57)){return 1;}
return 0;
}

int nameeq(int a,int alen,int b,int blen){
if(alen!=blen){return 0;}
int i=0;
while(i<alen){
if(rb(a+i)!=rb(b+i)){return 0;}
i=i+1;
}
return 1;
}

int tbase(int b){return b+*(b+96)+*(b+104)*48;}
int teq(int a,int b,int n){int i=0;while(i<n){if(rb(a+i)!=rb(b+i)){return 0;}i=i+1;}return 1;}
int tname(int a){if(firstc(rb(a))==0){return 0;}int i=1;while((i<64)&(rb(a+i)!=0)){if(restc(rb(a+i))==0){return 0;}i=i+1;}if(i==64){return 0;}while(i<64){if(rb(a+i)!=0){return 0;}i=i+1;}return 1;}
int tfind(int b,int tag){int h=tbase(b);int d=h+40;int i=0;while(i<*(h+24)){if(teq(d,tag,64)==1){return d;}d=d+112+*(d+88)*176;i=i+1;}return 0;}
int tfuns(int b){int h=tbase(b);int d=h+40;int i=0;while(i<*(h+24)){d=d+112+*(d+88)*176;i=i+1;}return d;}
int trefresolve(int b,int r){int resolved=1;int kind=*r;int depth=*(r+8);if((kind<1)|((14<kind)&((fpword(kind)==0)|(depth!=0)))|(depth<0)|(63<depth)){return 0;}if(kind==4){if(tdname(r+16)==0){return 0;}resolved=tfind(b,r+16);if(resolved==0){return 0;}}else{int i=0;while(i<64){if(rb(r+16+i)!=0){return 0;}i=i+1;}}if(depth<31){if((*(r+80)>>(2*(depth+1)))!=0){return 0;}if(*(r+88)!=0){return 0;}}
if((31<=depth)&(depth<63)){if((*(r+88)>>(2*(depth-31)))!=0){return 0;}}
return resolved;}
int tproduct(int a,int b,int limit){if((a<0)|(b<0)|(limit<0)){return 0-1;}int total=0;while(b!=0){if((b&1)!=0){if(limit-total<a){return 0-1;}total=total+a;}b=b>>1;if(b!=0){if(limit-a<a){return 0-1;}a=a+a;}}return total;}
int tbfrank(int k){if(k==5){return 0;}if((k==2)|(k==6)|(k==7)){return 1;}if((k==8)|(k==9)){return 2;}if((k==1)|(k==10)){return 3;}if((k==11)|(k==12)){return 4;}if((k==13)|(k==14)){return 5;}return 0-1;}
int tcallref(int b,int r,int index){
if(*(r+8)!=0){return 1;}
if(*r==3){return index==0;}
if(*r!=4){return 1;}
if(index==0){return 0;}
int d=tfind(b,r+16);if(d==0){return 0;}
return (*(d+64)==1)&(*(d+104)!=2)&(*(d+104)!=5)&(0<*(d+72));}
int tvalid(int b,int n){
int h=0;
int end=0;
int dc=0;
int fc=0;
int d=0;
int i=0;
int total=0;
int fields=0;
int complete=0;
int old=0;
int j=0;
int used=0;
int alignment=0;
int rank=0;
int f=0;
int k=0;
int size=0;
int al=0;
int child=0;
int c=0;
int off=0;
int bytes=0;
int sym=0;
int count=0;
int lane=0;
int r=0;
int wire=0;
int want=0;
int sawbf=0;int bitfield=0;int named=0;int anyname=0;int width=0;int shift=0;int packrank=0-1;int packsize=0;int packoffset=0;int packbits=0;int brank=0;
if(tbase(b)==b+n){return 1;}
h=tbase(b);end=b+n;
if(end-h<40){return 0;}
if(*h!=(20033|(16715<<16)|(22868<<32)|(49<<48))){return 0;}
if(((*(h+8)!=6)&(*(h+8)!=7))|(*(h+16)!=end-h)){return 0;}
dc=*(h+24);fc=*(h+32);
if((dc<0)|((end-h)/112<dc)|(fc<0)|((end-h)/944<fc)|(fc!=*(b+88))){return 0;}
d=h+40;i=0;total=0;
while(i<dc){
if(end-d<112){return 0;}fields=*(d+88);
if((fields<0)|((end-d-112)/176<fields)){return 0;}total=total+fields;
if(end-d-112<fields*176){return 0;}
if((tdname(d)==0)|(*(d+104)<0)|(5<*(d+104))){return 0;}
if(((*(d+104)==0)|(*(d+104)==3))!=(tname(d)==1)){return 0;}
if((*(d+104)==2)&(fields!=1)){return 0;}
complete=*(d+64);
if(((*(d+104)==1)|(*(d+104)==4))&(complete!=1)){return 0;}
if(*(d+104)==5){if((complete!=1)|(*(d+72)!=0)|(*(d+80)!=0)|(fields==0)|(*(d+96)<0)|(1<*(d+96))|((*(d+96)==1)&(fields==1))){return 0;}}
else{if((complete==0)&(*(d+104)!=2)){if((*(d+72)!=0)|(*(d+80)!=0)|(fields!=0)|(*(d+96)!=0)){return 0;}}
else{if(((complete!=1)&((complete!=0)|(*(d+104)!=2)))|(*(d+72)<0)|((*(d+72)==0)&((*(d+104)!=2)|(complete!=0)))|(fields==0)|(*(d+96)<=0)|(dc<*(d+96))|(16<*(d+80))|(pow2(*(d+80))==0)){return 0;}}
}
old=h+40;j=0;while(j<i){if(teq(d,old,64)==1){return 0;}old=old+112+*(old+88)*176;j=j+1;}
d=d+112+fields*176;i=i+1;}
old=d;j=0;while(j<fc){if(end-old<944){return 0;}count=*(old+72);
if((count<0)|((end-old-176)/96<count)){return 0;}k=tsize(old);
if(end-old<k){return 0;}old=old+k;j=j+1;}if(old!=end){return 0;}
d=h+40;i=0;
while(i<dc){used=0;alignment=1;rank=1;j=0;packrank=0-1;anyname=0;
while(j<*(d+88)){
f=d+112+j*176;
bitfield=(*(f+168)&(1<<31))!=0;named=tname(f);if(trefresolve(b,f+64)==0){return 0;}
if(named==0){if(bitfield==0){return 0;}k=0;while(k<64){if(rb(f+k)!=0){return 0;}k=k+1;}}
else{anyname=1;k=0;while(k<j){if(teq(f,d+112+k*176,64)==1){return 0;}k=k+1;}}
if(*(d+104)==5){if((*(f+160)!=j)|(*(f+168)!=1)|(tcallref(b,f+64,j)==0)){return 0;}}
else{size=0;al=1;child=0;
if(*(f+72)!=0){size=16;al=16;}
else{if(*(f+64)==1){size=8;al=8;}if((*(f+64)==2)|((5<=*(f+64))&(*(f+64)<=7))){size=1;}
if((*(f+64)==8)|(*(f+64)==9)){size=2;al=2;}
if((10<=*(f+64))&(*(f+64)<=14)){size=8;al=8;}
if(*(f+64)==4){c=tfind(b,f+80);if(*(c+64)!=1){return 0;}size=*(c+72);al=*(c+80);child=*(c+96);}}
if((size<=0)|(*(d+96)<=child)|(*(f+168)<0)|((*(f+168)==0)&((*(d+104)!=2)|(*(d+64)!=0)))){return 0;}
if(*(d+104)==2){if((*(f+160)!=0)|(*(d+64)!=(*(f+168)!=0))){return 0;}
if(*f!=(101|(108<<8)|(101<<16)|(109<<24)|(101<<32)|(110<<40)|(116<<48))){return 0;}
k=8;while(k<64){if(rb(f+k)!=0){return 0;}k=k+1;}}
if(rank<child+1){rank=child+1;}
if(bitfield==1){
if((*(h+8)!=7)|(1<*(d+104))|(*(f+168)&((0-1)-((1<<31)|8191)))|(*(f+72)!=0)){return 0;}
brank=tbfrank(*(f+64));width=*(f+168)&127;shift=(*(f+168)>>7)&63;
if((brank<0)|(size*8<width)|((brank==0)&(1<width))|((width==0)&(named==1))){return 0;}
if(width==0){used=alignup(used,al);packrank=0-1;if((used<0)|(used!=*(f+160))|(shift!=0)){return 0;}}
else{if((packrank==brank)&(packsize==size)&(packbits+width<=size*8)){off=packoffset;if(shift!=packbits){return 0;}}
else{off=alignup(used,al);if((off<0)|(shift!=0)|(((32767<<48)|(65535<<32)|(65535<<16)|65535)-off<size)){return 0;}used=off+size;}
if(off!=*(f+160)){return 0;}packrank=brank;packsize=size;packoffset=off;packbits=shift+width;}
sawbf=1;
}else{packrank=0-1;if((1<<31)<=*(f+168)){return 0;}
off=alignup(used,al);if(3<=*(d+104)){off=0;}if((off<0)|(off!=*(f+160))){return 0;}
bytes=tproduct(size,*(f+168),((32767<<48)|(65535<<32)|(65535<<16)|65535)-off);if(bytes<0){return 0;}if(3<=*(d+104)){if(used<bytes){used=bytes;}}else{used=off+bytes;}}
if(alignment<al){alignment=al;}}j=j+1;}
if((*(d+104)!=5)&((*(d+64)==1)|(*(d+104)==2))){if(anyname==0){return 0;}if((alignup(used,alignment)!=*(d+72))|(alignment!=*(d+80))|(rank!=*(d+96))){return 0;}}
d=d+112+*(d+88)*176;i=i+1;}
if((*(h+8)==7)!=sawbf){return 0;}
i=0;while(i<fc){f=tfunsymbol(b,i);sym=symraw(b,i);
if((teq(f,sym+8,64)==0)|((*(f+64)&3)!=*(sym+72))|((*(f+64)>>2)!=((*(sym+80)!=2)*(*(sym+104))))|(*(f+72)!=*(sym+120))){return 0;}
count=*(f+72);if((*(f+64)<1)|(7<*(f+64))|((*(f+64)&3)==0)|((*(f+64)&4)!=0)&(count==0)){return 0;}if(count<0){return 0;}
j=0;lane=0;
while((j<9)|(j<=count)){r=f+80+j*96;
if(count<j){k=0;while(k<96){if(rb(r+k)!=0){return 0;}k=k+1;}}
else{if(trefresolve(b,r)==0){return 0;}
if(tcallref(b,r,j)==0){return 0;}
wire=*(r+8)*1000+*r;want=*(sym+112);if(j!=0){want=*(sym+120+j*8);}
if(wire!=want){return 0;}
if(j!=0){if((*(r+8)!=0)|(*r==4)){lane=alignup(lane,2)+2;}else{lane=lane+1;}}}
j=j+1;}i=i+1;}
return 1;}

int modbase(int i){
int d=*(131000+80);
return *(d+i*16);
}

int symbase(int m,int s){
int b=modbase(m);
return symraw(b,s);
}

int vhead(int b,int n){
if(n<112){return 0;}
if(rb(b)!=65){return 0;}
if(rb(b+1)!=78){return 0;}
if(rb(b+2)!=75){return 0;}
if(rb(b+3)!=65){return 0;}
if(rb(b+4)!=79){return 0;}
if(rb(b+5)!=77){return 0;}
if(rb(b+6)!=49){return 0;}
if(rb(b+7)!=0){return 0;}
if(*(b+8)!=6){return 0;}
if(*(b+16)!=112){return 0;}
if(*(b+24)!=n){return 0;}
int co=*(b+32);
int cs=*(b+40);
int ca=*(b+48);
int ro=*(b+56);
int rs=*(b+64);
int ra=*(b+72);
int so=*(b+80);
int sc=*(b+88);
int xo=*(b+96);
int xc=*(b+104);
if((co<0)|(ro<0)|(rs<0)|(so<0)|(xo<0)|(sc<0)|(xc<0)|(n<so)|(n<xo)){return 0;}
if(co!=112){return 0;}
if(cs<0){return 0;}
if((cs&3)!=0){return 0;}
if(ca!=4){return 0;}
if((co&(ca-1))!=0){return 0;}
if((ra<8)|(pow2(ra)==0)){return 0;}
if((ro&(ra-1))!=0){return 0;}
if(((so&7)!=0)|((xo&7)!=0)){return 0;}
int ce=co+cs;
if(ce<co){return 0;}
int re=ro+rs;
if(re<ro){return 0;}
if(ro!=alignup(ce,8)){return 0;}
int gap=ce;while(gap<ro){if(rb(b+gap)!=0){return 0;}gap=gap+1;}
if(so<re){return 0;}
if(((n-so)>>3)<sc){return 0;}
int sx=so;int si=0;int count=0;int stride=0;
if((xo<so)|((xo-so)/192<sc)){return 0;}
while(si<sc){if(xo-sx<192){return 0;}count=*(b+sx+120);
if((count<0)|((xo-sx-128)/8<count)){return 0;}
stride=ssize(b+sx);if(xo-sx<stride){return 0;}sx=sx+stride;si=si+1;}
if(xo!=sx){return 0;}
if(((n-xo)>>3)<xc){return 0;}
int xe=xo+xc*48;
if(xe<xo){return 0;}
if((n<xe)|(xe<0)){return 0;}
if((xe!=n)&(n-xe<40)){return 0;}
return 1;
}

int vsyms(int b,int n){
int cs=*(b+40);
int so=*(b+80);
int sc=*(b+88);
int s=0;
while(s<sc){
int q=symraw(b,s);
int nl=*q;
if((nl<=0)|(63<nl)){return 0;}
if(firstc(rb(q+8))==0){return 0;}
int p=1;
while(p<nl){if(restc(rb(q+8+p))==0){return 0;}p=p+1;}
while(p<64){if(rb(q+8+p)!=0){return 0;}p=p+1;}
int bind=*(q+72);
int kind=*(q+80);
int sec=*(q+88);
int val=*(q+96);
int size=*(q+104);
int rt=*(q+112);
int ac=*(q+120);
if((kind!=1)&(kind!=2)&(kind!=3)){return 0;}
if(kind==3){
if((bind!=2)|(tbase(b)==b+n)|(size<0)|(size>1)|((size==1)&(ac==0))){return 0;}}
if((kind==2)&((ac!=0)|(rt<1000))){return 0;}
if(ac<0){return 0;}
if((pubtype(rt)==0)&(tbase(b)==b+*(b+24))){return 0;}
if((bind==1)|(bind==3)){

if(kind==1){if((sec!=1)|(val<0)|(cs<=val)|((val&3)!=0)|(size<0)|(1<size)|((size==1)&(ac==0))){return 0;}}
else{if((sec!=3)|(val!=s)|(size<=0)){return 0;}}
}else{
if(bind!=2){return 0;}
if((sec!=0)|(val!=0)|((kind==2)&(size!=0))|((kind==1)&((size<0)|(1<size)|((size==1)&(ac==0))))){return 0;}
}
p=0;
while(p<ac){int pt=*(q+128+p*8);if((pt==3)|((pubtype(pt)==0)&(tbase(b)==b+*(b+24)))){return 0;}p=p+1;}
if(fpvalid(q)==0){return 0;}
while(p<8){if(*(q+128+p*8)!=0){return 0;}p=p+1;}
int t=s+1;
while(t<sc){
int z=symraw(b,t);
if(nameeq(q+8,nl,z+8,*z)==1){return 0;}
t=t+1;
}
s=s+1;
}
return 1;
}

int vreloc(int b,int n){
int cs=*(b+40);
int so=*(b+80);
int sc=*(b+88);
int xo=*(b+96);
int xc=*(b+104);
int r=0;
while(r<xc){
int q=b+xo+r*48;
int sec=*q;
int off=*(q+8);
int width=*(q+16);
int kind=*(q+24);
int si=*(q+32);
if((sec!=1)|(width!=4)|((kind!=1)&(kind!=2))){return 0;}
if((off&3)!=0){return 0;}
if((cs<off)|(cs-off<4)){return 0;}
if((si<0)|(sc<=si)){return 0;}
if((*(symraw(b,si)+72)!=2)|(*(symraw(b,si)+80)!=1)){return 0;}
r=r+1;
}
return 1;
}

int validmod(int m){
int d=*(131000+80);
int b=*(d+m*16);
int n=*(d+m*16+8);
if(vhead(b,n)==0){return 0;}
if(vsyms(b,n)==0){return 0;}
if(tvalid(b,n)==0){return 0;}
if(vreloc(b,n)==0){return 0;}
return 1;
}

int tsymbol(int sym){int m=0;while(m<*(131000+72)){int b=modbase(m);int i=0;while(i<*(b+88)){if(symbase(m,i)==sym){if(tbase(b)==b+*(b+24)){return 0;}return tfunsymbol(b,i);}i=i+1;}m=m+1;}return 0;}
int tpairs(){int m=0;while(m<*(131000+72)){int b=modbase(m);if(tbase(b)<b+*(b+24)){int d=tbase(b)+40;int i=0;while(i<*(tbase(b)+24)){int n=0;while(n<m){int peer=modbase(n);if(tbase(peer)<peer+*(peer+24)){int other=tfind(peer,d);if(other!=0){if(((*(d+104)==0)|(*(d+104)==3))&(*(d+64)==1)&(*(other+64)==1)){int ap=pspublic(b,d);int bp=pspublic(peer,other);if((ap<0)|(bp<0)){return 0;}if((ap==1)&(bp==1)){int c=tgstart(b,peer);if(tgadd(c,d,other)==0){return 0;}if(tgwalk(c)==0){return 0;}}}}}n=n+1;}d=d+112+*(d+88)*176;i=i+1;}}m=m+1;}return 1;}
int sigsame(int a,int b){
int ta=tsymbol(a);int tb=tsymbol(b);
if((*(a+80)==3)|(*(b+80)==3)){if((ta==0)|(tb==0)){return 0;}}
if((ta==0)!=(tb==0)){
int typed=ta;int part=0;int ref=0;
if(typed==0){typed=tb;}
while(part<=*(typed+72)){
if(tgwork()==0){return 0;}
ref=typed+80+part*96;
if((*(ref+80)!=0)|(*(ref+88)!=0)){return 0;}
part=part+1;
}
}
if((ta!=0)&(tb!=0)){if(*(ta+72)!=*(tb+72)){return 0;}
int c=tgstart(tmodule(a),tmodule(b));int j=0;
while(j<=*(ta+72)){if(tgref(c,ta+80+j*96,tb+80+j*96)==0){return 0;}j=j+1;}
if(tgwalk(c)==0){return 0;}}
if((*(a+80)==2)!=(*(b+80)==2)){return 0;}
if((*(a+80)!=2)&(*(a+104)!=*(b+104))){return 0;}
if(*(a+112)!=*(b+112)){return 0;}
int ac=*(a+120);
if(ac!=*(b+120)){return 0;}
int p=0;
while(p<ac){if(*(a+128+p*8)!=*(b+128+p*8)){return 0;}p=p+1;}
return 1;
}


int findexp(int imp,int want){
int mc=*(131000+72);
int count=0;
int fm=0-1;
int fs=0-1;
int il=*imp;
int m=0;
while(m<mc){
int b=modbase(m);
int sc=*(b+88);
int s=0;
int q=b+*(b+80);
while(s<sc){
if(*(q+72)==1){
if(nameeq(imp+8,il,q+8,*q)==1){count=count+1;fm=m;fs=s;}
}
q=q+ssize(q);s=s+1;
}
m=m+1;
}
if(want==0){return count;}
if(want==1){return fm;}
return fs;
}

int checkgroup(int owner,int decl){
int m=0;int s=0;int b=0;int peer=0;
int providers=0;int bad=0;
while(m<*(131000+72)){
if(m!=owner){
b=modbase(m);s=0;peer=b+*(b+80);
while(s<*(b+88)){
if(tgwork()==0){return 9;}
if(*(peer+72)!=3){
if(nameeq(decl+8,*decl,peer+8,*peer)==1){
if(*(peer+72)==1){
if((*(decl+72)==1)|(providers!=0)){return 3;}
providers=1;}
if((*(decl+72)==2)&((*(peer+72)==1)|(*(decl+80)==3))){
if(sigsame(decl,peer)==0){bad=1;}}}}
peer=peer+ssize(peer);s=s+1;}}
m=m+1;}
if(bad!=0){return 5;}
if((*(decl+72)==2)&(*(decl+80)!=3)&(providers==0)){return 4;}
return 0;}

int groupsok(){
int mc=*(131000+72);
int m=0;int error=0;int status=0;
while(m<mc){
int b=modbase(m);
int sc=*(b+88);
int s=0;
int q=b+*(b+80);
while(s<sc){
if(tgwork()==0){return 9;}
if(*(q+72)!=3){
status=checkgroup(m,q);
if((status==3)|(status==9)){return status;}
if((status!=0)&((error==0)|(status<error))){error=status;}}
q=q+ssize(q);s=s+1;
}
m=m+1;
}
return error;
}

int pmode(int m){
int b=modbase(m);
if(*(b+64)<32){return 0;}return *(b+*(b+56))==(12343|(20529<<16));
}

int pmeta(int m){int b=modbase(m);return b+*(b+56);}

int pframe(int m,int index){
int q=pmeta(m)+32;
int i=0;
while(i<index){q=q+32+*(q+24)*32;i=i+1;}
return q;
}

int preloc(int m,int off){
int b=modbase(m);
int r=0;
int found=0;
while(r<*(b+104)){
int q=b+*(b+96)+r*48;
if(*(q+8)==off){if(found!=0){return 0-1;}found=q;}
r=r+1;
}
return found;
}

int plstart(int m){return pframe(m,*(pmeta(m)+24));}
int plcount(int m){if(pmode(m)==0){return 0;}return *plstart(m);}
int pltotal(){int i=0;int total=0;while(i<*(131000+72)){total=total+plcount(i);i=i+1;}return total;}
int plbytes(int m){return *(modbase(m)+64)-56-(cmbytes(m)!=0)*32;}
int plvalid(int m,int q){
int b=modbase(m);int end=pmeta(m)+*(b+64);int n=0;int i=0;int start=0;
int site=0;int length=0;int padded=0;int prior=0;int j=0;
if(end-q<8){return 0;}n=*q;q=q+8;start=q;
if((n<0)|((end-q)/16<n)){return 0;}
while(i<n){
if(end-q<16){return 0;}site=*q;length=*(q+8);
if((site<4)|((site&3)!=0)|(*(b+40)-4<site)|(length<=0)|(65535<length)){return 0;}
if(ankaload32(b+112+site)!=((57<<26))){return 0;}
if(ankaload32(b+112+site-4)!=((22<<26)|29)){return 0;}
prior=start;j=0;while(j<i){if(*prior==site){return 0;}prior=prior+16+alignup(*(prior+8),8);j=j+1;}
padded=alignup(length,8);if(end-q-16<padded){return 0;}
if(rb(q+16+length-1)!=0){return 0;}
j=length;while(j<padded){if(rb(q+16+j)!=0){return 0;}j=j+1;}
q=q+16+padded;i=i+1;
}
if(*(pmeta(m)+8)==7){return psvalid(m,q);}return q==end;
}

int pvalid(int m){
int b=modbase(m);
int cs=*(b+40);
int rs=*(b+64);
int limit=*(131000+168);
if(limit<=0){return 0;}
if((limit<*(b+24))|(rs<64)){return 0;}
if(*(b+56)!=alignup(112+cs,8)){return 0;}
if(*(b+80)!=*(b+56)+rs){return 0;}
int h=pmeta(m);
if((*h!=(12343|(20529<<16)))|(*(h+8)!=7)|(*(h+16)!=cs)){return 0;}
int count=*(h+24);
if((count<0)|((count==0)&(cs!=0))|(*(b+64)/32<count)){return 0;}
int end=h+rs;
int q=h+32;
int i=0;
int covered=0;
while(i<count){
if(end-q<32){return 0;}
int start=*q;
int stop=*(q+8);
int n=*(q+24);
if((n<0)|((end-q)/16<n)){return 0;}
if(((end-q-32)>>5)<n){return 0;}
if((start<0)|(stop<=start)|(cs<stop)|((start&3)!=0)|((stop&3)!=0)){return 0;}
if(ankaload32(b+112+start)!=((44<<26)|i)){return 0;}
int j=0;
int other=h+32;
while(j<i){
if((start<*(other+8))&(*other<stop)){return 0;}
other=other+32+*(other+24)*32;
j=j+1;
}
covered=covered+stop-start;
if(cs<covered){return 0;}
q=q+32+n*32;
i=i+1;
}
if((plvalid(m,q)==0)|(covered!=cs)){return 0;}
int s=0;
int f=0;
while(s<*(b+88)){
int sym=symbase(m,s);
int lane=0;
int p=0;
limit=*(sym+120);
while(p<limit){
if((1000<=*(sym+128+p*8))|(*(sym+128+p*8)==4)){lane=alignup(lane,2)+2;}else{lane=lane+1;}
p=p+1;
}

if((*(sym+72)!=2)&(*(sym+80)==1)){
if(count<=f){return 0;}
if(*(sym+96)!=*pframe(m,f)){return 0;}
f=f+1;
}
s=s+1;
}
if(f!=count){return 0;}
int r=0;
while(r<*(b+104)){
int rel=b+*(b+96)+r*48;
int off=*(rel+8);
if((*(rel+40)!=0)|(preloc(m,off)!=rel)){return 0;}
if(ankaload32(b+112+off)!=((53-3*(*(rel+24)))<<26)){return 0;}
r=r+1;
}
int pc=0;
int owner=0;
int ceiling=0;
while(pc<cs){
int word=ankaload32(b+112+pc);
int op=word>>26;
if(op==44){
int index=word&((1<<26)-1);
if(count<=index){return 0;}
int frame=pframe(m,index);
if(*frame!=pc){return 0;}
owner=pc;ceiling=*(frame+8);
}
if(op==48){
if(tgwork()==0){return 0;}
int delta=word&((1<<22)-1);
if((1<<21)<=delta){delta=delta-(1<<22);}
int landing=pc+4*delta;
if((landing<=owner)|(ceiling<=landing)){return 0;}
if((ankaload32(b+112+landing)>>26)==56){return 0;}
}
if((op==50)|(op==47)){
if((word>>22)!=(op<<4)){return 0;}
if(preloc(m,pc)==0){
int disp=word&((1<<22)-1);
if((1<<21)<=disp){disp=disp-(1<<22);}
int target=pc+disp*4;
int matches=0;
i=0;
q=h+32;
while(i<count){if(*q==target){matches=matches+1;}q=q+32+*(q+24)*32;i=i+1;}
if(matches!=1){return 0;}
}
}
pc=pc+4;
}
return 1;
}

int pprofile(){
int limit=*(131000+176);
if(limit<=0){return 0-1;}
int mode=pmode(0);
int mc=*(131000+72);
int m=0;
int code=0;
int metadata=88;
int frames=0;
while(m<mc){
if(pmode(m)!=mode){return 0-1;}
if(mode==1){
if(pvalid(m)==0){return 0-1;}
int b=modbase(m);
int cs=*(b+40);
int rs=plbytes(m);
int fc=*(pmeta(m)+24);
if((code&(*(b+48)-1))!=0){return 0-1;}
if(((limit-code)<cs)|((limit-metadata)<rs)|((limit/32-frames)<fc)){return 0-1;}
code=code+cs;metadata=metadata+rs;frames=frames+fc;
}
m=m+1;
}
if((limit/24<pltotal())|(limit-alignup(code,8)<metadata)){return 0-1;}
return frames;
}

int codebase(int index){
int cur=0;
int m=0;
while(m<=index){
int b=modbase(m);
cur=alignup(cur,*(b+48));
if(cur<0){return 0-1;}
if(m==index){return cur;}
int next=cur+*(b+40);
if(next<cur){return 0-1;}
cur=next;
m=m+1;
}
return 0-1;
}

int codesize(){
int mc=*(131000+72);
int cur=0;
int m=0;
while(m<mc){
int b=modbase(m);
cur=alignup(cur,*(b+48));
if(cur<0){return 0-1;}
int next=cur+*(b+40);
if(next<cur){return 0-1;}
cur=next;
m=m+1;
}
return cur;
}

int robase(int index){
int cur=codesize();
if(cur<0){return 0-1;}
int m=0;
while(m<=index){
int b=modbase(m);
int rs=*(b+64);
if(0<rs){
cur=alignup(cur,*(b+72));
if(cur<0){return 0-1;}
if(m==index){return cur;}
int next=cur+rs;
if(next<cur){return 0-1;}
cur=next;
}else{
if(m==index){return 0;}
}
m=m+1;
}
return 0;
}

int imagegeom(int want){
int mc=*(131000+72);
int cur=codesize();
if(cur<0){return 0-1;}
if(pmode(0)==1){
cur=alignup(cur,8);if(cur<0){return 0-1;}
if(want==0){return cur;}
cur=cur+64+((pltotal()!=0)|(pshas()!=0))*8+pshas()*16;
int index=0;
while(index<mc){cur=cur+plbytes(index);index=index+1;}
return cur;
}
int lit=0;
int m=0;
while(m<mc){
int b=modbase(m);
int rs=*(b+64);
if(0<rs){
cur=alignup(cur,*(b+72));
if(cur<0){return 0-1;}
if(lit==0){lit=cur;}
int next=cur+rs;
if(next<cur){return 0-1;}
cur=next;
}
m=m+1;
}
if(want==0){return lit;}
return cur;
}


int findentry(int want){
int ep=*(131000+104);
int el=*(131000+112);
int mc=*(131000+72);
int count=0;
int fm=0-1;
int fs=0-1;
int m=0;
while(m<mc){
int b=modbase(m);
int sc=*(b+88);
int s=0;
while(s<sc){
int q=symbase(m,s);
if((*(q+72)==1)&(*(q+80)==1)){
if(nameeq(ep,el,q+8,*q)==1){count=count+1;fm=m;fs=s;}
}
s=s+1;
}
m=m+1;
}
if(want==0){return count;}
if(want==1){return fm;}
return fs;
}

int relocsok(){
int mc=*(131000+72);
int m=0;
while(m<mc){
int b=modbase(m);
int xo=*(b+96);
int xc=*(b+104);
int r=0;
while(r<xc){
int q=b+xo+r*48;
if(*(q+40)!=0){return 6;}
int si=*(q+32);
int imp=symbase(m,si);
if(findexp(imp,0)!=1){return 6;}
int em=findexp(imp,1);
int es=findexp(imp,2);
int exp=symbase(em,es);
if(sigsame(imp,exp)==0){return 6;}
int patch=codebase(m)+*(q+8);
int target=codebase(em)+*(exp+96);
if((patch<0)|(target<0)){return 6;}
if((patch&3)!=0){return 6;}
if((target&3)!=0){return 6;}
if(patch<=target){
if(((1<<23)-4)<target-patch){return 6;}
}else{
if((1<<23)<patch-target){return 6;}
}
r=r+1;
}
m=m+1;
}
return 0;
}

int zeroout(int size){
int out=*(131000+88);
int p=0;
while(p+4<=size){ankastore32(out+p,0);p=p+4;}
while(p<size){wb(out+p,0);p=p+1;}
return 0;
}

int copysecs(){
int out=*(131000+88);
int mc=*(131000+72);
int m=0;
while(m<mc){
int b=modbase(m);
int cb=codebase(m);
int cs=*(b+40);
int co=*(b+32);
int p=0;
while(p<cs){ankastore32(out+cb+p,ankaload32(b+co+p));p=p+4;}
int rs=*(b+64);
if((0<rs)&(pmode(0)==0)){
int rb0=robase(m);
int ro=*(b+56);
p=0;
while(p<rs){wb(out+rb0+p,rb(b+ro+p));p=p+1;}
}
m=m+1;
}
return 0;
}

int pmerge(int frames){
int count=0;int src=0;int i=0;int size=0;
int out=*(131000+88);
int cs=codesize();
int dest=out+alignup(cs,8);
*dest=12343|(20529<<16);*(dest+8)=7;*(dest+16)=cs;*(dest+24)=frames;
dest=dest+32;
int prefix=0;
int m=0;
while(m<*(131000+72)){
int base=codebase(m);
count=*(pmeta(m)+24);
i=0;
while(i<count){
src=pframe(m,i);
size=32+*(src+24)*32;
*dest=*src+base;*(dest+8)=*(src+8)+base;
int p=16;
while(p<size){*(dest+p)=*(src+p);p=p+8;}
if((1<<26)<=prefix+i){return 0;}ankastore32(out+base+*src,(44<<26)|(prefix+i));
dest=dest+size;
i=i+1;
}
prefix=prefix+count;
m=m+1;
}
if((pltotal()!=0)|(pshas()!=0)){
*dest=pltotal();dest=dest+8;m=0;
while(m<*(131000+72)){
count=plcount(m);src=plstart(m)+8;i=0;
while(i<count){
int length=*(src+8);size=alignup(length,8);int j=0;
*dest=*src+codebase(m);*(dest+8)=length;
while(j<size){*(dest+16+j)=*(src+16+j);j=j+8;}
dest=dest+16+size;src=src+16+size;i=i+1;
}
m=m+1;
}
}
if(pshas()!=0){dest=psmerge(dest);if(dest==0){return 0;}}return cmmerge(dest);
}

int patchall(){
int out=*(131000+88);
int mc=*(131000+72);
int m=0;
while(m<mc){
int b=modbase(m);
int xo=*(b+96);
int xc=*(b+104);
int r=0;
while(r<xc){
int q=b+xo+r*48;
int imp=symbase(m,*(q+32));
int em=findexp(imp,1);
int es=findexp(imp,2);
int exp=symbase(em,es);
int patch=codebase(m)+*(q+8);
int target=codebase(em)+*(exp+96);
int disp=(target>>2)-(patch>>2);
int opcode=50;if(*(q+24)==2){opcode=47;}
int word=(opcode<<26)|((disp<<42)>>42);
ankastore32(out+patch,word);
r=r+1;
}
m=m+1;
}
return 0;
}

int fail(int code){
*(131000+120)=code;
return code;
}

int main(){
int mc=*(131000+72);
if(mc<=0){return fail(1);}
int profile=*(131000+160);
if((*(131000+184)!=143)|(*(131000+168)<=0)|(*(131000+176)<=0)){return fail(9);}
if((profile!=0)&(profile!=2)&(profile!=3)){return fail(9);}
int d=*(131000+80);
int out=*(131000+88);
int cap=*(131000+96);
int ep=*(131000+104);
int el=*(131000+112);
if((d<=0)|(out<=0)|(cap<=0)|(ep<=0)){return fail(1);}
if((el<=0)|(63<el)){return fail(8);}
if(firstc(rb(ep))==0){return fail(8);}
int p=1;
while(p<el){if(restc(rb(ep+p))==0){return fail(8);}p=p+1;}
int m=0;
while(m<mc){if(validmod(m)==0){return fail(2);}m=m+1;}
if(profile==2){if((mc!=1)|(pmode(0)!=1)){return fail(9);}}
if(profile==3){if(pmode(0)!=1){return fail(9);}}
if((cap<192)|(*(131000+192)<=0)){return fail(7); }
*(131000+200)=*(131000+192);
int pf=pprofile();
if(pf<0){return fail(9);}
if((cap<192)|(*(131000+192)<=0)){return fail(7);}
*(out+128+24)=cap-128;*(out+128+32)=*(131000+192);
if(tpairs()==0){return fail(9);}
int ir=groupsok();
if(ir!=0){return fail(ir);}if(pslinks()==0){return fail(9);}
int cs=codesize();
int lit=imagegeom(0);
int ims=imagegeom(1);
if((cs<=0)|(ims<cs)|(ims<0)){return fail(7);}
if(cap<ims){return fail(7);}
if(findentry(0)!=1){return fail(8);}
int em=findentry(1);
int es=findentry(2);
int ent=codebase(em)+*(symbase(em,es)+96);
if((ent<0)|(cs<=ent)|((ent&3)!=0)){return fail(8);}
if(0<pf){
if(el!=4){return fail(8);}
if((profile==2)&(ent!=0)){return fail(8);}
if((rb(ep)!=109)|(rb(ep+1)!=97)|(rb(ep+2)!=105)|(rb(ep+3)!=110)){return fail(8);}
int entrysym=symbase(em,es);
if(*(entrysym+112)!=1){return fail(8);}
if(profile==2){
if((*(entrysym+120)!=2)|(*(entrysym+128)!=2001)|(*(entrysym+136)!=1001)){return fail(8);}
}else{
if(*(entrysym+120)!=0){return fail(8);}
}
}
int rr=relocsok();
if(rr!=0){return fail(rr);}
zeroout(ims);
copysecs();
if(0<pf){if(pmerge(pf)==0){return fail(9);}}
patchall();
*(131000+128)=cs;
*(131000+136)=lit;
*(131000+144)=ent;
*(131000+152)=ims;
*(131000+120)=0;
return 0;
}

int tdname(int a){
if(tname(a)==1){return 1;}if(rb(a)!=64){return 0;}int i=1;int c=0;
while(i<8){c=rb(a+i);if(((c<48)|(57<c))&((c<65)|(70<c))){return 0;}i=i+1;}
while(i<64){if(rb(a+i)!=0){return 0;}i=i+1;}return 1;
}
int tgwork(){if(*(131000+200)<=0){return 0;}*(131000+200)=*(131000+200)-1;return 1;}
int tgadd(int c,int a,int b){
int i=0;int n=*(c+16);int p=c+48;
while(i<n){if(tgwork()==0){return 0;}if((*(p+i*16)==a)&(*(p+i*16+8)==b)){return 1;}i=i+1;}
if((tgwork()==0)|(*(c+24)<64+n*16)){return 0;}
*(p+n*16)=a;*(p+n*16+8)=b;*(c+16)=n+1;return 1;
}
int tgref(int c,int a,int b){
if(tgwork()==0){return 0;}
if((teq(a,b,16)==0)|(teq(a+80,b+80,16)==0)){return 0;}
if(*a==4){return tgadd(c,tfind(*c,a+16),tfind(*(c+8),b+16));}return 1;
}
int tgwalk(int c){
int i=0;int a=0;int b=0;int j=0;int x=0;int y=0;int kind=0;
while(i<*(c+16)){
if(tgwork()==0){return 0;}a=*(c+48+i*16);b=*(c+56+i*16);i=i+1;
if((a==0)|(b==0)){return 0;}kind=*(a+104);
if(kind!=*(b+104)){return 0;}if((kind==5)&(*(a+96)!=*(b+96))){return 0;}if(((kind==0)|(kind==3))&(teq(a,b,64)==0)){return 0;}
if((kind==2)|((*(a+64)==1)&(*(b+64)==1))){
if(*(a+88)!=*(b+88)){return 0;}
if((*(a+64)==1)&(*(b+64)==1)){if(teq(a+72,b+72,16)==0){return 0;}}
j=0;while(j<*(a+88)){
x=a+112+j*176;y=b+112+j*176;
if((teq(x,y,64)==0)|(*(x+160)!=*(y+160))){return 0;}
if((kind!=2)|((*(a+64)==1)&(*(b+64)==1))){if(*(x+168)!=*(y+168)){return 0;}}
if(tgref(c,x+64,y+64)==0){return 0;}j=j+1;}
}}
return 1;
}
int tgstart(int a,int b){int c=*(131000+88)+128;*c=a;*(c+8)=b;*(c+16)=0;return c;}
int tmodule(int symbol){int i=0;while(i<*(131000+72)){int b=modbase(i);int first=b+*(b+80);if((first<=symbol)&(symbol<b+*(b+96))){return b;}i=i+1;}return 0;}


int psnext(int q){int p=q+56+alignup(*(q+8),8)+*(q+32)*8;int i=0;while(i<*(q+40)){p=psrelend(p);i=i+1;}return p+alignup(*(q+48),8);}
int psstart(int m){int q=plstart(m);int i=0;if(*(pmeta(m)+8)<3){return q;}int n=*q;q=q+8;
while(i<n){q=q+16+alignup(*(q+8),8);i=i+1;}return q;}
int pshas(){int m=0;while(m<*(131000+72)){if((pmode(m)==1)&(*(pmeta(m)+8)==7)){return 1;}m=m+1;}return 0;}
int pscount(int m,int which){if(pmode(m)==0){return 0;}if(*(pmeta(m)+8)!=7){return 0;}return *(psstart(m)+which*8);}
int pstotal(int which){int m=0;int n=0;while(m<*(131000+72)){n=n+pscount(m,which);m=m+1;}return n;}
int pssites(int m){int i=0;int q=psstart(m)+16;while(i<pscount(m,0)){q=psnext(q);i=i+1;}return q;}
int psvalid(int m,int q){
int b=modbase(m);int end=pmeta(m)+*(b+64);int n=0;int sites=0;int i=0;int j=0;int k=0;int start=0;int prior=0;
int sym=0;int size=0;int cells=0;int rels=0;int payload=0;int off=0;int target=0;int count=0;int rp=0;int scan=0;int guard=0;int ge=0;int gb=0;
if(end-q<16){return 0;}n=*q;sites=*(q+8);q=q+16;start=q;
if((n<0)|(sites<0)|((end-q)>>4<sites)|((end-q)/56<n)){return 0;}
while(i<n){if((tgwork()==0)|(end-q<56)){return 0;}sym=*q;size=*(q+8);cells=*(q+32);rels=*(q+40);
if((sym<0)|(*(b+88)<=sym)|(size<=0)|(end-q-56<size)|(cells<0)|(rels<0)|(cells<rels)|(size/16<cells)){return 0;}
target=symbase(m,sym);if((*(target+80)!=2)|(*(target+72)==2)|(*(target+96)!=sym)|(*(target+104)!=size)){return 0;}
if((pow2(*(q+16))==0)|(16<*(q+16))|(*(q+24)<0)|(1<*(q+24))){return 0;}
prior=start;j=0;while(j<i){if((tgwork()==0)|(*prior==sym)){return 0;}prior=psnext(prior);j=j+1;}
payload=q+56;off=alignup(size,8);if((off<0)|(end-payload<off)){return 0;}j=size;while(j<off){if(rb(payload+j)!=0){return 0;}j=j+1;}
prior=payload+off;if((end-prior)/8<cells){return 0;}j=0;
while(j<cells){if(tgwork()==0){return 0;}off=*(prior+j*8);if((off<0)|((off&15)!=0)|(size-16<off)){return 0;}
if((*(payload+off)!=0)|(*(payload+off+8)!=0)){return 0;}k=0;while(k<j){if((tgwork()==0)|(*(prior+k*8)==off)){return 0;}k=k+1;}j=j+1;}
target=prior+cells*8;if((end-target)/48<rels){return 0;}j=0;rp=target;
while(j<rels){if((tgwork()==0)|(end-rp<48)){return 0;}off=*rp;sym=*(rp+8);count=0;k=0;
while(k<cells){if(*(prior+k*8)==off){count=count+1;}k=k+1;}if(count!=1){return 0;}
if((sym<0)|(*(b+88)<=sym)){return 0;}if((*(symbase(m,sym)+80)!=2)&(*(symbase(m,sym)+80)!=1)){return 0;}
int pos=*(rp+16);int base=*(rp+24);int len=*(rp+32);
if(len==0){if((*(symbase(m,sym)+80)!=1)|(base!=0)|(pos!=0)|(*(rp+40)!=0)){return 0;}}else{if((*(symbase(m,sym)+80)!=2)|(base<0)|(len<0)|(pos<base)|(len<pos-base)|(base+len<base)){return 0;}}
k=0;scan=target;while(k<j){if((tgwork()==0)|(*scan==off)){return 0;}scan=psrelend(scan);k=k+1;}
gb=*(rp+40);if((gb<0)|((gb&7)!=0)|(end-rp-48<gb)){return 0;}guard=rp+48;ge=guard+gb;
while(guard<ge){if((tgwork()==0)|(ge-guard<24)|(*guard<0)|(*(guard+8)<0)){return 0;}count=*(guard+16);if((count<25)|(ge-guard-24<alignup(count,8))){return 0;}if(psshape(guard+24,count,*(guard+32))==0){return 0;}k=count;while(k<alignup(count,8)){if(rb(guard+24+k)!=0){return 0;}k=k+1;}guard=guard+24+alignup(count,8);}
rp=ge;j=j+1;}
off=*(q+48);prior=rp;
if((off<0)|(end-prior<alignup(off,8))){return 0;}
if(off!=0){if(psshape(prior,off,size)==0){return 0;}j=off;while(j<alignup(off,8)){if(rb(prior+j)!=0){return 0;}j=j+1;}}
q=prior+alignup(off,8);i=i+1;}
count=0;j=0;while(j<*(b+88)){target=symbase(m,j);if((*(target+80)==2)&(*(target+72)!=2)){count=count+1;}j=j+1;}if(count!=n){return 0;}
if((end-q)/16<sites){return 0;}i=0;
while(i<sites){if(tgwork()==0){return 0;}off=*(q+i*16);sym=*(q+i*16+8);
if((off<4)|((off&3)!=0)|(*(b+40)-4<off)|(sym<0)|(*(b+88)<=sym)){return 0;}
if(*(symbase(m,sym)+80)!=2){return 0;}
if((ankaload32(b+112+off)!=((57<<26)))|(ankaload32(b+112+off-4)!=((22<<26)|29))){return 0;}
j=0;while(j<i){if((tgwork()==0)|(*(q+j*16)==off)){return 0;}j=j+1;}
prior=plstart(m)+8;j=0;while(j<plcount(m)){if(*prior==off){return 0;}prior=prior+16+alignup(*(prior+8),8);j=j+1;}i=i+1;}
return cmvalid(m,q+sites*16);
}
int psresolve(int m,int si){int target=symbase(m,si);int tm=m;int ts=si;int i=0;int base=0;int q=0;
if(*(target+72)==2){if(findexp(target,0)!=1){return 0-1;}tm=findexp(target,1);ts=findexp(target,2);}
while(i<tm){base=base+pscount(i,0);i=i+1;}q=psstart(tm)+16;i=0;
while(i<pscount(tm,0)){if(tgwork()==0){return 0-1;}if(*q==ts){return base+i;}q=psnext(q);i=i+1;}return 0-1;
}
int psmerge(int dest){int m=0;int q=0;int n=0;int i=0;int j=0;int size=0;int base=0;int rel=0;int r=0;int target=0;
*dest=pstotal(0);*(dest+8)=pstotal(1);dest=dest+16;
while(m<*(131000+72)){n=pscount(m,0);q=psstart(m)+16;i=0;
while(i<n){size=psnext(q)-q;j=0;while(j<size){*(dest+j)=*(q+j);j=j+8;}*dest=base+i;
rel=56+alignup(*(q+8),8)+*(q+32)*8;r=0;
while(r<*(q+40)){if(*(q+rel+32)==0){target=psfunresolve(m,*(q+rel+8));}else{target=psresolve(m,*(q+rel+8));}if(target<0){return 0;}*(dest+rel+8)=target;rel=psrelend(q+rel)-q;r=r+1;}
dest=dest+size;q=q+size;i=i+1;}base=base+n;m=m+1;}
m=0;while(m<*(131000+72)){q=pssites(m);i=0;while(i<pscount(m,1)){
target=psresolve(m,*(q+i*16+8));if(target<0){return 0;}*dest=*(q+i*16)+codebase(m);*(dest+8)=target;dest=dest+16;i=i+1;}m=m+1;}return dest;
}
int psdefinition(int m,int si){int target=symbase(m,si);
if(*(target+72)==2){if(findexp(target,0)!=1){return 0;}return symbase(findexp(target,1),findexp(target,2));}return target;}
int pslinks(){int m=0;int i=0;int q=0;int r=0;int n=0;int rel=0;int target=0;int base=0;int len=0;
while(m<*(131000+72)){q=psstart(m)+16;i=0;
while(i<pscount(m,0)){rel=q+56+alignup(*(q+8),8)+*(q+32)*8;r=0;
while(r<*(q+40)){if(tgwork()==0){return 0;}target=psdefinition(m,*(rel+8));if(target==0){return 0;}
base=*(rel+24);len=*(rel+32);
if(len==0){if((base!=0)|(*(rel+16)!=0)|(*(target+80)!=1)|(psfunresolve(m,*(rel+8))<0)){return 0;}}else{
if((*(target+80)!=2)|(base<0)|(len<0)|(*(target+104)<base)|(*(target+104)-base<len)){return 0;}
if(psresolve(m,*(rel+8))<0){return 0;}}rel=psrelend(rel);r=r+1;}
q=psnext(q);i=i+1;}
n=pscount(m,1);i=0;while(i<n){if(tgwork()==0){return 0;}if(psresolve(m,*(q+i*16+8))<0){return 0;}i=i+1;}m=m+1;}return 1;}
int pspublic(int b,int wanted){int c=tgstart(b,b);int f=tfuns(b);int i=0;int j=0;int r=0;int d=0;
while(i<*(tbase(b)+32)){if((*(f+64)&3)!=3){j=0;while(j<=*(f+72)){r=f+80+j*96;
if(*r==4){d=tfind(b,r+16);if(tgadd(c,d,d)==0){return 0-1;}}j=j+1;}}f=f+tsize(f);i=i+1;}
i=0;while(i<*(c+16)){if(tgwork()==0){return 0-1;}d=*(c+48+i*16);if(d==wanted){return 1;}
j=0;while(j<*(d+88)){r=d+112+j*176+64;if(*r==4){f=tfind(b,r+16);if(tgadd(c,f,f)==0){return 0-1;}}j=j+1;}i=i+1;}return 0;}


int pssequence(int d,int i,int low,int high){
int n=*(d+16);int row=0;int off=0;int len=0;int kind=0;int members=0;int active=0;int next=0;int prior=low;int x=0;int y=0;int oldoff=0-1;int oldlen=0;int oldkind=0;int width=0;int shift=0;
while(i<n){if(tgwork()==0){return 0-1;}row=d+24+i*24;off=*row;len=*(row+8);kind=*(row+16);
if(kind==4){if((off!=0)|(len!=0)){return 0-1;}return i+1;}
if((len<=0)|(off<low)|(high<off)|(high-off<len)){return 0-1;}
if((kind&255)==7){width=(kind>>8)&127;shift=(kind>>15)&63;
if((kind>>21!=0)|((len!=1)&(len!=2)&(len!=8))|(width==0)|(len*8<width+shift)){return 0-1;}if((off&(len-1))!=0){return 0-1;}
if(off<prior){if((off!=oldoff)|(len!=oldlen)|((oldkind&255)!=7)|(shift<((oldkind>>15)&63)+((oldkind>>8)&127))){return 0-1;}}}
else{if(((kind&255)>2)|(off<prior)|(((kind&255)<2)&(kind>1))){return 0-1;}if((kind==1)&((len!=16)|((off&15)!=0))){return 0-1;}}
prior=off+len;oldoff=off;oldlen=len;oldkind=kind;i=i+1;
if((kind&255)==2){active=kind>>8;members=0;
while((i<n)&(*(d+40+i*24)==3)){row=d+24+i*24;if((*row!=off)|(*(row+8)<=0)|(len<*(row+8))){return 0-1;}next=pssequence(d,i+1,off,off+*(row+8));if(next<=i){return 0-1;}i=next;members=members+1;}
if((members==0)|(members<=active)){return 0-1;}x=0-1;y=0-1;
while((i<n)&((*(d+40+i*24)&255)==6)){row=d+24+i*24;if((*row<0)|(*row>=*(row+8))|(members<=*(row+8))|(*(row+16)>>8<=0)|(len<(*(row+16)>>8))|(*row<x)|((*row==x)&(*(row+8)<=y))){return 0-1;}x=*row;y=*(row+8);i=i+1;}
if((n<=i)|(*(d+24+i*24)!=0)|(*(d+32+i*24)!=0)|(*(d+40+i*24)!=5)){return 0-1;}i=i+1;
}}
return i;
}
int psshape(int d,int bytes,int size){int n=0;if((bytes<25)|(*d!=142)|(*(d+8)!=size)){return 0;}n=*(d+16);if((n<=0)|((bytes-25)/24!=n)|(25+n*24!=bytes)|(rb(d+bytes-1)!=0)){return 0;}if(*(d+40+(n-1)*24)==4){return 0;}return pssequence(d,0,0,size)==n;}

int psrelend(int p){return p+48+alignup(*(p+40),8);}

int tfunsymbol(int b,int i){int p=tfuns(b);int j=0;while(j<i){p=p+tsize(p);j=j+1;}return p;}

int cmstart(int m){return pssites(m)+pscount(m,1)*16;}
int cmbytes(int m){return pmeta(m)+*(modbase(m)+64)-cmstart(m);}
int tmpromoted(int r){
if(*(r+8)!=0){return 1;}
return (*r==1)|((10<=*r)&(*r<=14));}
int cmvalid(int m,int q){
int lanes=0;int spill=0;
int sig=0;int fixed=0;int arg=0;int param=0;
int b=modbase(m);int end=pmeta(m)+*(b+64);int total=0;int entries=0;int sites=0;int types=0;int i=0;int j=0;int pc=0;int symbol=0;int prior=0;int count=0;int op=0;int typed=0;
if(q==end){return 1;}
if(tbase(b)==b+*(b+24)){return 0;}
if((end-q<72)|(*q!=144)|(*(q+8)!=1)|(*(q+16)!=end-q)|(*(q+24)!=1)){return 0;}
q=q+32;if((*q!=0)|(*(q+8)!=*(b+40))){return 0;}entries=*(q+16);sites=*(q+24);types=*(q+32);q=q+40;
if((entries!=*(pmeta(m)+24))|(sites<0)|(types<40)|((end-q)/16<entries)){return 0;}
prior=q;while(i<entries){if((tgwork()==0)|(end-q<16)){return 0;}pc=*q;symbol=*(q+8);
if((symbol<0)|(*(b+88)<=symbol)){return 0;}int sym=symbase(m,symbol);
if((*(sym+80)!=1)|(*(sym+72)==2)|(*(sym+96)!=pc)){return 0;}
j=0;while(j<i){if(*(prior+j*16)==pc){return 0;}j=j+1;}q=q+16;i=i+1;}
prior=q;i=0;while(i<sites){if((tgwork()==0)|(end-q<128)){return 0;}pc=*q;op=*(q+8);count=*(q+112);
if((pc<0)|((pc&3)!=0)|(*(b+40)-4<pc)|(count<0)|((end-q-128)/96<count)){return 0;}
sig=trefresolve(b,q+16);if(sig==0){return 0;}
typed=ankaload32(b+112+pc)>>26;
if(op==0){if((typed!=50)&(typed!=49)){return 0;}
if((*(q+16)!=4)|(*(q+24)!=1)){return 0;}
if(*(sig+104)!=5){return 0;}
fixed=*(sig+88)-1;
if((count<fixed)|((*(sig+96)==0)&(fixed!=count))){return 0;}}
else{if(op==1){if((typed!=53)|(count!=0)|(*(q+120)!=0-1)|(tmpromoted(q+16)==0)){return 0;}}
else{if((op!=2)&(op!=3)){return 0;}
int scan=prior;while(scan<q){if((tgwork()==0)|(*scan==pc)){return 0;}scan=scan+128+*(scan+112)*96;}
if((count!=0)|(*(q+120)!=0-1)|(*(q+16)!=1)){return 0;}
j=1;while(j<12){if(*(q+16+j*8)!=0){return 0;}j=j+1;}
if(op==2){if(ankaload32(b+112+pc)!=((42<<26)|(4<<22)|(2<<18))){return 0;}}
else{if(ankaload32(b+112+pc)!=((43<<26)|(1<<22)|(2<<18))){return 0;}}
}}
lanes=0;spill=0;
j=0;while(j<count){
arg=q+128+j*96;
if((tgwork()==0)|(trefresolve(b,arg)==0)){return 0;}
if(j<fixed){
param=sig+112+(j+1)*176+64;
if((*arg==4)&(*(arg+8)==0)){if(teq(arg+16,param+16,64)==0){return 0;}}
if((*arg!=*param)|(*(arg+8)!=*(param+8))|(*(arg+80)!=*(param+80))|(*(arg+88)!=*(param+88))){return 0;}
}else{if(tmpromoted(arg)==0){return 0;}}
if(spill==0){
    if((*(arg+8)!=0)|(*arg==4)){lanes=lanes+(lanes&1)+2;}
    else{lanes=lanes+1+(*arg==19);}
    if((j>=fixed)|(8<lanes)){spill=1;}
}
j=j+1;}
if(op==0){
    if(spill==0){if(*(q+120)!=0-1){return 0;}}
    else{if(*(q+120)<0){return 0;}}
}
q=q+128+count*96;i=i+1;}
if((end-q!=types)|(types!=*(tbase(b)+16))){return 0;}
i=0;while(i<types){if((tgwork()==0)|(*(q+i)!=*(tbase(b)+i))){return 0;}i=i+8;}return 1;}
int cmmerge(int dest){int start=dest;int m=0;int q=0;int size=0;int j=0;int n=0;
*dest=144;*(dest+8)=1;*(dest+16)=0;*(dest+24)=0;dest=dest+32;
while(m<*(131000+72)){q=cmstart(m);size=cmbytes(m);if(size!=0){n=n+1;j=32;
while(j<size){*(dest+j-32)=*(q+j);j=j+8;}*dest=codebase(m);dest=dest+size-32;}m=m+1;}
*(start+16)=dest-start;*(start+24)=n;return 1;}

int psfunresolve(int m,int si){int sym=symbase(m,si);int tm=m;
if(*(sym+80)!=1){return 0-1;}if(*(sym+72)==2){if(findexp(sym,0)!=1){return 0-1;}tm=findexp(sym,1);sym=symbase(tm,findexp(sym,2));}
return codebase(tm)+*(sym+96);}

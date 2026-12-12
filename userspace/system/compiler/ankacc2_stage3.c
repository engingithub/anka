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
if((b<=0)|((b&4095)!=0)|(((256<<16)-128)<b)){*49176=29;return 0;}
cap=*(b+16);f=*(b+24);x=*(b+32);
if((*b!=((12594<<16)|21570))|((*(b+8)!=1)&(*(b+8)!=2))|(cap<=0)|((16<<16)<cap)|((cap&4095)!=0)){*49176=29;return 0;}
if((f<=0)|(4096<f)|(x<=0)|(4096<x)|((256<<16)-b<cap)){*49176=29;return 0;}
ft=b+128;xt=ft+f*80;frames=xt+x*32;used=128+f*144+x*32;
if(*(b+8)==2){
i=104;while(i<128){if((*(b+i)<=0)|(4096<*(b+i))){*49176=29;return 0;}i=i+8;}
used=used+*(b+104)*48+*(b+112)*40+*(b+120)*40;
if((*(b+64)<=0)|(((1<<51)-16)<*(b+64))|(*(b+72)<=0)|(131056<*(b+72))|((*(b+72)&15)!=0)|(*(b+80)<=0)|(4095<*(b+80))|(*(b+88)<=0)|(2729<*(b+88))|(*(b+96)<=0)|(4096<*(b+96))){*49176=29;return 0;}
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
int q13(){
int c=*49152;
if(q0(c)==48){
if(c+1<*49160){
int n=q0(c+1);
if((n==120)|(n==88)){
return q12();}
}
}
return q11();}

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
if(65534<at){q3(30);return 0;}
c=qlpeek();
}
qlget();
if(quote==39){return at;}
q4();if(qlpeek()!=34){return at;}
}
return 0;
}
int qlliteral(int quote){
int start=*49152;int end=0;int count=qlscan(0,quote);int rec=0;int size=0;int i=0;
if(*49176!=0){return 0;}
end=*49152;
if(quote==39){
if(count!=1){q3(30);return 0;}

rec=73728+*68456-8;if(rec<73728+*49224+8){q3(8);return 0;}
*rec=0;*49152=start;qlscan(rec,quote);*49152=end;
*49192=*rec&255;*49184=4;return 0;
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
if((n==34)|(n==39)){return qlliteral(n);}
if(q5(n)==1){return q8();}
if((48<=n)&(n<=57)){return q13();}
int j=0;
if(n==40){j=5;}
if(n==41){j=6;}
if(n==123){j=7;}
if(n==125){j=8;}
if(n==59){j=9;}
if(n==44){j=10;}
if(n==46){j=40;}
if(n==42){j=11;}
if((n==47)|(n==37)){q2();if(q1()==61){q3(4);*49184=0;return 0;}
*49184=51+(n==37);return 0;}
if(n==38){
q2();j=12;if(q1()==38){q2();j=44;}
*49184=j;return 0;}
if(n==91){j=13;}
if(n==93){j=14;}
if(n==43){j=21;}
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
q3(1);*49184=0;return 0;}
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

int q17(int d){

if(((1<<28)<d)&(d<((1<<28)+65536))){return d+65536;}
return 65536+d;}
int q18(int d){
if(((1<<28)<d)&(d<((1<<28)+65536))){return 0;}

if(65536<=d){
return 1;}
return 0;}
int q19(int d){

if((((1<<28)+65536)<d)&(d<((1<<28)+(2<<16)))){return d-65536;}
return d-65536;}
int q20(int g,int m){
int e=0;
int c=0;
int a=0;

e=*49264;
c=0;
a=0;
while(c<e){
a=54632+c*24;
if(q15(g,m,*a,*(a+8))==1){
return*(a+16);}
c=c+1;}
return 0;}
int q21(int g,int m,int d){
int e=0;
int a=0;

if(q20(g,m)!=0){
q3(10);
return 0;}
e=*49264;
if(32<=e){
q3(8);
return 0;}
a=54632+e*24;
*a=g;
*(a+8)=m;
*(a+16)=d;
*49264=e+1;
return 0;}
int q22(int g,int m){
int e=0;
int c=0;
int a=0;

e=*49272;
c=0;
a=0;
while(c<e){
a=qsdir(16)+c*48;
if(q15(g,m,*a,*(a+8))==1){
return c;}
c=c+1;}
return 0-1;}
int q23(int g,int m){
int bs=0;
int e=0;
int a=0;

bs=q22(g,m);
if(0<=bs){
return bs;}
e=*49272;
if(qsdir(17)<=e){
q3(8);
return 0-1;}
a=qsdir(16)+e*48;
*a=g;
*(a+8)=m;
*(a+16)=*49280;
*(a+24)=0;
*(a+32)=0;
*(a+40)=1;
*49272=e+1;
return e;}
int q24(int d){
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
int q26(){
int d=0;
int j=0;
int i=0;
int et=0;
d=0;
j=0;
i=0;
et=0;
d=0;
j=*(49184);
if((j==1)){
d=1;
q14();
}
if((j==19)){
d=2;
q14();
}
if((j==18)){
d=3;
q14();
}
if((j==15)){
q14();
if((*(49184)!=3)){
q3(10);
return 0;
}
i=q22(*(49200),*(49208));
if((i<0)&(0<=*(49360))){i=q23(*(49200),*(49208));}
if((i<0)){
q3(10);
return 0;
}
d=(100+i);
q14();
}
if((j==17)){
q14();
if((*(49184)!=3)){
q3(10);
return 0;
}
et=q20(*(49200),*(49208));
if((et!=(0-1))){
q3(10);
return 0;
}
d=1;
q14();
}
if(((j==3)&(d==0))){
d=q20(*(49200),*(49208));
if((d<=0)){
q3(10);
return 0;
}
q14();
}
if((d==0)){
q3(10);
return 0;
}
while(((*(49184)==11)&(*(49176)==0))){
if((65535<<16)<=d){q3(16);return 0;}
d=(65536+d);
q14();
}
return d;
}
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

if(4096<=e){array=4096;e=e-4096;}
i=*49360;
sb=qsdir(16)+i*48;
f=*(sb+24);
az=*(sb+16);
c=0;
a=0;
while(c<f){
a=qsdir(20)+(az+c)*40;
if(q15(g,m,*a,*(a+8))==1){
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
s=q16(*(sb+32),al);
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
*(sb+32)=s+sz*e;
if(*(sb+40)<al){
*(sb+40)=al;}
return 0;}
int q28(int g,int m){
int i=0;
int sb=0;
int d=0;
int ns=0;
int nl=0;
int e=0;
i=0;
sb=0;
d=0;
ns=0;
nl=0;
e=0;
i=q23(g,m);
if((i<0)){
return 0;
}
sb=(qsdir(16)+(i*48));
if((*(49184)==9)){q14();return 0;}
if((0<*((sb+24)))){
q3(10);
return 0;
}
if((*(49184)!=7)){
q3(10);
return 0;
}
*(49360)=i;
*((sb+16))=*(49280);
q14();
while((((*(49184)!=8)&(*(49176)==0))&(*(49176)==0))){
d=q26();
if((*(49184)!=3)){
q3(10);
return 0;
}
ns=*(49200);
nl=*(49208);
q14();
e=1;
if((*(49184)==13)){
q14();
if((*(49184)!=4)){
q3(10);
return 0;
}
e=*(49192);
q14();
if((*(49184)!=14)){
q3(10);
return 0;
}
q14();e=e+4096;
}
if((*(49184)!=9)){
q3(10);
return 0;
}
q14();
q27(ns,nl,d,e);
}
if((*(49184)!=8)){
q3(10);
return 0;
}
q14();
if((*(49184)!=9)){
q3(10);
return 0;
}
q14();
if(*((sb+24))==0){q3(13);return 0;}
*((sb+32))=q16(*((sb+32)),*((sb+40)));
e=1;ns=0;
while(ns<*((sb+24))){
d=*((qsdir(20)+((*((sb+16))+ns)*40)+16));
if((100<=d)&(d<4196)){
nl=((*((qsdir(16)+(d-100)*48+40)))>>16)+1;
if(e<nl){e=nl;}}
ns=ns+1;}
if((qsglimit(0)<*((sb+32)))|(qsglimit(4)<e)){q3(13);return 0;}
*((sb+40))=*((sb+40))|(e<<16);
*(49360)=(0-1);
return 0;
}
int q29(int g,int m,int i){
int e=0;
int c=0;
int a=0;

e=*49312;
c=0;
a=0;
while(c<e){
a=58984+c*24;
if(q15(g,m,*a,*(a+8))==1){
q3(10);
return 0;}
c=c+1;}
if(64<=e){
q3(8);
return 0;}
a=58984+e*24;
*a=g;
*(a+8)=m;
*(a+16)=i;
*49312=e+1;
return 0;}
int q30(int g,int m){
int e=0;
int c=0;
int a=0;

e=*49312;
c=0;
a=0;
while(c<e){
a=58984+c*24;
if(q15(g,m,*a,*(a+8))==1){
return*(a+16);}
c=c+1;}
return 0-1;}
int q31(int g,int m){
int i=0;
int ns=0;
int nl=0;

q21(g,m,0-1);
if(*49184!=7){
q3(10);
return 0;}
q14();
i=0;
while((*49184!=8)&(*49176==0)){
if(*49184!=3){
q3(10);
return 0;}
ns=*49200;
nl=*49208;
q14();
if(*49184==20){
q14();
if(*49184!=4){
q3(10);
return 0;}
i=*49192;
q14();}
q29(ns,nl,i);
i=i+1;
if(*49184==10){
q14();}
}
if(*49184!=8){
q3(10);
return 0;}
q14();
if(*49184!=9){
q3(10);
return 0;}
q14();
return 0;}
int q32(int u,int bg,int ag,int bw){

return(u<<26)|(bg<<22)|(ag<<18)|((bw<<46)>>46);}
int q33(int u,int bg,int o,int am){

return(u<<26)|(bg<<22)|(o<<18)|(am<<14);}
int q34(int u){

return u<<26;}
int q35(int ao){
if(*49176!=0){return 0;}
int c=*49224;
if(*68456<c+8){
q3(8);
return 0;}
int an=ao|((63<<26)<<32);
*(73728+c)=an;
*49224=c+8;
return 0;}
int qpatch(int c,int ao){
int end=*49224;
if(*49176!=0){return 0;}
if((c<0)|((c&7)!=0)|(end<8)|(*68456<end)|(*68472<end)){q3(4);return 0;}
if(end-8<c){q3(4);return 0;}
*(73728+c)=ao;
return 1;
}
int q36(int c,int y){
int v=(y>>2)-(c>>2);
int ao=(50<<26)|((v<<42)>>42);
int an=ao|((63<<26)<<32);
qpatch(c,an);
return 0;}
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
if(4096<=n){q3(8);return 0;}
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

q35(q32(45,8,0,slot));
if(q18(d)==1){q35(q32(41,reg,8,0));}
else{q35(q33(43,reg,8,0)+(d!=2)*3);}
return 0;}
int q62(int reg,int d,int slot){

q35(q32(45,8,0,slot));
if(q18(d)==1){q35(q32(40,reg,8,0));}
else{q35(q33(42,reg,8,0)+(d!=2)*3);}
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
int q39(int a,int w,int k){
int c=0;

if(*(a+32)!=w){
return 0;}
if(*(a+40)!=k){
return 0;}
c=0;
while(c<k){
if(*(a+48+c*8)!=*(61800+c*8)){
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
*(a+16)=y;}
return fi;}
e=*49240;
if(*73232<=e){
q3(28);
return 0;}
a=(*73224)+e*80;
*a=g;
*(a+8)=m;
*(a+16)=y;
*(a+24)=aw;
*(a+32)=w;
*(a+40)=k;
c=0;
while(c<4){
*(a+48+c*8)=*(61800+c*8);
c=c+1;}
*49240=e+1;
return e;}
int q41(int c,int fi){
int e=0;
int c6=0;
int a=0;

if(*49424!=0){return 0;}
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
int q42(int bh,int ae){
if(bh==ae){return 1;}
if((bh==1)&(ae==2)){return 1;}
if((bh==2)&(ae==1)){return 1;}
if(*68480==2){
if((q18(bh)==1)&(q18(ae)==1)&((bh==65539)|(ae==65539))){return 1;}
if((q18(bh)==1)&(ae==1)&(*49368==1)){return 1;}}
return 0;}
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
if(4096<=e){array=1;e=e-4096;}
vc=*49288;
c=0;
a=0;
while(c<vc){
a=qsdir(8)+c*40;
if(q15(g,m,*a,*(a+8))==1){
q3(10);
return 0;}
c=c+1;}
if(qsdir(9)<=vc){
q3(8);
return 0;}
if((d==3)|(e<=0)){
q3(9);
return 0;}
if(qsglimit(2)<e){
q3(13);
return 0;}
if(*68480==2){

slot=q60(d,e);
a=qsdir(8)+vc*40;
*a=g;*(a+8)=m;*(a+16)=d;*(a+24)=slot;*(a+32)=e+array*4096;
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
*(a+32)=e+array*4096;
*49288=vc+1;
return 0-aj;}
int q44(int g,int m){
int vc=0;
int c=0;
int a=0;

vc=*49288;
c=0;
a=0;
while(c<vc){
a=qsdir(8)+c*40;
if(q15(g,m,*a,*(a+8))==1){
return c;}
c=c+1;}
return 0-1;}
int q45(int vi){
int a=qsdir(8)+vi*40;
int d=*(a+16);
int e=*(a+32);
int slot=*(a+24);
if(*68480==2){q35(q32(45,4,0,slot));}
else{q35(q32(16,4,13,slot));}
if((d==2)&(4096<=e)){return ((1<<28)+(e&4095))|(1<<33);}
if(1<e){return q17(d)|((e&4095)<<34);}
return d|(1<<33);
}
int q46(int s,int d){

if(*68480==2){return q61(4,d,s);}
q35(q32(33+(d==2)*4,4,13,s));
return 0;}
int qbooltruth(int d){
if(*49176!=0){return 0;}
if((d!=1)&(d!=2)&(q18(d)==0)){q3(9);return 0;}
if((*68480==2)&(q18(d)==1)){
q35(q33(4,12,4,5));q35(q32(21,0,12,0));
}else{q35(q32(21,0,4,0));}
q35(q32(22,4,0,0));
q35((48<<26)|4);
q35(q32(22,4,0,1));
if(*49176!=0){return 0;}
return 1;
}
int qboolpatch(int c,int cond,int target){
int end=*49224;
int v=0;
if(*49176!=0){return 0;}
if((end<8)|((256<<16)<end)|(c<0)|((c&7)!=0)|((cond!=0)&(cond!=1))){q3(4);return 0;}
if((end-8<c)|(target<c+8)|(end<target)|((target&7)!=0)){q3(4);return 0;}
v=(target-c)>>2;
if(((1<<19)-1)<v){q3(4);return 0;}
return qpatch(c,((48<<26)|(cond<<22)|v)|((63<<26)<<32));
}
int qvalue(int packed){
int d=packed&((1<<32)-1);
if(((1<<28)<d)&(d<((1<<28)+65536))){return q17(2);}
if(*49176!=0){return 0;}
if((packed>>34)!=0){return d;}
if((packed>>33)==0){return d;}
if((100<=d)&(d<4196)){return d;}
if((d!=1)&(d!=2)&(q18(d)==0)){q3(9);return 0;}
if(*68480==2){
if(q18(d)==1){q35(q32(40,4,4,0));}
else{q35(q33(42,4,4,0)+(d!=2)*3);}
}else{q35(q32(32+(d==2)*4,4,4,0));}
return d;
}

int qfptr(int at,int mode){
int slot=0;int type=q17(3-mode);
if(mode==0){if((q18(at)==0)&((at!=1)|(*49368!=1))){q3(9);return 0;}}
else{if((at!=q17(2))&((at!=1)|(*49368!=1))){q3(9);return 0;}}
if(at==1){q35(q32(22,5,0,0));}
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
if(*49424!=0){return (1<<28)+*(rec+8);}
if(*68480!=2){q3(9);return 0;}
q35(q32(22,0,0,29));*(rec+16)=*49224-112;*49416=*49416+1;
q35(q34(57));q35(q33(38,4,0,0));
return (1<<28)+*(rec+8);
}
int qsgscale(int size){
q35(q33(10,10,12,0));q37(size);q35(q33(11,12,10,4));
q35(q33(12,0,12,4));q35(q33(9,0,0,10));q35((48<<26)|6);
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
if((d<65636)|(69732<=d)){q3(9);return 0;}
d=d-65536;
}
if((d<100)|(4196<=d)){q3(9);return 0;}
if((token==40)&((packed>>33)!=1)){q3(9);return 0;}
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
d=*((found+16));offset=*((found+24));array=*((found+32));
width=q24(d)*(array&4095);
if((width<=0)|(offset<0)|(size<offset)|(size-offset<width)){q3(9);return 0;}
qsgview(offset,width);
q14();
if(1<array){
if((65535<<16)<=d){q3(16);return 0;}
if(d==2){d=(1<<28)+(array&4095);packed=d|(1<<33);}
else{d=d+65536;packed=d|((array&4095)<<34);}
}else{packed=d|(1<<33);}
}
return packed;
}
int qsgfield(int d,int index){
int rec=qsdir(16)+(d-100)*48;
if((d<100)|(4196<=d)|(index<0)|(*(rec+24)<=index)|(q24(d)==0)){q3(9);return 0;}
return qsdir(20)+(*(rec+16)+index)*40;
}
int qsgfind(int d,int name){
int i=0;int rec=0;int count=0;
if((d<100)|(4196<=d)){q3(9);return 0;}
count=*(qsdir(16)+(d-100)*48+24);
while((i<count)&(*49176==0)){
rec=qsgfield(d,i);
if(q15(name>>8,name&255,*rec,*(rec+8))==1){return i;}
i=i+1;
}
q3(9);return 0;
}
int qsgshape(int packed,int offset,int rec){
int d=packed&((1<<32)-1);int e=(packed>>32)&4095;
int i=0;int j=0;int n=0;int field=0;int size=q24(d);int at=0;
*49448=*49448+1;
if((qsglimit(4)<*49448)|(size<=0)|(e<=0)|(qsglimit(2)<e)){q3(13);return 0;}
if((100<=d)&(d<4196)){
n=*(qsdir(16)+(d-100)*48+24);
while((i<e)&(*49176==0)){
j=0;while((j<n)&(*49176==0)){
field=qsgfield(d,j);
qsgshape(*(field+16)|((*(field+32))<<32),offset+i*size+*(field+24),rec);j=j+1;
}i=i+1;}
}else{
n=1;if(65536<=d){n=e;}
while((i<n)&(*49176==0)){
if(qsglimit(3)<=*49432){q3(13);return 0;}
if(rec!=0){
at=rec+24+*49432*24;*at=offset+i*size;
*(at+8)=size*e;if(65536<=d){*(at+8)=16;}
*(at+16)=65536<=d;
}
*49432=*49432+1;i=i+1;
}
}
*49448=*49448-1;return 0;
}
int qsgdesc(int d,int e){
int count=0;int length=0;int size=0;int rec=0;int i=0;
*49432=0;*49448=0;qsgshape(d|(e<<32),0,0);count=*49432;
if(*49176!=0){return 0;}
length=25+count*24;size=32+q16(length,8);
if((65535<length)|(*68456-*49224<size+8)){q3(8);return 0;}
*68456=*68456-size;rec=qsdir(32)+*68456;
while(i<size){*(rec+i)=0;i=i+8;}
*rec=*49400;*(rec+8)=length;*(rec+16)=0-1;*49400=rec;
*49432=0;*49448=0;qsgshape(d|(e<<32),0,rec+32);
*(rec+32)=135;*(rec+40)=q24(d)*(e&4095);*(rec+48)=count;
return rec;
}
int qsgcopy(int slot,int packed,int source){
int d=packed&((1<<32)-1);int e=packed>>32;int rec=qsgdesc(d,e);
if(*49176!=0){return 0;}
qlemit(rec);q35(q33(38,6,4,0));q62(2,q17(3),slot);
if(source<0){q35(q32(22,4,0,0));q35(q32(22,5,0,0));}
else{q62(4,q17(3),source);}
q35(q32(22,1,0,2+(0<=source)));q35(q32(22,0,0,33));q35(q34(57));return 0;
}
int q47(int bu){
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
if(j==56){o=qlemit(*49408);ref=1;q14();}
else{if(j==23){
t0=0;dt=0;i=1;cp=*49224;ap=*49416;c6=0;sz=0;
*49424=*49424+1;
q14();if(*49184==5){t0=1;q14();}
if((*49184==1)|(*49184==19)|(*49184==18)|(*49184==15)|((*49184==3)&(0<q20(*49200,*49208)))){
dt=q26();
if(*49184==13){q14();if(*49184!=4){q3(4);return 0;}i=*49192;q14();
if(*49184!=14){q3(4);return 0;}q14();if((i<=0)|(qsglimit(2)<i)){q3(9);return 0;}}
}else{
if(t0==1){dt=q47(257);}else{dt=q47(266);}
if((dt>>34)!=0){i=dt>>34;dt=q19(dt&((1<<32)-1));}else{dt=dt&((1<<32)-1);}
}
if(t0==1){if(*49184!=6){q3(4);return 0;}q14();}
sz=q24(dt);if((sz==0)|(*49176!=0)){q3(9);return 0;}
*49224=cp;*49416=ap;c6=*49400;
while(c6!=0){if(cp-112<=*(c6+16)){*(c6+16)=0-1;}c6=*c6;}
*49424=*49424-1;q37(sz*i);o=1;
}
else{
if((53<=j)&(j<=55)){
if(*68480!=2){q3(9);return 0;}
q14();if(*49184!=5){q3(4);return 0;}q14();
at=q47(1);t0=qfptr(at,0);
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
if(j==54){t1=qfptr(at,0);}else{
if((at!=1)&(at!=2)){q3(9);return 0;}t1=q60(1,1);q61(4,1,t1);}
if(j!=55){
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
if((at!=1)&(at!=2)){q3(9);return 0;}t2=q60(1,1);q61(4,1,t2);
}
if(j==54){
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
if((at!=1)&(at!=2)){q3(9);return 0;}t3=q60(1,1);q61(4,1,t3);
}
if(*49184!=6){q3(12);return 0;}q14();
q62(2,q17(3),t0);
if(j==54){q62(4,q17(3),t1);q62(1,1,t2);q62(6,1,t3);}
else{q62(1,1,t1);if(j==53){q62(4,1,t2);}}
q35(q32(22,0,0,j-23));q35(q34(57));
if(j==55){q35(q33(38,4,0,0));o=q17(2);}
else{q35(q33(10,4,0,0));o=1;}
}else{
if(j==22){
q14();dt=q47(10);
if(*49176!=0){return 0;}
if((dt!=1)&(dt!=2)){q3(9);return 0;}
nz=*49368;
q35(q32(22,5,0,0));q35(q33(2,4,5,4));o=1;
}else{
if((j==48)|(j==49)){
if(*68480!=2){q3(9);return 0;}
q14();if(*49184!=5){q3(4);return 0;}
q14();at=q47(1);if((at!=1)&(at!=2)){q3(9);return 0;}
t0=q60(1,1);q61(4,1,t0);
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
t1=qfptr(at,0);
if(j==49){
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
t2=qfptr(at,1);
if(*49184!=10){q3(12);return 0;}q14();at=q47(1);
if((at!=1)&(at!=2)){q3(9);return 0;}
t3=q60(1,1);q61(4,1,t3);
}
if(*49184!=6){q3(12);return 0;}q14();
q62(1,1,t0);q62(2,q17(3),t1);
o=qfemit(j,t2,t3);
}else{
if((j==37)|(j==38)){
if(*68480!=2){q3(9);return 0;}
q14();if(*49184!=5){q3(4);return 0;}
q14();at=q47(1);
if(j==37){
if((at!=1)&(at!=2)){q3(9);return 0;}
q35(q33(10,1,4,0));q35(q32(22,2,0,0));q35(q32(22,3,0,0));
}else{
if((q18(at)==0)&((at!=1)|(*49368!=1))){q3(9);return 0;}
q35(q33(38,2,4,0));q35(q32(22,1,0,0));}
if(*49184!=6){q3(12);return 0;}
q14();q35(q32(22,0,0,21+(j==38)));q35(q32(22,4,0,0));q35(q32(22,5,0,0));q35(q34(57));
if(j==37){q35(q33(38,4,0,0));o=q17(3);}else{o=3;}
}else{
o=0;
ns=0;
nl=0;
vi=0;
d=0;
if(j==12){
q14();dt=q47(266);
if((dt>>33)!=1){q3(9);return 0;}
o=q17(dt&((1<<32)-1));}
else{
if(j==11){
q14();dt=q47(10);
if(q18(dt)==1){dt=q19(dt);}
else{if((dt!=1)|(*68480!=1)){q3(9);return 0;}dt=1;}
if((dt!=1)&(dt!=2)&(q18(dt)==0)&((dt<100)|(4196<=dt))&((dt<=(1<<28))|(((1<<28)+65536)<=dt))){q3(9);return 0;}
o=dt;ref=1;}
else{
if(j==4){
i=*49192;
q14();
q37(i);
if((*68480==2)&(i==0)){q35(q32(22,5,0,0));nz=1;}
o=1;}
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
if((j!=34)&(*68480!=2)){q3(9);return 0;}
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
if((at!=1)&(at!=2)){q3(9);return 0;}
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
if((at!=1)&(at!=2)){q3(9);return 0;}
if(*68480==2){t=q60(1,1);q61(4,1,t);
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
if(*68480==2){t=t0;if(ai==1){t=t1;}if(ai==2){t=t2;}if(ai==3){t=t3;}q62(ai,1,t);}
else{q35(q32(32,ai,15,(3-ai)*8));}
ai=ai+1;}
if(*68480!=2){q35(q32(16,15,15,32));}
q35(q34(57));
q35(q33(10,4,0,0));
o=1;}}}
else{
if(j==3){
ns=*49200;
nl=*49208;
q14();
if(*49184==5){
fi=q38(ns,nl);
if(fi<0){q3(7);return 0;}
c6=(*73224)+fi*80;
k=*(c6+40);
ap=0;
ai=0;
t0=0;t1=0;t2=0;t3=0;
q14();
while(ap<k){
at=q47(1);
if(q42(*(c6+48+ap*8),at)==0){q3(9);return 0;}
if((*68480==2)&(q18(*(c6+48+ap*8))==1)){at=*(c6+48+ap*8);}
if(*68480==2){
t=q60(at,1);q61(4,at,t);
if(ap==0){t0=t;}if(ap==1){t1=t;}if(ap==2){t2=t;}if(ap==3){t3=t;}
}
else{q35(q32(17,15,15,8));
q35(q32(33,4,15,0));}
ap=ap+1;
if(ap<k){
if(*49184!=10){q3(12);return 0;}
q14();}}
if(*49184!=6){q3(12);return 0;}
q14();
ap=0;
while(ap<k){
if(*68480==2){
t=t0;if(ap==1){t=t1;}if(ap==2){t=t2;}if(ap==3){t=t3;}
d=*(c6+48+ap*8);
if(q18(d)==1){ai=q16(ai,2);}
if(8<ai+1+q18(d)){q3(12);return 0;}
q62(ai,d,t);ai=ai+1+q18(d);
}else{q35(q32(32,ap,15,(k-1-ap)*8));}
ap=ap+1;}
if((*68480!=2)&(0<k)){q35(q32(16,15,15,k*8));}
cp=*49224;
q35(50<<26);
if(*(c6+24)==1){q36(cp,*(c6+16));}
else{q41(cp,fi);}
if((*68480==2)&(q18(*(c6+32))==1)){q35(q33(38,4,0,0));}else{q35(q33(10,4,0,0));}
o=*(c6+32);}
else{
vi=q44(ns,nl);
if(0<=vi){at=q45(vi);o=at&((1<<32)-1);ref=(at>>33)&1;arraycount=at>>34;}
else{
vi=q30(ns,nl);
if(0<=vi){q37(vi);o=1;}
else{q3(9);return 0;}}}}
else{
if(j==5){
q14();
at=q47(257);o=at&((1<<32)-1);nz=(at>>32)&1;ref=(at>>33)&1;arraycount=at>>34;
if(*49184!=6){q3(4);return 0;}
q14();}
else{q3(4);return 0;}}}}}}}
}
}
}
}
}
}
while(((*49184==13)|(*49184==39)|(*49184==40))&(*49176==0)){
if(*49184!=13){at=qsgmember(o|(ref<<33)|(arraycount<<34));o=at&((1<<32)-1);ref=(at>>33)&1;arraycount=at>>34;}else{
o=qvalue(o|(ref<<33)|(arraycount<<34));arraycount=0;
if(*49176!=0){return 0;}
if((o!=1)&(o!=2)&(q18(o)==0)){q3(9);return 0;}
if(*68480==2){s=q60(o,1);q61(4,o,s);}
else{q35(q32(17,15,15,8));q35(q32(33,4,15,0));}
q14();am=q47(1);
if(*49176!=0){return 0;}
if(*49184!=14){q3(4);return 0;}
if(q18(o)==1){
if((am!=1)&(am!=2)){q3(9);return 0;}dt=q19(o);
}else{
if(q18(am)==0){q3(9);return 0;}dt=q19(am);
}
sz=q24(dt);
if(sz<=0){q3(9);return 0;}
if(*68480==2){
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
while(*49176==0){
u=*49184;
z=0;
if(u==45){z=1;}
if(u==44){z=2;}
if(u==33){z=3;}
if(u==12){z=4;}
if((u==29)|(u==30)){z=5;}
if((u==27)|(u==28)|(u==46)|(u==47)){z=6;}
if((u==31)|(u==32)){z=7;}
if((u==21)|(u==22)){z=8;}
if((u==11)|(u==51)|(u==52)){z=9;}
if(z<(bu&255)){
*49368=nz;*49320=o;
if((bu&256)!=0){return o|(nz<<32)|(ref<<33)|(arraycount<<34);}
return qvalue(o|(ref<<33)|(arraycount<<34));}
o=qvalue(o|(ref<<33)|(arraycount<<34));arraycount=0;ref=0;
if((u==44)|(u==45)){
if(qbooltruth(o)==0){return 0;}
q35(q32(21,0,4,0));
cp=*49224;
q35((48<<26)|((u==45)<<22));
q14();
am=q47(z+1);
if(qbooltruth(am)==0){return 0;}
if(qboolpatch(cp,u==45,*49224)==0){return 0;}
o=1;nz=0;
}else{
s=0;
if(*68480==2){s=q60(o,1);q61(4,o,s);}
else{q35(q32(17,15,15,8));q35(q32(33,4,15,0));}
q14();
lz=nz;nz=0;handled=0;
am=q47(z+1);
if(*68480==2){
q62(6,o,s);
if(((u==29)|(u==30))&((q18(o)==1)|(q18(am)==1))){
if(q18(o)==0){if((o!=1)|(lz!=1)){q3(9);return 0;}q35(q32(22,7,0,0));}
if(q18(am)==0){if((am!=1)|(*49368!=1)){q3(9);return 0;}q35(q32(22,5,0,0));}
if((q18(o)==1)&(q18(am)==1)&(q42(o,am)==0)){q3(9);return 0;}
q35(q33(5,12,6,4));q35(q33(5,10,7,5));q35(q33(4,12,12,10));
q35(q32(21,0,12,0));q35(q32(22,4,0,0));
q35((48<<26)|((u==29)<<22)|4);q35(q32(22,4,0,1));
o=1;handled=1;
}else{
if(q18(o)==1){
if(((u!=21)&(u!=22))|((am!=1)&(am!=2))){q3(9);return 0;}
sz=q24(q19(o));
if(sz==0){q3(9);return 0;}
q35(q33(10,12,4,0));
if(u==22){
q37(1<<63);q35(q33(9,0,12,4));
q35((48<<26)|(1<<22)|6);
q35(q32(22,10,0,0));q35(q33(39,4,10,12));
q35(q32(22,4,0,0));q35(q33(2,12,4,12));}
qsgscale(sz);
}
else{if(q18(am)==1){
if((u!=21)|((o!=1)&(o!=2))){q3(9);return 0;}
sz=q24(q19(am));
if(sz==0){q3(9);return 0;}
q35(q33(10,12,6,0));q35(q33(38,6,4,0));qsgscale(sz);o=am;
}
else{
if(((o!=1)&(o!=2))|((am!=1)&(am!=2))){q3(9);return 0;}
q35(q33(10,5,6,0));
}}

}}
else{
q35(q32(32,5,15,0));q35(q32(16,15,15,8));
if(((o!=1)&(o!=2))|((am!=1)&(am!=2))){q3(9);return 0;}
}
if((q18(o)==0)&(handled==0)){
if(u==11){q35(q33(11,4,5,4));}
if(u==51){q35(q33(12,4,5,4));}
if(u==52){q35(q33(13,4,5,4));}
if(u==21){q35(q33(1,4,5,4));}
if(u==22){q35(q33(2,4,5,4));}
if(u==31){q35(q33(6,4,5,4));}
if(u==32){q35(q33(7,4,5,4));}
if(u==12){q35(q33(3,4,5,4));}
if(u==33){q35(q33(4,4,5,4));}
if((u==27)|(u==28)|(u==29)|(u==30)|(u==46)|(u==47)){
q35(q33(9,0,5,4));
q35(q32(22,4,0,0));
ax=0;
if(u==27){ax=3;}
if(u==28){ax=5;}
if(u==29){ax=1;}
if(u==30){ax=0;}
if(u==46){ax=4;}
if(u==47){ax=2;}
q35((48<<26)|(ax<<22)|4);
q35(q32(22,4,0,1));}
o=1;}
}
}
*49368=nz;*49320=o;
return o;}
int qsgassign(int destination,int d){
int source=0;int type=q47(1);
if((type!=d)|(*49176!=0)){q3(9);return 0;}
source=q60(q17(3),1);q61(4,q17(3),source);
return qsgcopy(destination,d|(1<<32),source);
}
int qsgput(int slot,int d,int offset){
int temp=q60(d,1);
q61(4,d,temp);q37(offset);q35(q33(10,12,4,0));q35(q32(45,6,0,slot));
q35(q33(39,6,6,12));q62(4,d,temp);
if(65536<=d){q35(q32(41,4,6,0));}
else{q35(q33(43,4,6,0)+(d!=2)*3);}
return 0;
}
int qsginit(int slot,int packed,int offset){
int d=packed&((1<<32)-1);int e=packed>>32;int index=0;int count=0;int field=0;
int cd=0;int ce=0;int at=0;int type=0;int temp=0;int brace=0;int i=0;int rec=0;int byte=0;
*49440=*49440+1;if(qsglimit(4)<*49440){q3(13);return 0;}
if((d==2)&(4096<=e)&(*49184==56)){
rec=*49408;count=*(rec+8);
if((e&4095)<count-1){q3(9);return 0;}
i=0;while((i<count)&(i<(e&4095))&(*49176==0)){
byte=((*(rec+32+(i&(0-8))))>>((i&7)*8))&255;q37(byte);qsgput(slot,2,offset+i);i=i+1;}
q14();*49440=*49440-1;return 0;
}
if((e==1)&((d<100)|(4196<=d))){
brace=*49184==7;if(brace==1){q14();}
type=q47(1);if(q42(d,type)==0){q3(9);return 0;}
qsgput(slot,d,offset);
if(brace==1){if(*49184==10){q14();}if(*49184!=8){q3(10);return 0;}q14();}
*49440=*49440-1;return 0;
}
if((e==1)&(*49184!=7)){
q35(q32(45,4,0,slot));qsgview(offset,q24(d));temp=q60(q17(3),1);q61(4,q17(3),temp);
qsgassign(temp,d);*49440=*49440-1;return 0;
}
if(*49184!=7){q3(10);return 0;}q14();
count=e&4095;if(e==1){count=*(qsdir(16)+(d-100)*48+24);}
while((*49184!=8)&(*49176==0)){
cd=d;ce=e;at=offset;
if((*49184==40)|(*49184==13)){
i=0;
while(((*49184==40)|(*49184==13))&(*49176==0)){
if(*49184==40){
if(ce!=1){q3(9);return 0;}q14();if(*49184!=3){q3(10);return 0;}
temp=qsgfind(cd,((*49200)<<8)|*49208);field=qsgfield(cd,temp);
if(i==0){index=temp;}
at=at+*(field+24);cd=*(field+16);ce=*(field+32);q14();
}else{
if(ce<4096){q3(9);return 0;}q14();if(*49184!=4){q3(10);return 0;}
temp=*49192;if((temp<0)|((ce&4095)<=temp)){q3(13);return 0;}
if(i==0){index=temp;}at=at+temp*q24(cd);ce=1;q14();
if(*49184!=14){q3(10);return 0;}q14();
}i=i+1;
}
if(*49184!=20){q3(10);return 0;}q14();
}else{
if(count<=index){q3(13);return 0;}
if(e==1){field=qsgfield(d,index);cd=*(field+16);ce=*(field+32);at=at+*(field+24);}
else{ce=1;at=at+index*q24(d);}
}
qsginit(slot,cd|(ce<<32),at);index=index+1;
if(*49184!=10){if(*49184!=8){q3(10);return 0;}}else{q14();}
}
if(*49184!=8){q3(10);return 0;}q14();*49440=*49440-1;return 0;
}
int qsgdecl(int slot,int d,int e){
int temp=0;int size=q24(d)*(e&4095);
if(*68480!=2){q3(9);return 0;}
q35(q32(45,2,0,slot));q37(size);q35(q32(22,6,0,0));q35(q32(22,1,0,0));q35(q32(22,0,0,33));q35(q34(57));
if(*49184==20){
q14();q35(q32(45,4,0,slot));temp=q60(q17(3),1);q61(4,q17(3),temp);
if((*49184==7)|((d==2)&(4096<=e)&(*49184==56))){
qsgcopy(temp,d|(e<<32),0-1);*49440=0;qsginit(slot,d|(e<<32),0);
}else{if(e!=1){q3(9);return 0;}qsgassign(temp,d);}
}
if(*49184!=9){q3(10);return 0;}q14();return 0;
}
int qsglocaltype(int ns,int nl){int vi=q44(ns,nl);if(vi<0){return 0;}return *(qsdir(8)+vi*40+16);}
int q48(){
int k=0;
int d=0;
int ns=0;
int nl=0;

k=0;
if(*49184==6){
return 0;}
if(*49184==18){q4();if(q1()==41){q14();return 0;}}
while((*49184!=6)&(*49176==0)){
if(4<=k){
q3(12);
return k;}
d=q26();
if((d==3)|((100<=d)&(d<4196))){
q3(12);
return k;}
ns=0;
nl=0;
if(*49184==3){
ns=*49200;
nl=*49208;
q14();}
if(*49184==13){
q14();
if(*49184!=14){
q3(12);
return k;}
q14();
d=q17(d);}
*(61800+k*8)=d;
*(61832+k*8)=ns;
*(61864+k*8)=nl;
k=k+1;
if(*49184==10){
q14();}
else{
if(*49184!=6){
q3(12);
return k;}
}
}
return k;}
int q49(int bv){

if(*68480==2){q35(q34(46));q35(q34(56));return 0;}
q35(q32(32,14,13,8));
q35(q32(32,5,13,0));
q35(q32(16,15,13,16));
q35(q33(10,13,5,0));
q35(q34(56));
return 0;}
int qlinit(int slot,int rec,int count){
int i=0;int byte=0;
if((*68480!=2)|(*(rec+8)-1>count)){q3(9);return 0;}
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
if(*49184!=56){q3(9);return 0;}rec=*49408;count=e-4096;
if(count==0){count=*(rec+8);}if((count<=0)|(qsglimit(2)<count)){q3(13);return 0;}
slot=q43(name>>8,name&255,2,count+4096);qlinit(slot,rec,count);q14();
if(*49184!=9){q3(10);return 0;}q14();return 0;
}
int q50(){
int j=0;
int ay=0;
int bj=0;
int d=0;
int ns=0;
int nl=0;
int e=0;
int s=0;
int ae=0;
int ct=0;
int bp=0;
int tr=0;
int jp=0;
int q=0;
int v=0;
int lp=0;
int xp=0;
int cp=0;
int bd=0;
int at=0;
int dt=0;
int fi=0;
int c6=0;
int k=0;
int ap=0;
int vi=0;
int vb=0;
int vt=0;

j=*49184;
if((j==37)|(j==38)){q47(1);if(*49184!=9){q3(10);return 0;}q14();return 0;}
ay=0;
bj=0;
d=0;
ns=0;
nl=0;
e=0;
s=0;
ae=0;
ct=0;
bp=0;
tr=0;
jp=0;
q=0;
v=0;
lp=0;
xp=0;
cp=0;
bd=0;
at=0;
dt=0;
fi=0;
c6=0;
k=0;
ap=0;
vi=0;
vb=0;
vt=0;
if(j==7){
if(*68480==2){*68520=*68520+1;}
q14();
while((*49184!=8)&(*49184!=0)&(*49176==0)){ay=ay|q50();}
if(*49184!=8){q3(4);return ay;}
q14();
if(*68480==2){*68520=*68520-1;}
return ay;}
if((j==1)|(j==19)|(j==15)|(j==17)|(j==18)){bj=1;}
if(j==3){if(0<q20(*49200,*49208)){bj=1;}}
if(bj==1){
if((*68480==2)&(0<*68520)){q3(9);return 0;}
d=q26();
if(*49184!=3){q3(10);return 0;}
ns=*49200;
nl=*49208;
q14();
e=1;
if(*49184==13){
q14();
e=0;
if(*49184==4){e=*49192;if(e<=0){q3(13);return 0;}q14();}
else{if(*49184!=14){q3(10);return 0;}}
if(*49184!=14){q3(10);return 0;}
q14();
e=e+4096;}
if((d==2)&(4096<=e)&((e==4096)|(*49184==20))){return qladecl((ns<<8)|nl,d,e);}
s=q43(ns,nl,d,e);
if(((100<=d)&(d<4196))|(4096<=e)){if(*68480==2){return qsgdecl(s,d,e);}}
if(*49184==20){
if(1<e){q3(9);return 0;}
q14();
ae=q47(1);
if(q42(d,ae)==0){q3(9);return 0;}
q46(s,d);}
if(*49184!=9){q3(10);return 0;}
q14();
return 0;}
if(j==2){
q14();
if(*49344==3){
if(*49184!=9){q3(9);return 0;}
q14();
q35(q32(22,0,0,0));}
else{
ae=q47(1);
if(q42(*49344,ae)==0){q3(9);return 0;}
if(*49184!=9){q3(4);return 0;}
q14();
if((*68480==2)&(q18(*49344)==1)){q35(q33(38,0,4,0));}else{q35(q33(10,0,4,0));}}
q49(0);
return 1;}
if(j==24){
q14();
if(*49184!=5){q3(4);return 0;}
q14();
ct=q47(1);
if((ct!=1)&(ct!=2)&((q18(ct)==0)|(*68480!=2))){q3(9);return 0;}
if(*49184!=6){q3(4);return 0;}
q14();
q35(q32(21,0,4,0));
bp=*49224;
q35(48<<26);
if(*68480==2){*68520=*68520+1;}
tr=q50();
if(*68480==2){*68520=*68520-1;}
if(*49184==25){
jp=*49224;
q35((48<<26)|(15<<22));
q=*49224;
v=(q-bp)>>2;
qpatch(bp,((48<<26)|((v<<42)>>42))|((63<<26)<<32));
q14();
if(*68480==2){*68520=*68520+1;}
d=q50();
if(*68480==2){*68520=*68520-1;}
q=*49224;
v=(q-jp)>>2;
qpatch(jp,((48<<26)|(15<<22)|((v<<42)>>42))|((63<<26)<<32));
return tr&d;}
q=*49224;
v=(q-bp)>>2;
qpatch(bp,((48<<26)|((v<<42)>>42))|((63<<26)<<32));
return 0;}
if(j==26){
q14();
if(*49184!=5){q3(4);return 0;}
q14();
lp=*49224;
ct=q47(1);
if((ct!=1)&(ct!=2)&((q18(ct)==0)|(*68480!=2))){q3(9);return 0;}
if(*49184!=6){q3(4);return 0;}
q14();
q35(q32(21,0,4,0));
xp=*49224;
q35(48<<26);
if(*68480==2){*68520=*68520+1;}
q50();
if(*68480==2){*68520=*68520-1;}
cp=*49224;
bd=(lp-cp)>>2;
q35((48<<26)|(15<<22)|((bd<<42)>>42));
q=*49224;
v=(q-xp)>>2;
qpatch(xp,((48<<26)|((v<<42)>>42))|((63<<26)<<32));
return 0;}
if(j==3){
ns=*49200;nl=*49208;q14();
if((*49184==20)&((qsglocaltype(ns,nl)<100)|(4196<=qsglocaltype(ns,nl)))){
vi=q44(ns,nl);if(vi<0){q3(9);return 0;}
vb=qsdir(8)+vi*40;vt=*(vb+16);s=*(vb+24);
if(1<*(vb+32)){q3(9);return 0;}
q14();ae=q47(1);if(q42(vt,ae)==0){q3(9);return 0;}
q46(s,vt);if(*49184!=9){q3(10);return 0;}q14();return 0;
}
*49152=ns;q14();
}
at=q47(257);
if(*49176!=0){return 0;}
if(*49184==9){qvalue(at);q14();return 0;}
if((*49184!=20)|((at>>33)!=1)){q3(10);return 0;}
dt=at&((1<<32)-1);
if((100<=dt)&(dt<4196)){xp=q60(q17(3),1);q61(4,q17(3),xp);q14();qsgassign(xp,dt);if(*49184!=9){q3(10);return 0;}q14();return 0;}
if((dt!=1)&(dt!=2)&(q18(dt)==0)){q3(9);return 0;}
at=q17(dt);
if(*68480==2){xp=q60(at,1);q61(4,at,xp);}
else{q35(q32(17,15,15,8));q35(q32(33,4,15,0));}
q14();ae=q47(1);
if(q42(dt,ae)==0){q3(9);return 0;}
if(*68480==2){q62(6,at,xp);if(q18(dt)==1){q35(q32(41,4,6,0));}else{q35(q33(43,4,6,0)+(dt!=2)*3);}}
else{q35(q32(32,5,15,0));q35(q32(16,15,15,8));q35(q32(33+(dt==2)*4,4,5,0));}
if(*49184!=9){q3(10);return 0;}
q14();return 0;
}
int q51(int c5,int bn){
int w=0;int bc=0;int end=*49224;
if(*49176!=0){return 0;}
if(*68480==2){return q16(bn,16);}
if((c5<0)|((c5&7)!=0)|(end<32)|(*68456<end)|(*68472<end)){q3(4);return 0;}
if(end-32<c5){q3(4);return 0;}
w=q16(bn+16,16);bc=(63<<26)<<32;
qpatch(c5,q32(17,15,15,w)|bc);
qpatch(c5+8,q32(33,14,15,w-8)|bc);
qpatch(c5+16,q32(33,13,15,w-16)|bc);
qpatch(c5+24,q32(16,13,15,w-16)|bc);
return w;}
int q52(int fi,int k){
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

c6=(*73224)+fi*80;
*49288=0;
*49296=0;
if(*68480==2){*68504=0;*68512=0;*68520=0;}
c=0;
while(c<k){
ns=*(61832+c*8);
nl=*(61864+c*8);
d=*(61800+c*8);
s=q43(ns,nl,d,1);
*(61900+c*8)=s;
c=c+1;}
c5=*49224;
if(*68480==2){q35(44<<26);}else{q35(q34(63));}
q35(q34(63));q35(q34(63));q35(q34(63));
c=0;
reg=0;
while(c<k){
if(*68480==2){d=*(61800+c*8);if(q18(d)==1){reg=q16(reg,2);}
if(8<reg+1+q18(d)){q3(12);return 0;}q61(reg,d,*(61900+c*8));reg=reg+1+q18(d);}
else{q35(q32(33,c,13,*(61900+c*8)));}c=c+1;}
ay=0;
while((*49184!=8)&(*49184!=0)&(*49176==0)){ay=ay|q50();}
if(*68480==2){record=(*73256)+fi*64;
*record=c5-112;*(record+8)=*49224-112;*(record+16)=q16(*49296+16,16);
*(record+24)=*68512;*(record+32)=*68504;}
else{q51(c5,*49296);}
if(*49184!=8){q3(4);return 0;}
q14();
if(ay==0){q3(4);return 0;}
return 0;}
int q53(int w,int ns,int nl){
int k=0;
int c=0;
int fi=0;

*49344=w;
if(((100<=w)&(w<4196))==1){
q3(12);
return 0;}
if(*49184!=5){
q3(10);
return 0;}
q14();
k=q48();
*49352=k;
if(*49184!=6){
q3(12);
return 0;}
q14();
if(*49184==9){
q40(ns,nl,0,0);
q14();
return 0;}
if(*49184!=7){
q3(10);
return 0;}
c=0;
while(c<k){
if(*(61832+c*8)==0){
q3(12);
return 0;}
c=c+1;}
fi=q40(ns,nl,1,*49224);
q14();
q52(fi,k);
return 0;}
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

if(*49184==16){
q14();
d=q26();
if(*49184!=3){
q3(10);
return 0;}
bx=*49200;
by=*49208;
q14();
if(*49184!=9){
q3(10);
return 0;}
q14();
q21(bx,by,d);
return 0;}
if(*49184==15){
cf=*49200;
q14();
if(*49184!=3){
q3(10);
return 0;}
bz=*49200;
ca=*49208;
q14();
if((*49184==7)|(*49184==9)){return q28(bz,ca);}
*49152=cf;q14();}
if(*49184==17){
q14();
if(*49184!=3){
q3(10);
return 0;}
cb=*49200;
cc=*49208;
q14();
if(*49184!=7){
q3(10);
return 0;}
return q31(cb,cc);}
w=q26();
if((*49184==37)|(*49184==38)){
builtin=*49184;
if((*68480!=2)|((builtin==37)&(w!=65539))|((builtin==38)&(w!=3))){q3(9);return 0;}
q14();if(*49184!=5){q3(10);return 0;}q14();d=q48();
if((d!=1)|((builtin==37)&(*61800!=1))|((builtin==38)&(*61800!=65539))|(*49184!=6)){q3(12);return 0;}
q14();if(*49184!=9){q3(10);return 0;}q14();return 0;}
if(*49184!=3){
q3(10);
return 0;}
cd=*49200;
cf=*49208;
q14();
if(*49184!=5){
q3(14);
return 0;}
return q53(w,cd,cf);}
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
int q57(int d){
int base=0;
base=d&65535;
if((base==1)|(base==2)|(base==3)){return 1;}
if((65536<=d)&(100<=base)&(base<4196)&((d>>16)<=63)){return 1;}
return 0;
}
int qsgwire(int d){int b=d&65535;if(100<=b){b=4;}return (d>>16)*1000+b;}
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
if(q57(*(c6+48+qi*8))==0){
q3(16);
return 0;}
qi=qi+1;}
q55(e);
q55(1);
if(e==1){
q55(1);
q55(*(c6+16)-112);}
else{
q55(0);
q55(0);}
q55(0);
q55(qsgwire(rt));
q55(*(c6+40));
p=0;
while(p<4){
if(p<*(c6+40)){
q55(qsgwire(*(c6+48+p*8)));}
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
int word=0;
int changed=0;
int trailer=0;
int typecount=0;
int fi=0;
int f=0;
int rec=0;
int t2=0;
int count=0;
f=*(49240);
typecount=0;changed=1;
fi=0;while(fi<f){rec=qsdir(0)+fi*80;
if(*(rec+24)!=0){tk=0;while(tk<=*(rec+40)){
tref=*(rec+32);if(0<tk){tref=*(rec+40+tk*8);}
tag=tref&65535;
if((100<=tag)&(tag<4196)){tr=qsdir(16)+(tag-100)*48;*(tr+40)=*(tr+40)|(1<<32);}
tk=tk+1;}}
fi=fi+1;}
while(changed!=0){changed=0;fi=0;
while(fi<*(49272)){rec=qsdir(16)+fi*48;
if((*(rec+40)&(1<<32))!=0){tk=0;
while(tk<*(rec+24)){
tr=qsdir(20)+(*(rec+16)+tk)*40;tag=*(tr+16)&65535;
if((100<=tag)&(tag<4196)){tr=qsdir(16)+(tag-100)*48;
if((*(tr+40)&(1<<32))==0){*(tr+40)=*(tr+40)|(1<<32);changed=1;}}
tk=tk+1;}}
fi=fi+1;}}
fi=0;while(fi<*(49272)){
if((*(qsdir(16)+fi*48+40)&(1<<32))!=0){typecount=typecount+1;}fi=fi+1;}
if(0<typecount){
trailer=*(49224);
q55((65|(78<<8)|(75<<16)|(65<<24)|(84<<32)|(89<<40)|(49<<48)));q55(1);q55(0);q55(typecount);q55(sc);
fi=0;while(fi<*(49272)){
rec=qsdir(16)+fi*48;
if((*(rec+40)&(1<<32))!=0){
name=*(rec);len=*(rec+8);
ti=0;while(ti<8){word=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){word=word|(q0(name+byte)<<(tj*8));}tj=tj+1;}
q55(word);ti=ti+1;}

count=*(rec+24);q55(0<count);q55(*(rec+32));
if(count==0){q55(0);}else{q55(*(rec+40)&65535);}
q55(count);if(count==0){q55(0);}else{q55(((*(rec+40))>>16)&65535);}q55(0);
tk=0;while(tk<count){t2=qsdir(20)+(*(rec+16)+tk)*40;
name=*(t2);len=*(t2+8);
ti=0;while(ti<8){word=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){word=word|(q0(name+byte)<<(tj*8));}tj=tj+1;}
q55(word);ti=ti+1;}

tref=*(t2+16);
tag=tref&65535;td=tref>>16;
if(63<td){q3(16);return 0;}
name=0;len=0;
if(100<=tag){tr=qsdir(16)+(tag-100)*48;name=*(tr);len=*(tr+8);tag=4;}
q55(tag);q55(td);
ti=0;while(ti<8){word=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){word=word|(q0(name+byte)<<(tj*8));}tj=tj+1;}
q55(word);ti=ti+1;}

q55(*(t2+24));q55(*(t2+32)&4095);tk=tk+1;}}
fi=fi+1;}
fi=0;while(fi<f){rec=qsdir(0)+fi*80;
if(*(rec+24)!=0){name=*(rec);len=*(rec+8);
ti=0;while(ti<8){word=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){word=word|(q0(name+byte)<<(tj*8));}tj=tj+1;}
q55(word);ti=ti+1;}

q55(*(rec+24));q55(*(rec+40));tk=0;
while(tk<5){tref=0;
if(tk==0){tref=*(rec+32);}else{if(tk<=*(rec+40)){tref=*(rec+40+tk*8);}}
tag=tref&65535;td=tref>>16;
if(63<td){q3(16);return 0;}
name=0;len=0;
if(100<=tag){tr=qsdir(16)+(tag-100)*48;name=*(tr);len=*(tr+8);tag=4;}
q55(tag);q55(td);
ti=0;while(ti<8){word=0;tj=0;while(tj<8){byte=ti*8+tj;
if(byte<len){word=word|(q0(name+byte)<<(tj*8));}tj=tj+1;}
q55(word);ti=ti+1;}

tk=tk+1;}}
fi=fi+1;}
qpatch(trailer+16,*(49224)-trailer);
}
return 0<typecount;
}
int q59(){
int typed=0;
int nc=0;
int p=0;
int b=0;
int fx=0;
int t=0;
int ce=0;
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
if(ce<=112){
q3(15);
return 0;}
litlen=0;
if(*68480==2){
fi=0;
while(fi<*49240){
fn=(*73224)+fi*80;
if(*(fn+24)==1){frames=frames+1;}
fi=fi+1;}
q55(12343|(20529<<16));q55(2+(*49416!=0));q55(ce-112);q55(frames);
fi=0;
while(fi<*49240){
fn=(*73224)+fi*80;
if(*(fn+24)==1){
rec=(*73256)+fi*64;
qpatch(112+*rec,((44<<26)|ordinal)|((63<<26)<<32));
q55(*rec);q55(*(rec+8));q55(*(rec+16));q55(*(rec+24));
index=0;
while(index<*(rec+24)){
local=*(rec+32);
while(*local!=index){local=*(local+8);}
q55(*(rec+16)+*(local+16));q55(*(local+24));q55(*(local+32));q55(*(local+40));
index=index+1;}
ordinal=ordinal+1;}
fi=fi+1;}
qlpool();
litlen=*49224-ce;}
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
q55(8);
q55(1);
q55(q56(f2));
q55(0);
g=g+1;}
p=p+1;}
typed=q65(sc);
cg=*49224;
mg=65|(78<<8)|(75<<16)|(65<<24)|(79<<32)|(77<<40)|(49<<48);
*73728=mg;
*73736=1+typed;
*73744=112;
*73752=cg;
*73760=112;
*73768=ce-112;
*73776=8;
*73784=ce;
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
*49400=0;*49408=0;*49416=0;*49424=0;*49432=0;*49440=0;*49448=0;
*68456=*68472;
q14();
while((*49184!=0)&(*49176==0)){
q54();}
if(*49176==0){
q59();}
if(*49176!=0){
return 0-1;}
ci=syscall(5,73728,0,0);
return 0;}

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

int cb(){return 131000+72;}
int mc(){return *cb();}
int dp(){return *(cb()+8);}
int rootp(){return *(cb()+16);}
int rootn(){return *(cb()+24);}
int outp(){return *(cb()+32);}
int outcap(){return *(cb()+40);}
int wsp(){return *(cb()+48);}
int wscap(){return *(cb()+56);}
int resp(){return *(cb()+64);}

int srcp(int i){return *(dp()+i*32);}
int srcn(int i){return *(dp()+i*32+8);}
int namep(int i){return *(dp()+i*32+16);}
int namen(int i){return *(dp()+i*32+24);}

int nameeq(int a,int an,int b,int bn){
if(an!=bn){return 0;}
int i=0;
while(i<an){if(rb(a+i)!=rb(b+i)){return 0;}i=i+1;}
return 1;
}

int findname(int p,int n,int want){
int count=0;
int index=0-1;
int i=0;
while(i<mc()){
if(nameeq(p,n,namep(i),namen(i))==1){count=count+1;index=i;}
i=i+1;
}
if(want==0){return count;}
return index;
}

int manifestok(){
int count=mc();
if(count<=0){return 0;}
if((dp()<=0)|(rootp()<=0)|(rootn()<=0)|(127<rootn())){return 0;}
if((outp()<=0)|(outcap()<=0)|(wsp()<=0)|(wscap()<264)|(resp()<=0)){return 0;}
int i=0;
while(i<count){
if(srcp(i)<=0){return 0;}
if(srcn(i)<0){return 0;}
if((namep(i)<=0)|(namen(i)<=0)|(127<namen(i))){return 0;}
int j=i+1;
while(j<count){
if(nameeq(namep(i),namen(i),namep(j),namen(j))==1){return 0;}
j=j+1;
}
i=i+1;
}
if(findname(rootp(),rootn(),0)!=1){return 0;}
return 1;
}

int fail(int code){
int r=resp();
*r=code;
return code;
}

int depth(){return *wsp();}
int active(int idx){
int d=depth();
int i=0;
while(i<d){if(*(wsp()+8+i*8)==idx){return 1;}i=i+1;}
return 0;
}

int push(int idx){
int d=depth();
if(32<=d){return 0;}
*(wsp()+8+d*8)=idx;
*wsp()=d+1;
return 1;
}

int pop(){
int d=depth();
if(d<=0){return 0;}
*wsp()=d-1;
return 1;
}

int emit(int ch){
int r=resp();
int p=*(r+8);
if(outcap()<=p){return 0;}
wb(outp()+p,ch);
*(r+8)=p+1;
return 1;
}

int cmstep(int mode,int ch,int next){
if((9<=mode)|(ch==0)|((ch==92)&((next==10)|(next==13)))){return 9;}
if(mode==0){
if((ch==47)&(next==42)){return 8;}
if((ch==47)&(next==47)){return 5;}
if(ch==34){return 1;}
if(ch==39){return 2;}
return 0;
}
if(mode==1){
if((ch==10)|(ch==13)){return 9;}
if(ch==92){return 3;}
if(ch==34){return 0;}
return 1;
}
if(mode==2){
if((ch==10)|(ch==13)){return 9;}
if(ch==92){return 4;}
if(ch==39){return 0;}
return 2;
}
if(mode==3){if((ch==10)|(ch==13)){return 9;}return 1;}
if(mode==4){if((ch==10)|(ch==13)){return 9;}return 2;}
if(mode==5){if((ch==10)|(ch==13)){return 0;}return 5;}
if(mode==8){return 6;}
if((mode==7)&(ch==47)){return 0;}
if(ch==42){return 7;}
return 6;
}
int cmbyte(int mode,int ch,int next){
if((ch==10)|(ch==13)){return ch;}
if((5<=mode)&(mode<=8)){return 32;}
if((mode==0)&(ch==47)&((next==42)|(next==47))){return 32;}
return ch;
}
int cmfinish(int mode){if((mode==0)|(mode==5)){return 1;}return 0;}
int ws(int ch){if((ch==32)|(ch==9)){return 1;}return 0;}

int kwinclude(int s,int p,int n){
if(n-p<7){return 0;}
if(rb(s+p)!=105){return 0;}
if(rb(s+p+1)!=110){return 0;}
if(rb(s+p+2)!=99){return 0;}
if(rb(s+p+3)!=108){return 0;}
if(rb(s+p+4)!=117){return 0;}
if(rb(s+p+5)!=100){return 0;}
if(rb(s+p+6)!=101){return 0;}
return 1;
}

int dirparse(int s,int p,int n,int want){
int q=p+1;
int mode=0;
int phase=0;
int np=0;
int nl=0;
int ch=0;
int next=0;
int masked=0;
while(q<n){
ch=rb(s+q);next=0;
if(q+1<n){next=rb(s+q+1);}
if(phase==2){
masked=ch;
if((ch==0)|((ch==92)&((next==10)|(next==13)))){return 4;}
if(ch==34){mode=0;}else{mode=1;}
}else{
masked=cmbyte(mode,ch,next);
mode=cmstep(mode,ch,next);
if(mode==9){return 4;}
}
if((masked==10)|(masked==13)){
if(phase!=3){return 3;}
q=q+1;
if((masked==13)&(q<n)){if(rb(s+q)==10){q=q+1;}}
if(want==0){return 1;}
if(want==1){return np;}
if(want==2){return nl;}
if(want==4){return mode;}
return q;
}
if(phase==0){
if(ws(masked)==0){
if(kwinclude(s,q,n)==0){return 2;}
q=q+6;phase=1;
}
}else{
if(phase==1){
if(ws(masked)==0){
if(masked!=34){return 3;}
np=q+1;phase=2;
}
}else{
if(phase==2){
if(masked==34){nl=q-np;if((nl<=0)|(127<nl)){return 3;}phase=3;}
}else{if(ws(masked)==0){return 3;}}
}
}
q=q+1;
}
if(cmfinish(mode)==0){return 4;}
if(phase!=3){return 3;}
if(want==0){return 1;}
if(want==1){return np;}
if(want==2){return nl;}
if(want==4){return mode;}
return q;
}

int expand(int idx){
int s=srcp(idx);
int n=srcn(idx);
int p=0;
int mode=0;
int bol=1;
while(p<n){
int ch=rb(s+p);
int next=0;
if(p+1<n){next=rb(s+p+1);}
if((mode==0)&(bol==1)&(ch==35)){
int t=dirparse(s,p,n,0);
if(t==2){return 6;}
if(t==3){return 8;}
if(t!=1){return 9;}
int np=dirparse(s,p,n,1);
int nl=dirparse(s,p,n,2);
int after=dirparse(s,p,n,3);
mode=dirparse(s,p,n,4);
int count=findname(s+np,nl,0);
if(count==0){return 2;}
if(count!=1){return 3;}
int target=findname(s+np,nl,1);
if(active(target)==1){return 4;}
if(32<=depth()){return 5;}
if(push(target)==0){return 5;}
int e=expand(target);
pop();
if(e!=0){return e;}
if(emit(10)==0){return 7;}
p=after;bol=1;
}else{
int masked=cmbyte(mode,ch,next);
mode=cmstep(mode,ch,next);
if(mode==9){return 9;}
if(emit(masked)==0){return 7;}
if((masked==10)|(masked==13)){bol=1;}
else{if(ws(masked)==0){bol=0;}}
p=p+1;
}
}
if(cmfinish(mode)==0){return 9;}
return 0;
}

int main(){
if(manifestok()==0){return fail(1);}
*resp()=0-1;
*(resp()+8)=0;
*wsp()=0;
int root=findname(rootp(),rootn(),1);
if(root<0){return fail(1);}
if(push(root)==0){return fail(5);}
int e=expand(root);
pop();
if(e!=0){return fail(e);}
*resp()=0;
return 0;
}

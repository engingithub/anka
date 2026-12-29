int rb(int addr){
    int a=addr&(0-8);
    int w=*a;
    return(w>>((addr&7)*8))&255;
}
int wb(int addr,int byte){
    int a=addr&(0-8);
    int s=(addr&7)*8;
    int mask=255<<s;
    *a=(*a&((0-1)-mask))|((byte&255)<<s);
    return 0;
}
int cb(){
    return 16<<16;
}
int man(int off){
    return*(cb()+off);
}
int wsp(){
    return man(48);
}
int st(int off){
    return*(wsp()+off);
}
int set(int off,int value){
    *(wsp()+off)=value;
    return value;
}
int err(){
    return st(8);
}
int bad(int code){
    if(err()==0){
        set(8,code);
        set(104,st(128));
        set(112,st(136));
        set(272,st(208));set(280,st(216));set(288,st(224));set(296,st(232));
    }
    return 0;
}
int tick(int n){
    if((n<0)|(n>st(16))){
        return bad(15);
    }
    set(16,st(16)-n);
    return 1;
}
int take(int n){
if(err()!=0){return 0;}
int room=man(56)-st(0);int pad=(0-n)&7;
if((n<0)|(n>room)){return bad(14);}
if(pad>room-n){return bad(14);}
int p=wsp()+st(0);set(0,st(0)+n+pad);
if(st(0)>st(144)){set(144,st(0));}return p;
}

int srcp(int i){
    return*(man(8)+i*32);
}
int srcn(int i){
    return*(man(8)+i*32+8);
}
int namep(int i){
    return*(man(8)+i*32+16);
}
int namen(int i){
    return*(man(8)+i*32+24);
}
int same(int a,int an,int b,int bn){
    if(an!=bn){
        return 0;
    }
    if(tick(an)==0){
        return 0;
    }
    int i=0;
    while(i<an){
        if(rb(a+i)!=rb(b+i)){
            return 0;
        }
        i=i+1;
    }
    return 1;
}
int cp(int a,int b,int n){
    if(tick(n)==0){
        return 0;
    }
    int i=0;
    while(i<n){
        wb(a+i,rb(b+i));
        i=i+1;
    }
    return 1;
}
int tk(int t){
    if(t==0){
        return 0;
    }
    return*(t+24);
}
int nx(int t){
    if(t==0){
        return 0;
    }
    return*t;
}
int ch(int t,int i){
    if(t==0){
        return 0;
    }
    if(i>=*(t+16)){
        return 0;
    }
    return rb(*(t+8)+i);
}
int eq(int a,int b){
    if((a==0)|(b==0)){
        return a==b;
    }
    return same(*(a+8),*(a+16),*(b+8),*(b+16));
}
int node(int p,int n,int kind){
    if((n<0)|(n>man(88))){
        return bad(16);
    }
    int t=take(120);
    if(t==0){
        return 0;
    }
    int i=0;
    while(i<120){
        *(t+i)=0;
        i=i+8;
    }
    *(t+8)=p;
    *(t+16)=n;
    *(t+24)=kind;
    *(t+64)=st(136);
    *(t+72)=st(128);
    *(t+88)=st(208);
    *(t+96)=st(216);
    *(t+104)=st(224);
    *(t+112)=st(232);
    return t;
}
int clone(int t){
    if(t==0){
        return 0;
    }
    int n=take(120);
    if(n==0){
        return 0;
    }
    int i=0;
    while(i<120){
        *(n+i)=*(t+i);
        i=i+8;
    }
    *n=0;
    return n;
}
int last(int t){
    if(t==0){
        return 0;
    }
    while((nx(t)!=0)&(err()==0)){
        tick(1);
        t=nx(t);
    }
    return t;
}
int slice(int t,int end){
    int h=0;
    int tail=0;
    while((t!=end)&(t!=0)&(err()==0)){
        tick(1);
        int n=clone(t);
        if(n==0){
            return 0;
        }
        if(h==0){
            h=n;
        }
        else{
            *tail=n;
        }
        tail=n;
        t=nx(t);
    }
    return h;
}
int spot(int t){
    if(t!=0){
        set(128,*(t+72));
        set(136,*(t+64));
        set(208,*(t+88));
        set(216,*(t+96));
        set(224,*(t+104));
        set(232,*(t+112));
    }
    return 0;
}
int digit(int c){
    if((c>=48)&(c<=57)){
        return c-48;
    }
    if((c>=65)&(c<=70)){
        return c-55;
    }
    if((c>=97)&(c<=102)){
        return c-87;
    }
    return 0-1;
}
int alpha(int c){
    return((c>=65)&(c<=90))|((c>=97)&(c<=122))|(c==95);
}
int ident(int c){
    return alpha(c)|((c>=48)&(c<=57));
}
int white(int c){
    return(c==32)|(c==9)|(c==11)|(c==12);
}
int ul(int a,int b){
    if((a<0)!=(b<0)){
        return a>=0;
    }
    return a<b;
}
int ud(int a,int b){
    if(b==0){
        return bad(11);
    }
    if(b<0){
        return ul(a,b)==0;
    }
    if(a>=0){
        return a/b;
    }
    int q=((a>>1)/b)<<1;
    int r=a-q*b;
    if(ul(r,b)==0){
        q=q+1;
    }
    return q;
}
int hash(int t){
    int i=0;
    int h=0;
    while((i<*(t+16))&(err()==0)){
        tick(1);
        h=((h*33)+ch(t,i))&131071;
        i=i+1;
    }
    return h%st(48);
}
int lookup(int t){
    if(tk(t)!=256){
        return 0;
    }
    int m=*(st(40)+hash(t)*8);
    while((m!=0)&(err()==0)){
        tick(1);
        if(eq(t,*(m+8))==1){
            return m;
        }
        m=*m;
    }
    return 0;
}
int has(int h,int id){
    while((h!=0)&(err()==0)){
        tick(1);
        if(*h==id){
            return 1;
        }
        h=*(h+8);
    }
    return 0;
}
int addhide(int h,int id){
    if(has(h,id)==1){
        return h;
    }
    int n=take(16);
    if(n==0){
        return 0;
    }
    *n=id;
    *(n+8)=h;
    return n;
}
int unionhide(int a,int b){
    while((b!=0)&(err()==0)){
        a=addhide(a,*b);
        b=*(b+8);
    }
    return a;
}
int intersect(int a,int b){
    int h=0;
    while((a!=0)&(err()==0)){
        if(has(b,*a)==1){
            h=addhide(h,*a);
        }
        a=*(a+8);
    }
    return h;
}
int emit(int c){
    if(tick(1)==0){return 0;}
    int r=man(64);
    int n=*(r+8);
    if(n>=man(40)){
        return bad(7);
    }
    wb(man(32)+n,c);
    *(r+8)=n+1;
    return 1;
}
int output(int t){
    while((t!=0)&(err()==0)){
        spot(t);
        tick(1);
        int mr=mapbegin(t);
        int p=*(t+32);
        int n=*(t+40);
        int i=0;
        if((n==0)&(tk(t)!=10)&(st(120)!=0)){
            int separate=(2<=st(120))&(tk(t)==256);
            if((st(120)==3)&(tk(t)==259)){
                if(ch(t,0)==39){separate=1;}
            }
            if((*(t+80)!=0)|(st(152)!=0)|separate){
                emit(32);
            }
        }
        while((i<n)&(err()==0)){
            emit(rb(p+i));
            i=i+1;
        }
        i=0;
        while((i<*(t+16))&(err()==0)){
            emit(ch(t,i));
            i=i+1;
        }
        mapend(mr);
        set(120,(tk(t)!=10)+(tk(t)==256));
        if((tk(t)==256)&(0<*(t+16))){
            if(ch(t,*(t+16)-1)==76){set(120,3);}
        }
        set(152,*(t+80));
        t=nx(t);
    }
    return err()==0;
}
int ppnormalize(int idx){
    int cache=st(56)+idx*32;
    int src=srcp(idx);
    int n=srcn(idx);
    int p=take(n+8);
    int map=take(n*8+8);
    if((p==0)|(map==0)){
        return 0;
    }
    int i=0;
    int used=0;
    int final=0;
    while((i<n)&(err()==0)){
        set(136,i);
        tick(1);
        int b=rb(src+i);
        int at=i;
        int step=1;
        if(b==13){
            if(i+1>=n){
                return bad(9);
            }
            if(rb(src+i+1)!=10){
                return bad(9);
            }
            b=10;
            step=2;
        }
        if(b==0){
            return bad(9);
        }
        if(b==92){
            int k=i+1;
            if(k<n){
                if(rb(src+k)==10){
                    i=k+1;
                    step=0;
                }
                else{
                    if(rb(src+k)==13){
                        if(k+1<n){
                            if(rb(src+k+1)==10){
                                i=k+2;
                                step=0;
                            }
                        }
                    }
                }
            }
        }
        if(step!=0){
            wb(p+used,b);
            *(map+used*8)=at;
            used=used+1;
            i=i+step;
            final=b==10;
        }
        else{
            final=0;
        }
    }
    if((n!=0)&(final==0)){
        return bad(9);
    }
    *(cache+8)=p;
    *(cache+16)=used;
    *(cache+24)=map;
    return p;
}
int punct(int s,int n){
    int a=rb(s);
    int b=0;
    int c=0;
    if(n>1){
        b=rb(s+1);
    }
    if(n>2){
        c=rb(s+2);
    }
    if((a==46)&(b==46)&(c==46)){
        return 301;
    }
    if((a==60)&(b==60)&(c==61)){
        return 300;
    }
    if((a==62)&(b==62)&(c==61)){
        return 302;
    }
    if(((a==35)&(b==35))|((a==45)&(b==62))|((a==43)&(b==43))|((a==45)&(b==45))|((a==60)&(b==60))|((a==62)&(b==62))|((a==38)&(b==38))|((a==124)&(b==124))){
        return a*256+b;
    }
    if((b==61)&((a==43)|(a==45)|(a==42)|(a==47)|(a==37)|(a==38)|(a==124)|(a==94)|(a==61)|(a==33)|(a==60)|(a==62))){
        return a*256+b;
    }
    if((a==35)|(a==40)|(a==41)|(a==91)|(a==93)|(a==123)|(a==125)|(a==46)|(a==44)|(a==59)|(a==58)|(a==63)|(a==126)|(a==33)|(a==43)|(a==45)|(a==42)|(a==47)|(a==37)|(a==38)|(a==124)|(a==94)|(a==61)|(a==60)|(a==62)){
        return a;
    }
    return 0;
}
int tokenlen(int s,int n,int header){
    if(n<=0){
        return 0;
    }
    int c=rb(s);
    int i=1;
    set(160,0);
    if((header!=0)&((c==34)|(c==60))){
        int end=34;
        if(c==60){
            end=62;
        }
        while((i<n)&(err()==0)){
            tick(1);
            int b=rb(s+i);
            if((b==10)|(b==0)){
                return bad(8);
            }
            if(b==end){
                set(160,261);
                return i+1;
            }
            i=i+1;
        }
        return bad(8);
    }
    int quote=c;int prefix=0;
if((c==76)|(c==85)|(c==117)){
if(n>1){int q=rb(s+1);if((q==34)|(q==39)){quote=q;prefix=1;}}
if((c==117)&(n>2)){if((rb(s+1)==56)&(rb(s+2)==34)){quote=34;prefix=2;}}
}
if(prefix!=0){
    if((c==76)&(quote==39)){
        if(tick(2)==0){return 0;}
        c=39;i=2;
    }
    else{int length=tokenlen(s+prefix,n-prefix,0);return prefix+length;}
}
if(alpha(c)!=0){
        while((i<n)&(err()==0)){
            if(ident(rb(s+i))==0){
                set(160,256);
                return i;
            }
            tick(1);
            i=i+1;
        }
        set(160,256);
        return i;
    }
    int number=(c>=48)&(c<=57);
    if((c==46)&(n>1)){
        int b1=rb(s+1);
        number=(b1>=48)&(b1<=57);
    }
    if(number!=0){
        while((i<n)&(err()==0)){
            tick(1);
            int b2=rb(s+i);
            int prev=rb(s+i-1);
            int separator=0;
            if((b2==39)&(i+1<n)){
                separator=ident(rb(s+i+1));
            }
            if((ident(b2)!=0)|(b2==46)|(separator!=0)|(((b2==43)|(b2==45))&((prev==101)|(prev==69)|(prev==112)|(prev==80)))){
                i=i+1;
            }
            else{
                set(160,257);
                return i;
            }
        }
        set(160,257);
        return i;
    }
    if((c==34)|(c==39)){
        while((i<n)&(err()==0)){
            if(tick(1)==0){return 0;}
            int b3=rb(s+i);
            if((b3==0)|(b3==10)){
                return bad(9);
            }
            if(b3==c){
                set(160,258+(c==39));
                return i+1;
            }
            if(b3==92){
                i=i+1;
                if(i>=n){
                    return bad(9);
                }
                if(prefix!=0){if(tick(1)==0){return 0;}}
                if(rb(s+i)==10){
                    return bad(9);
                }
            }
            i=i+1;
        }
        return bad(9);
    }
    int kind=punct(s,n);
    if(kind==0){
        return bad(9);
    }
    set(160,kind);
    if((kind==300)|(kind==301)|(kind==302)){
        return 3;
    }
    if(kind>=512){
        return 2;
    }
    return 1;
}
int lexfile(int idx){
    int cache=st(56)+idx*32;
    if(*cache!=0){
        return*cache;
    }
    set(128,idx);
    set(136,0);
    set(208,0);set(216,0);set(224,0);set(232,0);
    int s=ppnormalize(idx);
    if(s==0){
        return 0;
    }
    int n=*(cache+16);
    int map=*(cache+24);
    int p=0;
    int prefix=0;
    int head=0;
    int tail=0;
    int bol=1;
    int directive=0;
    int include=0;
    int mode=0;
    int physical=1;
    int rawpos=0;
    while((p<n)&(err()==0)){
        set(136,*(map+p*8));
        while((rawpos<st(136))&(err()==0)){
            if(rb(srcp(idx)+rawpos)==10){physical=physical+1;}
            rawpos=rawpos+1;tick(1);
        }
        set(208,physical);
        tick(1);
        int b=rb(s+p);
        int next=0;
        if(p+1<n){
            next=rb(s+p+1);
        }
        int comment=mode!=0;
        if((mode==0)&(b==47)&((next==42)|(next==47))){
            comment=1;
        }
        if(comment!=0){
            int masked=cmbyte(mode,b,next);
            if(mode==0){
                mode=cmstep(mode,b,next);
            }
            else{
                mode=cmstep(mode,b,0);
            }
            wb(s+p,masked);
            if(b==10){
                int line=node(s+p,1,10);
                if(line==0){
                    return 0;
                }
                *(line+32)=s+prefix;
                *(line+40)=p-prefix;
                *(line+64)=*(map+p*8);
                if(head==0){
                    head=line;
                }
                else{
                    *tail=line;
                }
                tail=line;
                prefix=p+1;
                bol=1;
                directive=0;
                include=0;
            }
            p=p+1;
        }
        else{
            if(white(b)!=0){
                p=p+1;
            }
            else{
                int len=1;
                int kind=10;
                if(b!=10){
                    len=tokenlen(s+p,n-p,include);
                    kind=st(160);
                }
                if(err()!=0){
                    return 0;
                }
                int t=node(s+p,len,kind);
                if(t==0){
                    return 0;
                }
                *(t+32)=s+prefix;
                *(t+40)=p-prefix;
                *(t+64)=*(map+p*8);
                if(head==0){
                    head=t;
                }
                else{
                    *tail=t;
                }
                tail=t;
                if(kind==10){
                    bol=1;
                    directive=0;
                    include=0;
                }
                else{
                    if(directive==1){
                        include=kw(t,1);
                        directive=2;
                    }
                    else{
                        include=0;
                        if((bol==1)&(kind==35)){
                            directive=1;
                        }
                    }
                    bol=0;
                }
                p=p+len;
                prefix=p;
            }
        }
    }
    if(cmfinish(mode)==0){
        return bad(9);
    }
    if(head==0){
        set(208,1);
        head=node(s,0,262);
    }
    *cache=head;
    return head;
}
int param(int m,int t){
    int p=*(m+16);
    int i=0;
    while((p!=0)&(err()==0)){
        if(eq(p,t)==1){
            return i;
        }
        i=i+1;
        p=nx(p);
    }
    return 0-1;
}
int identical(int a,int b){
    while((a!=0)&(b!=0)&(err()==0)){
        if((tk(a)!=tk(b))|(eq(a,b)==0)){
            return 0;
        }
        a=nx(a);
        b=nx(b);
        if((a!=0)&(b!=0)){
            if((*(a+40)!=0)!=(*(b+40)!=0)){
                return 0;
            }
        }
    }
    return a==b;
}
int define(int name){
    if(tk(name)!=256){
        return bad(12);
    }
    if((kw(name,10)==1)|(kw(name,15)==1)|(kw(name,16)==1)|(builtin(name)!=0)){
        return bad(12);
    }
    int m=take(72);
    if(m==0){
        return 0;
    }
    int i=0;
    while(i<72){
        *(m+i)=0;
        i=i+8;
    }
    *(m+8)=name;
    *(m+64)=st(200);
    int t=nx(name);
    int tail=0;
    if(tk(t)==40){
        if(*(t+40)==0){
            *(m+40)=1;
            t=nx(t);
            if(tk(t)!=41){
                int done=0;
                while((done==0)&(err()==0)){
                    if(*(m+24)>=man(104)){
                        return bad(18);
                    }
                    int p=0;
                    if(tk(t)==301){
                        p=vaparam(t);
                        *(m+48)=1;
                        done=1;
                    }
                    else{
                        if((tk(t)!=256)|(kw(t,15)==1)|(kw(t,16)==1)){
                            return bad(12);
                        }
                        if(param(m,t)>=0){
                            return bad(12);
                        }
                        p=clone(t);
                    }
                    if(p==0){
                        return 0;
                    }
                    if(tail==0){
                        *(m+16)=p;
                    }
                    else{
                        *tail=p;
                    }
                    tail=p;
                    *(m+24)=*(m+24)+1;
                    t=nx(t);
                    if(tk(t)==44){
                        if(done!=0){
                            return bad(12);
                        }
                        t=nx(t);
                    }
                    else{
                        done=1;
                    }
                }
            }
            if(tk(t)!=41){
                return bad(12);
            }
            t=nx(t);
        }
    }
    *(m+32)=slice(t,0);
    int prev=0;
    t=*(m+32);
    while((t!=0)&(err()==0)){
        if(tk(t)==8995){
            if((prev==0)|(nx(t)==0)|(tk(nx(t))==8995)){
                return bad(12);
            }
        }
        if((tk(t)==35)&(*(m+40)!=0)){
            if(param(m,nx(t))<0){
                return bad(12);
            }
        }
        if((kw(t,15)==1)&(*(m+48)==0)){
            return bad(12);
        }
        if(kw(t,16)==1){
            return bad(12);
        }
        prev=t;
        t=nx(t);
    }
    int bucket=st(40)+hash(name)*8;
    int old=lookup(name);
    if(old!=0){
        if(*(old+64)!=0){
            return bad(12);
        }
        if((*(old+24)!=*(m+24))|(*(old+40)!=*(m+40))|(*(old+48)!=*(m+48))|(identical(*(old+16),*(m+16))==0)|(identical(*(old+32),*(m+32))==0)){
            return bad(12);
        }
        return 1;
    }
    if(st(24)>=man(96)){
        return bad(17);
    }
    set(24,st(24)+1);
    set(32,st(32)+1);
    *(m+56)=st(32);
    *m=*bucket;
    *bucket=m;
    return 1;
}
int undef(int t){
    if(builtin(t)!=0){return bad(12);}
    if((tk(t)!=256)|(nx(t)!=0)){
        return bad(12);
    }
    int link=st(40)+hash(t)*8;
    int m=*link;
    while((m!=0)&(err()==0)){
        if(eq(t,*(m+8))==1){
            if(*(m+64)!=0){
                return bad(12);
            }
            *link=*m;
            set(24,st(24)-1);
            return 1;
        }
        link=m;
        m=*m;
    }
    return 1;
}
int arguments(int m,int open){
    int pc=*(m+24);
    int table=take((pc+1)*16);
    if(table==0){
        return 0;
    }
    int i=0;
    while(i<(pc+1)*16){
        *(table+i)=0;
        i=i+8;
    }
    int t=nx(open);
    int nested=0;
    int which=0;
    int tail=0;
    int nonempty=0;
    while((t!=0)&(err()==0)){
        spot(t);
        tick(1);
        int k=tk(t);
        if((k==41)&(nested==0)){
            int count=which+1;
            if((pc==0)&(nonempty==0)&(which==0)){
                count=0;
            }
            if((count!=pc)|((*(m+48)!=0)&(pc==0))){
                return bad(12);
            }
            set(176,t);
            set(184,nx(t));
            return table;
        }
        if(which>=pc){
            return bad(12);
        }
        if(k==40){
            nested=nested+1;
            if(nested>man(128)){
                return bad(20);
            }
        }
        if(k==41){
            nested=nested-1;
        }
        if((k==44)&(nested==0)&((*(m+48)==0)|(which<pc-1))){
            which=which+1;
            tail=0;
            nonempty=1;
        }
        else{
            if(k!=10){
                int copy=clone(t);
                if(copy==0){
                    return 0;
                }
                if(tail==0){
                    *(table+which*16)=copy;
                }
                else{
                    *tail=copy;
                }
                tail=copy;
                nonempty=1;
            }
        }
        t=nx(t);
    }
    return bad(12);
}
int stringize(int t){
int n=2;int q=t;int first=1;
while((q!=0)&(err()==0)){
if((first==0)&(*(q+40)!=0)){n=n+1;}
int i=0;
while((i<*(q+16))&(err()==0)){
tick(1);int b=ch(q,i);int extra=1;
if(((tk(q)==258)|(tk(q)==259))&((b==34)|(b==92))){extra=2;}
if(extra>man(88)-n){return bad(16);}n=n+extra;i=i+1;
}
first=0;q=nx(q);
}
int p=take(n);if(p==0){return 0;}int used=1;wb(p,34);first=1;
while((t!=0)&(err()==0)){
if((first==0)&(*(t+40)!=0)){wb(p+used,32);used=used+1;}
int j=0;
while((j<*(t+16))&(err()==0)){
tick(1);int c=ch(t,j);
if(((tk(t)==258)|(tk(t)==259))&((c==34)|(c==92))){wb(p+used,92);used=used+1;}
wb(p+used,c);used=used+1;j=j+1;
}
first=0;t=nx(t);
}
wb(p+used,34);return node(p,used+1,258);
}

int pasted(int a,int b){
    if(tk(a)==263){
        return clone(b);
    }
    if(tk(b)==263){
        return clone(a);
    }
    int n=*(a+16)+*(b+16);
    if(n>man(88)){
        return bad(16);
    }
    int p=take(n+8);
    if(p==0){
        return 0;
    }
    cp(p,*(a+8),*(a+16));
    cp(p+*(a+16),*(b+8),*(b+16));
    int length=tokenlen(p,n,0);
    if((length!=n)|(err()!=0)){
        return bad(13);
    }
    int t=node(p,n,st(160));
    if(t==0){
        return 0;
    }
    *(t+48)=intersect(*(a+48),*(b+48));
    return t;
}
int dopaste(int h){
    int t=h;
    int previous=0;
    while((t!=0)&(err()==0)){
        tick(1);
        int op=nx(t);
        int isp=0;
        if(tk(op)==8995){
            isp=*(op+80)==2;
        }
        if(isp!=0){
            int right=nx(op);
            if(right==0){
                return bad(13);
            }
            int v=pasted(t,right);
            if(v==0){
                return 0;
            }
            *(v+32)=*(t+32);
            *(v+40)=*(t+40);
            *(v+80)=1;
            *v=nx(right);
            if(previous==0){
                h=v;
            }
            else{
                *previous=v;
            }
            t=v;
        }
        else{
            previous=t;
            t=nx(t);
        }
    }
    t=h;
    previous=0;
    while((t!=0)&(err()==0)){
        int next=nx(t);
        if(tk(t)==263){
            if(previous==0){
                h=next;
            }
            else{
                *previous=next;
            }
        }
        else{
            previous=t;
        }
        t=next;
    }
    return h;
}
int substitute(int m,int args){
    int t=*(m+32);
    int h=0;
    int tail=0;
    int prev=0;
    while((t!=0)&(err()==0)){
        tick(1);
        int n=0;
        int consumed=t;
        int index=param(m,t);
        if((tk(t)==35)&(*(m+40)!=0)){
            index=param(m,nx(t));
            if(index<0){
                return bad(12);
            }
            n=stringize(*(args+index*16));
            consumed=nx(t);
        }
        else{
            if(index>=0){
                int raw=(tk(prev)==8995)|(tk(nx(t))==8995);
                int a=*(args+index*16);
                if(raw==0){
                    int cached=*(args+index*16+8);
                    if(cached==0){
                        a=expandtokens(slice(a,0));
                        if(err()!=0){
                            return 0;
                        }
                        cached=a;
                        if(a==0){
                            cached=0-1;
                        }
                        *(args+index*16+8)=cached;
                    }
                    else{
                        a=cached;
                        if(cached<0){
                            a=0;
                        }
                    }
                }
                n=slice(a,0);
                if((n==0)&(raw!=0)){
                    n=node(0,0,263);
                }
            }
            else{
                n=clone(t);
                if(n!=0){
                    *(n+80)=1;
                    if(tk(t)==8995){
                        *(n+80)=2;
                    }
                }
            }
        }
        if(n!=0){
            *(n+32)=*(t+32);
            *(n+40)=*(t+40);
            if(h==0){
                h=n;
            }
            else{
                *tail=n;
            }
            tail=last(n);
        }
        prev=consumed;
        t=nx(consumed);
    }
    return dopaste(h);
}
int icmarker(int t){
    if(tk(t)!=256){return 0;}
    if(*(t+16)!=9){return 0;}
    return (ch(t,0)==95)&(ch(t,1)==95)&(ch(t,2)==97)&(ch(t,3)==110)&(ch(t,4)==107)&(ch(t,5)==97)&(ch(t,6)==95)&(ch(t,7)==105)&(ch(t,8)==99);
}
int icexpand(int t){
    int open=nx(t);int sel=nx(open);int comma=nx(sel);int arg=nx(comma);int close=nx(arg);
    if((tk(open)!=40)|(tk(sel)!=257)|(tk(comma)!=44)|(tk(arg)!=257)|(tk(close)!=41)){return bad(11);}
    if(*(sel+16)!=1){return bad(11);}
    int mode=ch(sel,0)-48;
    if((mode<1)|(mode>8)){return bad(11);}
    int v=numbermode(arg,1);
    if(err()!=0){return 0;}
    int max=(0-1)>>1;
    if(mode==1){max=127;}
    if(mode==2){max=255;}
    if(mode==3){max=32767;}
    if(mode==4){max=65535;}
    if((mode==6)|(mode==8)){max=0-1;}
    if(ul(max,v)!=0){return bad(11);}
    int u=(mode==6)|(mode==8);int l=(mode==7)|(mode==8);
    int n=*(arg+16);
    if(u+l>man(88)-n){return bad(16);}
    int p=take(n+u+l);
    if(p==0){return 0;}
    if(cp(p,*(arg+8),n)==0){return 0;}
    if(tick(u+l)==0){return 0;}
    if(u!=0){wb(p+n,85);n=n+1;}
    if(l!=0){wb(p+n,76);n=n+1;}
    *(t+8)=p;*(t+16)=n;*(t+24)=257;*t=nx(close);
    return t;
}
int expandtokens(int t){
    set(72,st(72)+1);
    if(st(72)>man(128)){
        bad(20);
        set(72,st(72)-1);
        return 0;
    }
    int h=0;
    int tail=0;
    while((t!=0)&(err()==0)){
        spot(t);
        tick(1);
        if(icmarker(t)!=0){
            t=icexpand(t);
            if(err()!=0){set(72,st(72)-1);return 0;}
        }
        int next=nx(t);
        if(builtin(t)!=0){t=builtinvalue(t);}
        int m=lookup(t);
        int go=0;
        if(m!=0){
            if(has(*(t+48),*(m+56))==0){
                go=1;
            }
        }
        int open=next;
        if(go==1){
            if(*(m+40)!=0){
                while(tk(open)==10){
                    open=nx(open);
                }
                if(tk(open)!=40){
                    go=0;
                }
            }
        }
        if(go==0){
            *t=0;
            if(h==0){
                h=t;
            }
            else{
                *tail=t;
            }
            tail=t;
            t=next;
        }
        else{
            int level=*(t+56)+1;
            if(level>man(128)){
                bad(20);
            }
            int hide=*(t+48);
            int args=0;
            if(*(m+40)!=0){
                args=arguments(m,open);
                next=st(184);
                if(err()==0){
                    hide=intersect(hide,*(st(176)+48));
                }
            }
            if(err()==0){
                int replacement=substitute(m,args);
                hide=addhide(hide,*(m+56));
                int p=replacement;
                while((p!=0)&(err()==0)){
                    tick(1);
                    *(p+48)=unionhide(*(p+48),hide);
                    *(p+56)=level;
                    *(p+80)=1;
                    *(p+64)=*(t+64);
                    *(p+72)=*(t+72);
                    *(p+88)=*(t+88);
                    *(p+96)=*(t+96);
                    *(p+104)=*(t+104);
                    *(p+112)=*(t+112);
                    p=nx(p);
                }
                if(replacement!=0){
                    *(replacement+32)=*(t+32);
                    *(replacement+40)=*(t+40);
                    *(last(replacement))=next;
                    t=replacement;
                }
                else{
                    t=next;
                }
            }
        }
    }
    set(72,st(72)-1);
    return h;
}
int numbermode(int t,int checked){
    int n=*(t+16);
    int i=0;
    int base=10;
    int value=0;
    int count=0;
int digits=0;
    int u=0;
    int longs=0;
    if(ch(t,0)==48){
        base=8;
        if((ch(t,1)==120)|(ch(t,1)==88)){
            base=16;
            i=2;
        }
        if((ch(t,1)==98)|(ch(t,1)==66)){
            base=2;
            i=2;
        }
    }
    while((i<n)&(err()==0)){
        tick(1);
        if(ch(t,i)==39){
            if((count!=0)|(digits==0)){
                return bad(11);
            }
            int before=digit(ch(t,i-1));
            int after=digit(ch(t,i+1));
            if((before<0)|(before>=base)|(after<0)|(after>=base)){
                return bad(11);
            }
            i=i+1;
        }
        else{
        int d=digit(ch(t,i));
        if((d<0)|(d>=base)){
            count=1;
        }
        if(count!=0){
            if(checked!=0){return bad(11);}
            int c=ch(t,i);
            if((c==85)|(c==117)){
                if(u!=0){
                    return bad(11);
                }
                u=1;
                i=i+1;
            }
            else{
                if((c==76)|(c==108)){
                    if(longs!=0){
                        return bad(11);
                    }
                    longs=1;
                    i=i+1;
                    if(ch(t,i)==c){
                        longs=2;
                        i=i+1;
                    }
                }
                else{
                    return bad(11);
                }
            }
        }
        else{
            if(ul(ud((0-1)-d,base),value)!=0){
                return bad(11);
            }
            digits=digits+1;
value=value*base+d;
            i=i+1;
        }
        }
    }
    if(digits==0){
        return bad(11);
    }
    if(checked!=0){return value;}
    if((value<0)&(u==0)){
        if(base==10){
            return bad(11);
        }
        u=1;
    }
    set(88,u);
    return value;
}
int number(int t){return numbermode(t,0);}
int widevalue(int t){
int wi=0;
if(tk(t)!=259){return bad(11);}
int wm=0;int ws=0;int wc=0;int wd=0;int wv=0;int wn=0;
int wlow=128;int whigh=191;
while(wm!=9){
if(wi>=*(t+16)){return bad(11);}
if(tick(1)==0){return 0;}
wc=ch(t,wi);wi=wi+1;
ws=wm;
if(ws==0){if(wc!=76){return bad(11);}wm=1;}
if(ws==1){if(wc!=39){return bad(11);}wm=2;}
if(ws==2){
    if((wc==0)|(wc==10)|(wc==13)|(wc==39)){return bad(11);}
    if(wc==92){wm=3;}
    else{
        if(wc<128){wv=wc;wm=8;}
        else{
            if((wc<194)|(244<wc)){return bad(11);}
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
    if(wm==3){return bad(11);}
}
if(ws==4){
    if(wc==39){wm=9;}
    else{
        if((wc<48)|(55<wc)|(wn>=3)){return bad(11);}
        wv=wv*8+wc-48;wn=wn+1;
    }
}
if((ws==5)|(ws==6)){
    if((ws==5)&(wc==39)&(wn!=0)){wm=9;}
    else{
        wd=digit(wc);
        if((wd<0)|(wv>=(17<<12))){return bad(11);}
        wv=wv*16+wd;
        if(ws==5){wn=1;}
        else{
            wn=wn-1;
            if(wn==0){
                if((wv<160)&(wv!=36)&(wv!=64)&(wv!=96)){return bad(11);}
                wm=8;
            }
        }
    }
}
if(ws==7){
    if((wc<wlow)|(whigh<wc)){return bad(11);}
    wv=wv*64+(wc&63);wn=wn-1;
    wlow=128;whigh=191;
    if(wn==0){wm=8;}
}
if(ws==8){if(wc!=39){return bad(11);}wm=9;}
}
if((wv>=(17<<16))|((55296<=wv)&(wv<=57343))){return bad(11);}
if(wi!=*(t+16)){return bad(11);}
set(88,0);
return wv;
}
int charvalue(int t){
    if(ch(t,0)==76){return widevalue(t);}
    int i=1;
if(ch(t,0)!=39){i=2;}
    int n=*(t+16)-1;
    int c=ch(t,i);
    i=i+1;
    if(c==92){
        c=ch(t,i);
        i=i+1;
        if((c>=48)&(c<=55)){
            int value=c-48;
            int count=1;
            while((i<n)&(count<3)){
                c=ch(t,i);
                if((c<48)|(c>55)){
                    count=3;
                }
                else{
                    value=value*8+c-48;
                    i=i+1;
                    count=count+1;
                }
            }
            c=value;
        }
        else{
            if(c==120){
                int value1=0;
                int count1=0;
                while(i<n){
                    int d=digit(ch(t,i));
                    if(d<0){
                        return bad(11);
                    }
                    if(value1>255){
                        return bad(11);
                    }
                    value1=value1*16+d;
                    i=i+1;
                    count1=count1+1;
                }
                if(count1==0){
                    return bad(11);
                }
                c=value1;
            }
            else{
                int known=0;
                if(c==110){
                    c=10;
                    known=1;
                }
                if(c==114){
                    c=13;
                    known=1;
                }
                if(c==116){
                    c=9;
                    known=1;
                }
                if(c==97){
                    c=7;
                    known=1;
                }
                if(c==98){
                    c=8;
                    known=1;
                }
                if(c==102){
                    c=12;
                    known=1;
                }
                if(c==118){
                    c=11;
                    known=1;
                }
                if((known==0)&(c!=39)&(c!=34)&(c!=63)&(c!=92)){
                    return bad(11);
                }
            }
        }
    }
    if((i!=n)|(c<0)|(c>127)){
        return bad(11);
    }
    set(88,0);
    return c;
}
int priority(int k){
    if(k==63){
        return 1;
    }
    if(k==31868){
        return 2;
    }
    if(k==9766){
        return 3;
    }
    if(k==124){
        return 4;
    }
    if(k==94){
        return 5;
    }
    if(k==38){
        return 6;
    }
    if((k==15677)|(k==8509)){
        return 7;
    }
    if((k==60)|(k==62)|(k==15421)|(k==15933)){
        return 8;
    }
    if((k==15420)|(k==15934)){
        return 9;
    }
    if((k==43)|(k==45)){
        return 10;
    }
    if((k==42)|(k==47)|(k==37)){
        return 11;
    }
    return 0;
}
int binary(int op,int a,int b,int u){
    int v=0;
    int min=1<<63;
    int max=(0-1)>>1;
    if(op==43){
        v=a+b;
        if(u==0){
            if(((a<0)==(b<0))&((v<0)!=(a<0))){
                return bad(11);
            }
        }
        return v;
    }
    if(op==45){
        v=a-b;
        if(u==0){
            if(((a<0)!=(b<0))&((v<0)!=(a<0))){
                return bad(11);
            }
        }
        return v;
    }
    if(op==42){
        if(u==0){
            if(a>0){
                if(b>0){
                    if(a>max/b){
                        return bad(11);
                    }
                }
                else{
                    if(b<min/a){
                        return bad(11);
                    }
                }
            }
            else{
                if(a<0){
                    if(b>0){
                        if(a<min/b){
                            return bad(11);
                        }
                    }
                    else{
                        if(b<0){
                            if(a<max/b){
                                return bad(11);
                            }
                        }
                    }
                }
            }
        }
        return a*b;
    }
    if((op==47)|(op==37)){
        if(b==0){
            return bad(11);
        }
        if(u!=0){
            v=ud(a,b);
            if(op==37){
                return a-v*b;
            }
            return v;
        }
        if((a==min)&(b==(0-1))){
            return bad(11);
        }
        if(op==47){
            return a/b;
        }
        return a%b;
    }
    if((op==15420)|(op==15934)){
        if((b<0)|(b>=64)){
            return bad(11);
        }
        if(op==15420){
            if(u==0){
                if((a<0)|(a>(max>>b))){
                    return bad(11);
                }
            }
            return a<<b;
        }
        v=a>>b;
        if((u==0)&(a<0)&(b!=0)){
            v=v|((0-1)<<(64-b));
        }
        return v;
    }
    if(op==38){
        return a&b;
    }
    if(op==124){
        return a|b;
    }
    if(op==94){
        return(a|b)&((0-1)-(a&b));
    }
    if(op==15677){
        return a==b;
    }
    if(op==8509){
        return a!=b;
    }
    int less=a<b;
    int greater=a>b;
    if(u!=0){
        less=ul(a,b);
        greater=ul(b,a);
    }
    if(op==60){
        return less;
    }
    if(op==62){
        return greater;
    }
    if(op==15421){
        return greater==0;
    }
    if(op==15933){
        return less==0;
    }
    if(op==9766){
        return(a!=0)&(b!=0);
    }
    if(op==31868){
        return(a!=0)|(b!=0);
    }
    return bad(11);
}
int expression(int prec,int eval,int depth){
    if(depth>man(128)){
        return bad(20);
    }
    tick(1);
    int t=st(80);
    spot(t);
    int op=tk(t);
    int value=0;
    int u=0;
    if((op==43)|(op==45)|(op==33)|(op==126)){
        set(80,nx(t));
        value=expression(12,eval,depth+1);
        u=st(88);
        if(eval!=0){
            if(op==45){
                if((u==0)&(value==(1<<63))){
                    return bad(11);
                }
                value=0-value;
            }
            if(op==33){
                value=value==0;
            }
            if(op==126){
                value=(0-1)-value;
            }
        }
        if(op==33){
            u=0;
        }
    }
    else{
        if(op==40){
            set(80,nx(t));
            value=expression(1,eval,depth+1);
            u=st(88);
            if(tk(st(80))!=41){
                return bad(11);
            }
            set(80,nx(st(80)));
        }
        else{
            if(op==257){
                value=number(t);
                u=st(88);
                set(80,nx(t));
            }
            else{
                if(op==259){
                    value=charvalue(t);
                    u=st(88);
                    set(80,nx(t));
                }
                else{
                    if(op==256){
                        if(kw(t,10)==1){
                            return bad(11);
                        }
                        if(*(t+16)==4){
                            value=(ch(t,0)==116)&(ch(t,1)==114)&(ch(t,2)==117)&(ch(t,3)==101);
                        }
                        set(80,nx(t));
                    }
                    else{
                        return bad(11);
                    }
                }
            }
        }
    }
    while(err()==0){
        t=st(80);
        op=tk(t);
        int rank=priority(op);
        if((rank<prec)|(rank==0)){
            set(88,u);
            return value;
        }
        set(80,nx(t));
        if(op==63){
            int yes=expression(1,eval&(value!=0),depth+1);
            int yu=st(88);
            if(tk(st(80))!=58){
                return bad(11);
            }
            set(80,nx(st(80)));
            int no=expression(1,eval&(value==0),depth+1);
            u=yu|st(88);
            if(value!=0){
                value=yes;
            }
            else{
                value=no;
            }
        }
        else{
            int take=eval;
            if((op==9766)&(value==0)){
                take=0;
            }
            if((op==31868)&(value!=0)){
                take=0;
            }
            int right=expression(rank+1,take,depth+1);
            int ru=st(88);
            int common=u|ru;
            if((op==15420)|(op==15934)){
                common=u;
            }
            if(eval!=0){
                value=binary(op,value,right,common);
            }
            else{
                value=0;
            }
            u=common;
            if(((rank>=7)&(rank<=8))|((rank>=2)&(rank<=3))){
                u=0;
            }
        }
    }
    return 0;
}
int condition(int t){
    int h=0;
    int tail=0;
    while((t!=0)&(err()==0)){
        tick(1);
        int n=0;
        if(kw(t,10)==1){
            t=nx(t);
            int paren=tk(t)==40;
            if(paren!=0){
                t=nx(t);
            }
            if(tk(t)!=256){
                return bad(11);
            }
            int present=(lookup(t)!=0)|(builtin(t)!=0);
            int p=take(8);
            if(p==0){
                return 0;
            }
            wb(p,48+present);
            n=node(p,1,257);
            t=nx(t);
            if(paren!=0){
                if(tk(t)!=41){
                    return bad(11);
                }
                t=nx(t);
            }
        }
        else{
            n=clone(t);
            t=nx(t);
        }
        if(n==0){
            return 0;
        }
        if(h==0){
            h=n;
        }
        else{
            *tail=n;
        }
        tail=n;
    }
    h=expandtokens(h);
    if(err()!=0){
        return 0;
    }
    set(80,h);
    set(88,0);
    int v=expression(1,1,0);
    if(st(80)!=0){
        return bad(11);
    }
    return v!=0;
}
int header(int t,int requester){
    int h=t;
    int delimiter=0;
    int p=0;
    int n=0;
    if(tk(t)!=261){
        t=expandtokens(slice(t,0));
    }
    if(err()!=0){
        return 0;
    }
    if((tk(t)==261)|(tk(t)==258)){
        if(nx(t)!=0){
            return bad(8);
        }
        delimiter=ch(t,0);
if((delimiter!=34)&(delimiter!=60)){return bad(8);}
        p=*(t+8)+1;
        n=*(t+16)-2;
    }
    else{
        if(tk(t)!=60){
            return bad(8);
        }
        delimiter=60;
        t=nx(t);
        int q=t;
        while((q!=0)&(tk(q)!=62)&(err()==0)){
            tick(1);
            n=n+*(q+40)+*(q+16);
            if(n>man(168)){
                return bad(8);
            }
            q=nx(q);
        }
        if((tk(q)!=62)|(nx(q)!=0)){
            return bad(8);
        }
        n=n+*(q+40);
        if(n>man(168)){return bad(8);}
        p=take(n+8);
        if(p==0){
            return 0;
        }
        int used=0;
        while(t!=q){
            cp(p+used,*(t+32),*(t+40));
            used=used+*(t+40);
            cp(p+used,*(t+8),*(t+16));
            used=used+*(t+16);
            t=nx(t);
        }
        cp(p+used,*(q+32),*(q+40));
    }
    if((n<=0)|(n>man(168))){
        return bad(8);
    }
    int i=0;
    int found=0-1;
    while((i<man(152))&(err()==0)){
        tick(1);
        int binding=man(144)+i*40;
        if((*binding==requester)&(*(binding+8)==delimiter)){
            if(same(p,n,*(binding+16),*(binding+24))==1){
                if(found>=0){
                    return bad(3);
                }
                found=*(binding+32);
            }
        }
        i=i+1;
    }
    if(found<0){
        spot(h);
        return bad(2);
    }
    return file(found);
}
int flush(int h){
    if(h==0){
        return 1;
    }
    int mark=st(0);
    int out=expandtokens(slice(h,0));
    if(err()==0){
        output(out);
    }
    set(0,mark);
    return err()==0;
}
int file(int idx){
    if(st(64)>=man(112)){
        return bad(5);
    }
    set(64,st(64)+1);
    int tokens=lexfile(idx);
    int frames=take(man(120)*32);
    if(frames==0){
        set(64,st(64)-1);
        return 0;
    }
    int depth=0;
    int active=1;
    int t=tokens;
    int label=keepname(namep(idx),namen(idx));
    int labeln=namen(idx);
    int anchor=1;
    int logical=1;
    int block=0;
    int blocktail=0;
    while((t!=0)&(err()==0)){
        spot(t);
        tick(1);
        int end=t;
        while((end!=0)&(tk(end)!=10)&(err()==0)){
            tick(1);
            end=nx(end);
        }
        int after=nx(end);
        t=slice(t,after);
        end=last(t);
        int loc=t;
        while((loc!=0)&(err()==0)){
            int delta=*(loc+88)-anchor;
            if((delta<0)|(logical>((0-1)>>1)-delta)){bad(27);}
            else{*(loc+96)=logical+delta;*(loc+104)=label;*(loc+112)=labeln;}
            loc=nx(loc);tick(1);
        }
        if(err()!=0){set(64,st(64)-1);return 0;}
        spot(t);
        if(tk(t)==35){
            if(block!=0){
                flush(block);
                block=0;
                blocktail=0;
            }
            spot(t);
    int d=nx(t);
            int args=nx(d);
            int copy=slice(args,end);
            int key=0;
            int k=1;
            while(k<=14){
                if(kw(d,k)==1){
                    key=k;
                }
                k=k+1;
            }
            if((key>=2)&(key<=7)){
                if((key==2)|(key==3)|(key==4)){
                    if(depth>=man(120)){
                        bad(19);
                    }
                    else{
                        int yes=0;
                        if(active!=0){
                            if(key==2){
                                yes=condition(copy);
                            }
                            else{
                                if((tk(copy)!=256)|(nx(copy)!=0)){
                                    bad(10);
                                }
                                else{
                                    yes=(lookup(copy)!=0)|(builtin(copy)!=0);
                                    if(key==4){
                                        yes=yes==0;
                                    }
                                }
                            }
                        }
                        int frame=frames+depth*32;
                        *frame=active;
                        *(frame+8)=yes;
                        *(frame+16)=active&yes;
                        *(frame+24)=0;
                        active=*(frame+16);
                        depth=depth+1;
                    }
                }
                else{
                    if(depth==0){
                        bad(10);
                    }
                    else{
                        int frame1=frames+(depth-1)*32;
                        if(key==5){
                            if(*(frame1+24)!=0){
                                bad(10);
                            }
                            int yes1=0;
                            if((*frame1!=0)&(*(frame1+8)==0)&(err()==0)){
                                yes1=condition(copy);
                            }
                            active=*frame1&yes1;
                            *(frame1+16)=active;
                            *(frame1+8)=*(frame1+8)|yes1;
                        }
                        if(key==6){
                            if((copy!=0)|(*(frame1+24)!=0)){
                                bad(10);
                            }
                            active=*frame1&(*(frame1+8)==0);
                            *(frame1+8)=1;
                            *(frame1+24)=1;
                            *(frame1+16)=active;
                        }
                        if(key==7){
                            if(copy!=0){
                                bad(10);
                            }
                            active=*frame1;
                            depth=depth-1;
                        }
                    }
                }
            }
            else{
                if(active!=0){
                    if(key==12){
                        set(240,label);set(248,labeln);
                        int nextline=linecontrol(copy);
                        if(err()==0){
                            logical=nextline;anchor=*(end+88)+1;
                            label=st(240);labeln=st(248);
                        }
                    }
                    else{if(key==1){
                        header(copy,idx);
                    }
                    else{
                        if(key==8){
                            define(copy);
                        }
                        else{
                            if(key==9){
                                undef(copy);
                            }
                            else{
                                if(key==11){
                                    bad(22);
                                }
                                else{
                                    if(d!=end){
                                        bad(6);
                                    }
                                }
                            }
                        }
                    }}
                }
            }
            if(err()==0){
                int mr=mapbegin(t);
                if(err()==0){emit(10);mapend(mr);}
                set(120,0);
            }
        }
        else{
            if(active!=0){
                int line=t;
                if(line!=0){
                    if(block==0){
                        block=line;
                    }
                    else{
                        *blocktail=line;
                    }
                    blocktail=last(line);
                }
            }
        }
        t=after;
    }
    if(err()==0){
        flush(block);
    }
    if(depth!=0){
        bad(10);
    }
    set(64,st(64)-1);
    return err()==0;
}
int manifestok(){
    if(man(72)!=141){
        return 0;
    }
    if((man(0)<=0)|(man(0)>man(176))|(man(8)<=0)|(man(16)<=0)|(man(24)<=0)|(man(24)>man(168))){
        return 0;
    }
    if((man(32)<=0)|(man(40)<=0)|(man(48)<=0)|(man(56)<512)|(man(64)<=0)){
        return 0;
    }
    if((man(184)<=0)|(man(192)<=0)|(man(192)>((0-1)>>1)/64)|(man(200)<=0)|(man(208)<=0)){return 0;}
    int i=80;
    while(i<=136){
        if(man(i)<=0){
            return 0;
        }
        i=i+8;
    }
    if((man(152)<0)|(man(168)<=0)|(man(176)<=0)|(man(96)>(man(56)-512)/16)|(man(120)>man(56)/32)){
        return 0;
    }
    if((man(152)>0)&(man(144)<=0)){
        return 0;
    }
    int bytes=0;
    i=0;
    while(i<man(0)){
        if((srcp(i)<=0)|(srcn(i)<0)|(namep(i)<=0)|(namen(i)<=0)|(namen(i)>man(168))){
            return 0;
        }
        if(srcn(i)>man(80)-bytes){
            return 0;
        }
        bytes=bytes+srcn(i);
        i=i+1;
    }
    if((man(160)<0)|(man(160)>man(0))){
        return 0;
    }
    i=0;
    while(i<man(152)){
        int b=man(144)+i*40;
        if((*b<0)|(*b>=man(0))|(*(b+32)<0)|(*(b+32)>=man(0))|(*(b+16)<=0)|(*(b+24)<=0)|(*(b+24)>man(168))){
            return 0;
        }
        if((*(b+8)!=34)&(*(b+8)!=60)){
            return 0;
        }
        i=i+1;
    }
    return 1;
}
int main(){
    int r=man(64);
    *r=1;
    *(r+8)=0;
    if(manifestok()==0){
        return 1;
    }
    int i=0;
    while(i<512){
        *(wsp()+i)=0;
        i=i+8;
    }
    set(0,512);
    set(16,man(136));
    set(104,0-1);
    set(112,0);
    set(128,0-1);
    set(48,man(96)*2+1);
    int table=take(st(48)*8);
    set(40,table);
    int cache=take(man(0)*32);
    set(56,cache);
    if(err()==0){
        i=0;
        while(i<st(48)*8){
            *(table+i)=0;
            i=i+8;
        }
        i=0;
        while(i<man(0)*32){
            *(cache+i)=0;
            i=i+8;
        }
    }
    int root=0-1;
    i=0;
    while((i<man(0))&(err()==0)){
        if(same(namep(i),namen(i),man(16),man(24))==1){
            if(root>=0){
                bad(1);
            }
            root=i;
        }
        i=i+1;
    }
    if(root<0){
        bad(1);
    }
    if((man(160)!=0)&(err()==0)){
        set(200,1);
        file(man(160)-1);
        set(200,0);
        *(r+8)=0;
        set(256,0);
        set(120,0);
    }
    if(err()==0){
        file(root);
    }
    *r=err();
    *(r+16)=st(104);
    *(r+24)=st(112);
    *(r+32)=man(136)-st(16);
    *(r+40)=st(144);
    *(r+48)=st(256);
    *(r+56)=st(264);
    *(r+64)=st(272);*(r+72)=st(280);*(r+80)=st(288);*(r+88)=st(296);
    return err();
}
int kw(int t,int code){
    if(t==0){
        return 0;
    }
    if(code==1){
        if(*(t+16)!=7){
            return 0;
        }
        return(ch(t,0)==105)&(ch(t,1)==110)&(ch(t,2)==99)&(ch(t,3)==108)&(ch(t,4)==117)&(ch(t,5)==100)&(ch(t,6)==101);
    }
    if(code==2){
        if(*(t+16)!=2){
            return 0;
        }
        return(ch(t,0)==105)&(ch(t,1)==102);
    }
    if(code==3){
        if(*(t+16)!=5){
            return 0;
        }
        return(ch(t,0)==105)&(ch(t,1)==102)&(ch(t,2)==100)&(ch(t,3)==101)&(ch(t,4)==102);
    }
    if(code==4){
        if(*(t+16)!=6){
            return 0;
        }
        return(ch(t,0)==105)&(ch(t,1)==102)&(ch(t,2)==110)&(ch(t,3)==100)&(ch(t,4)==101)&(ch(t,5)==102);
    }
    if(code==5){
        if(*(t+16)!=4){
            return 0;
        }
        return(ch(t,0)==101)&(ch(t,1)==108)&(ch(t,2)==105)&(ch(t,3)==102);
    }
    if(code==6){
        if(*(t+16)!=4){
            return 0;
        }
        return(ch(t,0)==101)&(ch(t,1)==108)&(ch(t,2)==115)&(ch(t,3)==101);
    }
    if(code==7){
        if(*(t+16)!=5){
            return 0;
        }
        return(ch(t,0)==101)&(ch(t,1)==110)&(ch(t,2)==100)&(ch(t,3)==105)&(ch(t,4)==102);
    }
    if(code==8){
        if(*(t+16)!=6){
            return 0;
        }
        return(ch(t,0)==100)&(ch(t,1)==101)&(ch(t,2)==102)&(ch(t,3)==105)&(ch(t,4)==110)&(ch(t,5)==101);
    }
    if(code==9){
        if(*(t+16)!=5){
            return 0;
        }
        return(ch(t,0)==117)&(ch(t,1)==110)&(ch(t,2)==100)&(ch(t,3)==101)&(ch(t,4)==102);
    }
    if(code==10){
        if(*(t+16)!=7){
            return 0;
        }
        return(ch(t,0)==100)&(ch(t,1)==101)&(ch(t,2)==102)&(ch(t,3)==105)&(ch(t,4)==110)&(ch(t,5)==101)&(ch(t,6)==100);
    }
    if(code==11){
        if(*(t+16)!=5){
            return 0;
        }
        return(ch(t,0)==101)&(ch(t,1)==114)&(ch(t,2)==114)&(ch(t,3)==111)&(ch(t,4)==114);
    }
    if(code==12){
        if(*(t+16)!=4){
            return 0;
        }
        return(ch(t,0)==108)&(ch(t,1)==105)&(ch(t,2)==110)&(ch(t,3)==101);
    }
    if(code==13){
        if(*(t+16)!=6){
            return 0;
        }
        return(ch(t,0)==112)&(ch(t,1)==114)&(ch(t,2)==97)&(ch(t,3)==103)&(ch(t,4)==109)&(ch(t,5)==97);
    }
    if(code==14){
        if(*(t+16)!=7){
            return 0;
        }
        return(ch(t,0)==119)&(ch(t,1)==97)&(ch(t,2)==114)&(ch(t,3)==110)&(ch(t,4)==105)&(ch(t,5)==110)&(ch(t,6)==103);
    }
    if(code==15){
        if(*(t+16)!=11){
            return 0;
        }
        return(ch(t,0)==95)&(ch(t,1)==95)&(ch(t,2)==86)&(ch(t,3)==65)&(ch(t,4)==95)&(ch(t,5)==65)&(ch(t,6)==82)&(ch(t,7)==71)&(ch(t,8)==83)&(ch(t,9)==95)&(ch(t,10)==95);
    }
    if(code==16){
        if(*(t+16)!=10){
            return 0;
        }
        return(ch(t,0)==95)&(ch(t,1)==95)&(ch(t,2)==86)&(ch(t,3)==65)&(ch(t,4)==95)&(ch(t,5)==79)&(ch(t,6)==80)&(ch(t,7)==84)&(ch(t,8)==95)&(ch(t,9)==95);
    }
    return 0;
}
int vaparam(int t){
    int p=take(16);
    if(p==0){
        return 0;
    }
    wb(p+0,95);
    wb(p+1,95);
    wb(p+2,86);
    wb(p+3,65);
    wb(p+4,95);
    wb(p+5,65);
    wb(p+6,82);
    wb(p+7,71);
    wb(p+8,83);
    wb(p+9,95);
    wb(p+10,95);
    int n=node(p,11,256);
    if(n!=0){
        *(n+64)=*(t+64);
        *(n+72)=*(t+72);
    }
    return n;
}
int cmstep(int mode,int ch,int next){
    if((9<=mode)|(ch==0)|((ch==92)&((next==10)|(next==13)))){
        return 9;
    }
    if(mode==0){
        if((ch==47)&(next==42)){
            return 8;
        }
        if((ch==47)&(next==47)){
            return 5;
        }
        if(ch==34){
            return 1;
        }
        if(ch==39){
            return 2;
        }
        return 0;
    }
    if(mode==1){
        if((ch==10)|(ch==13)){
            return 9;
        }
        if(ch==92){
            return 3;
        }
        if(ch==34){
            return 0;
        }
        return 1;
    }
    if(mode==2){
        if((ch==10)|(ch==13)){
            return 9;
        }
        if(ch==92){
            return 4;
        }
        if(ch==39){
            return 0;
        }
        return 2;
    }
    if(mode==3){
        if((ch==10)|(ch==13)){
            return 9;
        }
        return 1;
    }
    if(mode==4){
        if((ch==10)|(ch==13)){
            return 9;
        }
        return 2;
    }
    if(mode==5){
        if((ch==10)|(ch==13)){
            return 0;
        }
        return 5;
    }
    if(mode==8){
        return 6;
    }
    if((mode==7)&(ch==47)){
        return 0;
    }
    if(ch==42){
        return 7;
    }
    return 6;
}
int cmbyte(int mode,int ch,int next){
    if((ch==10)|(ch==13)){
        return ch;
    }
    if((5<=mode)&(mode<=8)){
        return 32;
    }
    if((mode==0)&(ch==47)&((next==42)|(next==47))){
        return 32;
    }
    return ch;
}
int cmfinish(int mode){
    if((mode==0)|(mode==5)){
        return 1;
    }
    return 0;
}

int keepname(int p,int n){
    if((n<0)|(n>man(184)-st(264))){return bad(26);}
    int at=st(264);
    if(cp(man(208)+at,p,n)==0){return 0;}
    set(264,at+n);
    return at;
}
int mapbegin(int t){
    if((err()!=0)|(st(200)!=0)){return 0;}
    if(st(256)>=man(192)){return bad(25);}
    if(tick(1)==0){return 0;}
    int r=man(200)+st(256)*64;
    int at=*(man(64)+8);
    *r=at;*(r+8)=at;*(r+16)=*(t+72);*(r+24)=*(t+64);
    *(r+32)=*(t+88);*(r+40)=*(t+96);
    *(r+48)=*(t+104);*(r+56)=*(t+112);
    set(256,st(256)+1);
    return r;
}
int mapend(int r){
    if(r!=0){
        *(r+8)=*(man(64)+8);
        if(*(r+8)==*r){set(256,st(256)-1);}
    }
    return 0;
}
int builtin(int t){
    if(t==0){return 0;}
    if((tk(t)==256)&(*(t+16)==19)){
        if((ch(t,0)==95)&(ch(t,1)==95)&(ch(t,2)==65)&(ch(t,3)==78)&(ch(t,4)==75)&(ch(t,5)==65)&(ch(t,6)==95)&(ch(t,7)==67)&(ch(t,8)==50)&(ch(t,9)==51)&(ch(t,10)==95)&(ch(t,11)==83)&(ch(t,12)==69)&(ch(t,13)==65)&(ch(t,14)==82)&(ch(t,15)==67)&(ch(t,16)==72)&(ch(t,17)==95)&(ch(t,18)==95)){return 3;}
    }
    if((tk(t)!=256)|(*(t+16)!=8)){return 0;}
    if((ch(t,0)!=95)|(ch(t,1)!=95)|(ch(t,6)!=95)|(ch(t,7)!=95)){return 0;}
    if((ch(t,2)==76)&(ch(t,3)==73)&(ch(t,4)==78)&(ch(t,5)==69)){return 1;}
    if((ch(t,2)==70)&(ch(t,3)==73)&(ch(t,4)==76)&(ch(t,5)==69)){return 2;}
    return 0;
}
int builtinvalue(int t){
    spot(t);
    int which=builtin(t);
    int p=0;
    int n=0;
    int kind=257;
    int i=0;
    if(which==3){
        p=take(1);
        if(p==0){return t;}
        wb(p,49);n=1;
    }
    else{
    if(which==1){
        int v=*(t+96);
        if(v<=0){bad(27);return t;}
        p=take(24);
        if(p==0){return t;}
        while(v>0){wb(p+n,48+v%10);v=v/10;n=n+1;}
        while(i<n/2){int c=rb(p+i);wb(p+i,rb(p+n-1-i));wb(p+n-1-i,c);i=i+1;}
    }
    else{
        kind=258;
        int len=*(t+112);
        if(len>(((0-1)>>1)-2)/4){bad(16);return t;}
        int need=2;
        while((i<len)&(err()==0)){
            int c2=rb(man(208)+*(t+104)+i);
            int extra=1;
            if((c2==34)|(c2==92)){extra=2;}
            if((c2<32)|(c2>=127)){extra=4;}
            if(extra>man(88)-need){bad(16);return t;}
            need=need+extra;i=i+1;tick(1);
        }
        if(need>man(88)){bad(16);return t;}
        p=take(need);
        if(p==0){return t;}
        i=0;wb(p,34);n=1;
        while((i<len)&(err()==0)){
            int c1=rb(man(208)+*(t+104)+i);
            tick(1);
            if((c1==34)|(c1==92)){wb(p+n,92);n=n+1;wb(p+n,c1);n=n+1;}
            else{if((c1<32)|(c1>=127)){
                wb(p+n,92);wb(p+n+1,48+c1/64);wb(p+n+2,48+(c1/8)%8);wb(p+n+3,48+c1%8);n=n+4;
            }else{wb(p+n,c1);n=n+1;}}
            i=i+1;
        }
        wb(p+n,34);n=n+1;
    }
    }
    int result=node(p,n,kind);
    if(result==0){return t;}
    *(result+32)=*(t+32);*(result+40)=*(t+40);*(result+80)=1;
    return result;
}
int linedecimal(int t){
    if(tk(t)!=257){return 0;}
    int i=0;
    int n=0;
    while(i<*(t+16)){
        int c=ch(t,i);
        if((c<48)|(c>57)){return 0;}
        if(n>(((32767<<16)|65535)-(c-48))/10){return 0;}
        n=n*10+c-48;i=i+1;tick(1);
    }
    return n;
}
int lineput(int out,int at,int c){
    if(c==0){bad(24);return at;}
    if(out!=0){wb(out+at,c);}
    tick(1);
    return at+1;
}
int lineutf(int out,int at,int c){
    if(c<=127){return lineput(out,at,c);}
    if(c<=2047){at=lineput(out,at,192|(c>>6));}
    else{if(c<=65535){at=lineput(out,at,224|(c>>12));}
    else{at=lineput(out,at,240|(c>>18));at=lineput(out,at,128|((c>>12)&63));}
    at=lineput(out,at,128|((c>>6)&63));}
    return lineput(out,at,128|(c&63));
}

int linename(int t,int out){
    if((tk(t)!=258)|(ch(t,0)!=34)){return bad(24);}
    int i=1;int at=0;int c=0;int d=0;int n=0;int value=0;
    int width=0;int low=0;int high=0;
    while((i<*(t+16)-1)&(err()==0)){
        c=ch(t,i);i=i+1;
        if(c==92){
            c=ch(t,i);i=i+1;value=0-1;
            if((c==39)|(c==34)|(c==63)|(c==92)){value=c;}
            if(c==97){value=7;}if(c==98){value=8;}if(c==102){value=12;}
            if(c==110){value=10;}if(c==114){value=13;}if(c==116){value=9;}if(c==118){value=11;}
            if((48<=c)&(c<=55)){
                value=c-48;n=1;
                while((n<3)&(48<=ch(t,i))&(ch(t,i)<=55)){
                    value=value*8+ch(t,i)-48;i=i+1;n=n+1;
                }
                if(255<value){return bad(24);}
            }
            if(c==120){
                value=0;n=0;d=digit(ch(t,i));
                while((0<=d)&(err()==0)){
                    if(value>15){return bad(24);}
                    value=value*16+d;i=i+1;n=n+1;d=digit(ch(t,i));tick(1);
                }
                if(n==0){return bad(24);}
            }
            if((c==117)|(c==85)){
                width=4;if(c==85){width=8;}n=0;value=0;
                while(n<width){d=digit(ch(t,i));i=i+1;if(d<0){return bad(24);}value=value*16+d;n=n+1;}
                if((((17<<16)-1)<value)|((55296<=value)&(value<=57343))|((value<160)&(value!=36)&(value!=64)&(value!=96))){return bad(24);}
                at=lineutf(out,at,value);value=0-2;
            }
            if(value==0-1){return bad(24);}
            if(0<=value){at=lineput(out,at,value);}
        }
        else{
            if(128<=c){
                width=0;low=128;high=191;
                if((194<=c)&(c<=223)){width=1;}
                if((224<=c)&(c<=239)){width=2;if(c==224){low=160;}if(c==237){high=159;}}
                if((240<=c)&(c<=244)){width=3;if(c==240){low=144;}if(c==244){high=143;}}
                if(width==0){return bad(24);}
                at=lineput(out,at,c);n=0;
                while(n<width){d=ch(t,i);i=i+1;if((d<low)|(high<d)){return bad(24);}at=lineput(out,at,d);low=128;high=191;n=n+1;}
            }
            else{at=lineput(out,at,c);}
        }
    }
    if((i!=*(t+16)-1)|(ch(t,i)!=34)){return bad(24);}
    return at;
}
int linecontrol(int t){

    int n=linedecimal(t);
    int f=nx(t);
    int direct=(n!=0)&((f==0)|((tk(f)==258)&(ch(f,0)==34)&(nx(f)==0)));
    if(direct==0){t=expandtokens(t);n=linedecimal(t);f=nx(t);}
    if((n==0)|(err()!=0)){return bad(24);}
    if(f!=0){
        if((tk(f)!=258)|(ch(f,0)!=34)|(nx(f)!=0)){return bad(24);}
        int len=linename(f,0);
        if(err()!=0){return 0;}
        if(len>man(184)-st(264)){return bad(26);}
        int at=st(264);
        linename(f,man(208)+at);
        if(err()!=0){return 0;}
        set(264,at+len);set(240,at);set(248,len);
    }
    return n;
}

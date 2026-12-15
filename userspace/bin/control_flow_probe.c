/* TC138 combined real-guest probe. Each case contributes its exact result. */
/* for */
int cf_probe_0(){int s=0;for(int i=0;i<4;++i){if(i==2)continue;s+=i;}return s;}
/* omitted */
int cf_probe_1(){int i=0;for(;;){if(++i==4)break;}return i;}
/* do */
int cf_probe_2(){int i=0;do{++i;continue;}while(i<3);return i;}
/* do break */
int cf_probe_3(){int i=0;do{++i;break;}while(++i);return i;}
/* while */
int cf_probe_4(){int i=0;int s=0;while(i<4){i++;if(i==2)continue;s+=i;}return s;}
/* switch */
int cf_probe_5(){int n=2;int s=0;switch(n){default:s=9;break;case 1:s=1;case 2:s+=40;case 3:s+=2;break;}return s;}
/* nested */
int cf_probe_6(){int s=0;for(int i=0;i<4;i++){switch(i){case 1:continue;case 2:break;default:s+=i;}s+=10;}return s;}
/* nested switch */
int cf_probe_7(){int s=0;switch(1){case 1:switch(2){case 2:s=40;break;}s+=2;break;default:s=9;}return s;}
/* conditional */
int cf_probe_8(){int i=0;int a=0?++i:42;return a+i;}
/* dead fault */
int cf_probe_9(){return 0?1/0:42;}
/* associativity */
int cf_probe_10(){int a=0;int b=0;int c=0;a=b=c=42;return a;}
/* comma */
int cf_probe_11(){int i=0;return (i=40,i+=2,i);}
/* conditional comma */
int cf_probe_12(){int a=0;return 1?(a=40,a+2):7;}
/* conditional nested */
int cf_probe_13(){return 1?0?7:42:8;}
/* postfix */
int cf_probe_14(){int i=41;int old=i++;return old+i-41;}
/* prefix */
int cf_probe_15(){int i=41;return ++i;}
/* decrement */
int cf_probe_16(){int i=44;int a=--i;int b=i--;return i;}
/* all updates */
int cf_probe_17(){unsigned a=42;a+=3;a-=1;a*=2;a/=4;a%=20;a<<=4;a>>=1;a|=32;a^=2;a&=42;return a;}
/* narrow */
int cf_probe_18(){unsigned char a=255;a+=2;return a;}
/* scope */
int cf_probe_19(){int i=42;for(int i=0;i<2;++i){}return i;}
/* case conversion */
int cf_probe_20(){unsigned n=-1;switch(n){case -1:return 42;default:return 0;}}
/* prefix following binary */
int cf_probe_21(){int i=40;return ++i+1;}
/* ICE conditional */
enum E{A=1?42:1/0};int cf_probe_22(){switch(42){case (0?1/0:A):return 42;default:return 0;}}
/* for comma */
int cf_probe_23(){int i=0;int j=0;for(i=0,j=40;i<2;i++,j++){}return j;}
/* sequenced updates */
int cf_probe_24(){int i=1;return (i++,i++,i+39);}
/* short circuit updates */
int cf_probe_25(){int i=0;int a=(++i)&&(++i);return i+40;}
/* conditional updates */
int cf_probe_26(){int i=0;return i++?i++:i+41;}
/* switch under loop */
int cf_probe_27(){int s=0;switch(2){for(int i=0;i<1;i++){case 2:s=42;break;}}return s;}
/* switch skipped declaration then store */
int cf_probe_28(){int r=0;switch(2){int x=9;case 2:x=42;r=x;break;}return r;}
/* comma in subscript */
int cf_probe_29(){int a[2];int i=0;a[(i=1,i)]=42;return a[1];}
/* protected 0 */
struct CF_30{int a;};int cf_probe_30(){const struct CF_30 a={42};struct CF_30 b={7};struct CF_30 c=1?a:b;return c.a;}
/* protected 1 */
struct CF_31{int a;};int cf_probe_31(){struct CF_31 a={40};struct CF_31 b={42};return (1?b:a).a;}
/* protected 2 */
int cf_probe_32(){int a[3]={1,2,42};int *p=a;p+=2;--p;p++;return *p;}
/* protected 3 */
struct CF_33{int a;int b;int c;};int cf_probe_33(){struct CF_33 a[2]={{1,2,3},{40,41,42}};struct CF_33 *p=a;p++;return p->c;}
/* protected 4 */
int cf_probe_34(){int a=40;int b=42;int *p=0;p=1?&b:&a;return *p;}
/* protected 5 */
int cf_probe_35(){int a=42;const int *p=1?&a:0;return *p;}
/* protected 6 */
struct CF_36{int a;};int cf_probe_36(){struct CF_36 a={40};struct CF_36 b={42};struct CF_36 c=1?b:a;return c.a;}
/* protected 7 */
int f(){return 2;}int cf_probe_37(){int a[1]={40};int i=0;a[i++] += f();return a[0];}
int main(){
if(cf_probe_0()!=4){return 1;}
if(cf_probe_1()!=4){return 2;}
if(cf_probe_2()!=3){return 3;}
if(cf_probe_3()!=1){return 4;}
if(cf_probe_4()!=8){return 5;}
if(cf_probe_5()!=42){return 6;}
if(cf_probe_6()!=33){return 7;}
if(cf_probe_7()!=42){return 8;}
if(cf_probe_8()!=42){return 9;}
if(cf_probe_9()!=42){return 10;}
if(cf_probe_10()!=42){return 11;}
if(cf_probe_11()!=42){return 12;}
if(cf_probe_12()!=42){return 13;}
if(cf_probe_13()!=42){return 14;}
if(cf_probe_14()!=42){return 15;}
if(cf_probe_15()!=42){return 16;}
if(cf_probe_16()!=42){return 17;}
if(cf_probe_17()!=34){return 18;}
if(cf_probe_18()!=1){return 19;}
if(cf_probe_19()!=42){return 20;}
if(cf_probe_20()!=42){return 21;}
if(cf_probe_21()!=42){return 22;}
if(cf_probe_22()!=42){return 23;}
if(cf_probe_23()!=42){return 24;}
if(cf_probe_24()!=42){return 25;}
if(cf_probe_25()!=42){return 26;}
if(cf_probe_26()!=42){return 27;}
if(cf_probe_27()!=42){return 28;}
if(cf_probe_28()!=42){return 29;}
if(cf_probe_29()!=42){return 30;}
if(cf_probe_30()!=42){return 31;}
if(cf_probe_31()!=42){return 32;}
if(cf_probe_32()!=42){return 33;}
if(cf_probe_33()!=42){return 34;}
if(cf_probe_34()!=42){return 35;}
if(cf_probe_35()!=42){return 36;}
if(cf_probe_36()!=42){return 37;}
if(cf_probe_37()!=42){return 38;}
return 42;
}

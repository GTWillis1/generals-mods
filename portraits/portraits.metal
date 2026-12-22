// Two faceless generals, modelled with distance fields. WHO 0: drone general (USA). WHO 1: tank general (GLA).
#include <metal_stdlib>
using namespace metal;
static float2 rot(float2 p,float a){float c=cos(a),s=sin(a);return float2(c*p.x-s*p.y,s*p.x+c*p.y);}
static float hash(float3 p){p=fract(p*0.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
static float noise(float3 x){float3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(hash(i),hash(i+float3(1,0,0)),f.x),mix(hash(i+float3(0,1,0)),hash(i+float3(1,1,0)),f.x),f.y),mix(mix(hash(i+float3(0,0,1)),hash(i+float3(1,0,1)),f.x),mix(hash(i+float3(0,1,1)),hash(i+float3(1,1,1)),f.x),f.y),f.z);}
static float fbm(float3 p){float a=.5,s=0;for(int i=0;i<5;i++){s+=a*noise(p);p=p*2.03+7.1;a*=.5;}return s;}
static float ell(float3 p,float3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
static float box(float3 p,float3 b,float r){float3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
static float cap(float3 p,float3 a,float3 b,float r){float3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-r;}
static float cyl(float3 p,float r,float h,float e){float2 d=float2(length(p.xz)-r+e,abs(p.y)-h+e);return min(max(d.x,d.y),0.)+length(max(d,0.))-e;} // axis y
static float cylz(float3 p,float r,float h,float e){return cyl(p.xzy,r,h,e);}
static float tor(float3 p,float R,float r){return length(float2(length(p.xz)-R,p.y))-r;}
static float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
static float smax(float a,float b,float k){return -smin(-a,-b,k);}
static float star(float2 p,float r){const float2 k1=float2(.809016994,-.587785252),k2=float2(-k1.x,k1.y);p.x=abs(p.x);p-=2.*max(dot(k1,p),0.)*k1;p-=2.*max(dot(k2,p),0.)*k2;p.x=abs(p.x);p.y-=r;float2 ba=.42*float2(-k1.y,k1.x)-float2(0,1);float h=clamp(dot(p,ba)/dot(ba,ba),0.,r);return length(p-ba*h)*sign(p.y*ba.x-p.x*ba.y);}
struct H{float d;int m;};
static H U(H a,float d,int m){return d<a.d?H{d,m}:a;}
enum{CLOTH=1,PAINT,DARK,GOLD,GLOW,SILVER,BLACKGLOSS,CAPC,WHITE,LEATHER,SCARF,GLASS,BRASS,RUST,CAMO,STRAP,FAR};
static float3 bodyP(float3 p){p.xz=rot(p.xz,WHO==0?.30:-.28);return p;}
static float3 headP(float3 p){p-=float3(0,-.15,0);p.xz=rot(p.xz,WHO==0?.42:-.40);p.yz=rot(p.yz,WHO==0?.02:-.05);return p+float3(0,.15,0);}
static float torso(float3 p){float d=box(p-float3(0,-3.05,0),float3(1.3,1.35,.62),.5);float3 q=p;q.x=abs(q.x);
 d=smin(d,ell(q-float3(1.27,-2.2,-.02),float3(.62,.58,.60)),.35);d=smin(d,cap(q,float3(1.55,-2.4,0),float3(1.85,-4.2,.1),.5),.25);
 return smin(d,cap(q,float3(0,-1.55,-.08),float3(1.15,-1.95,-.05),.36),.35);}
static float lapelV(float3 p){return abs(p.x)-(p.y+3.55)*.235;} // <0 inside the shirt opening
static float farThing(float3 p){float d=1e5;
#if WHO==0
 float3 c[4]={float3(-4.6,1.7,-13),float3(4.9,2.5,-17),float3(5.2,-.1,-12),float3(-7.6,3.7,-24)};
 for(int i=0;i<4;i++){float3 q=p-c[i];q.xz=rot(q.xz,i%2?.75:-.75);q.xy=rot(q.xy,i%2?.16:-.14);
  float b=ell(q,float3(.2,.2,1.05));b=smin(b,ell(q-float3(0,.12,.75),float3(.21,.21,.38)),.15);b=min(b,box(q-float3(0,.05,0),float3(1.9,.03,.17),.03));
  float3 t=q-float3(0,.0,-.95);t.x=abs(t.x);t.xy=rot(t.xy,-.7);b=min(b,box(t-float3(.3,0,0),float3(.35,.025,.13),.02));float3 w=q;w.x=abs(w.x)-.75;b=min(b,ell(w-float3(0,-.12,.05),float3(.07,.07,.35)));d=min(d,b);}
#else
 float3 c[2]={float3(-3.95,-2.5,-12),float3(4.6,-2.95,-14)};
 for(int i=0;i<2;i++){float3 q=p-c[i];q.xz=rot(q.xz,i?-.9:.9);float b=box(q,float3(.95,.3,1.6),.1);b=min(b,box(q-float3(0,.4,-.1),float3(.75,.18,1.3),.1));
  b=min(b,ell(q-float3(0,.72,-.15),float3(.7,.36,.8)));b=min(b,cap(q,float3(0,.8,.4),float3(0,.95,2.6),.075));b=min(b,cap(q,float3(.4,.9,-.5),float3(.42,2.1,-.7),.02));d=min(d,b);}
#endif
 return d;}
static H map(float3 p){H r={1e5,0};float3 b=bodyP(p),h=headP(p);float3 bx=float3(abs(b.x),b.yz),hx=float3(abs(h.x),h.yz);
 float T=torso(b);
#if WHO==0
 float v=lapelV(b);float front=smoothstep(.1,.3,b.z);
 float lap=smoothstep(.02,.0,abs(v-.17)-.17-.10*smoothstep(-2.75,-2.4,b.y)*step(b.y,-2.3))*front*smoothstep(-3.6,-3.4,b.y);
 float cl=T-.045*lap+.05*smoothstep(0.02,-.02,v)*front; cl+=.012*sin(b.y*7.+b.x*4.+4.*noise(b*2.))*smoothstep(.9,1.5,bx.x);
 r=U(r,cl,CLOTH);
 r=U(r,max(tor((b-float3(0,-1.42,0))*float3(1,.5,1),.40,.055),-b.y-1.7),WHITE);
 r=U(r,cap(b,float3(0,-1.7,.50),float3(0,-3.4,.66),.085)-.05*smoothstep(-1.75,-2.6,b.y),DARK);
 // shoulder boards
 float3 e=bx-float3(1.03,-1.47,.10);e.xy=rot(e.xy,.36);e.yz=rot(e.yz,-.22);float eb=box(e,float3(.52,.055,.21),.05);r=U(r,eb,CLOTH);r=U(r,box(e,float3(.535,.035,.225),.03),GOLD);
 float st=1e5;for(int i=0;i<4;i++)st=min(st,star((e-float3(-.33+.22*i,0,0)).xz.yx,.095));r=U(r,max(st,abs(e.y-.065)-.03)-.004,SILVER);
 // ribbons, buttons
 float3 rb=b-float3(.78,-2.62,0);r=U(r,max(max(abs(rb.x)-.37,abs(rb.y)-.17),T-.085),PAINT+100);
 for(int i=0;i<2;i++)r=U(r,length(b-float3(.0,-3.55-.4*i,.72))-.07,GOLD);
 // neck
 float nk=cyl(b-float3(0,-1.25,0),.30+.03*sin(b.y*42.),.5,.02);r=U(r,nk,DARK);r=U(r,cap(bx,float3(.36,-1.6,.12),float3(.30,-.75,.14),.055),SILVER);
 // head
 float w=.62-.16*smoothstep(-.2,-.85,h.y);float hd=box(h-float3(0,-.16,0),float3(w,.72,.60),.30);hd=smin(hd,ell(h-float3(0,.15,-.08),float3(.70,.66,.74)),.2);
 float jaw=box(h-float3(0,-.70,.12),float3(.40,.17,.52),.1);hd=smin(hd,jaw,.06);
 float slot=box(h-float3(0,.02,.66),float3(.50,.235,.20),.12);hd=smax(hd,-slot,.03);
 float seam=min(abs(h.y+.42),max(abs(hx.x-.44),h.y-.0));hd+=.018*smoothstep(.018,.0,seam);
 r=U(r,hd,PAINT);r=U(r,box(h-float3(0,.02,.40),float3(.5,.23,.09),.05),BLACKGLOSS);
 float3 ey=h-float3(0,.02,.55);r=U(r,max(cylz(ey,.225,.12,.03),-cylz(ey-float3(0,0,.1),.165,.1,.01)),DARK);r=U(r,ell(ey-float3(0,0,.03),float3(.165,.165,.09)),GLOW);
 for(int i=0;i<2;i++)r=U(r,length(hx-float3(.36,.02+(i?.075:-.075),.49))-.035,i?GOLD:SILVER);
 for(int i=0;i<4;i++)r=U(r,box(h-float3(0,-.60-.065*i,.64),float3(.24-.02*i,.016,.04),.01),DARK);
 float3 er=hx-float3(.70,-.05,-.02);r=U(r,cyl(er.yxz,.25,.09,.03),DARK);r=U(r,cyl((er-float3(.07,0,0)).yxz,.17,.06,.02),PAINT);
 r=U(r,cap(h,float3(-.80,.05,-.05),float3(-.92,1.15,-.25),.018),SILVER);
 // officer's cap
 float3 k=h-float3(0,.62,0);k.yz=rot(k.yz,.13);
 float crown=ell(k-float3(0,.44,.02),float3(1.16,.27,1.12));crown=smin(crown,cyl(k-float3(0,.2,0),.80,.2,.05),.28);float pk=ell(k-float3(0,.52,.62),float3(.62,.30,.42));crown=smin(crown,pk,.3);
 crown+=.008*sin(atan2(k.x,k.z)*9.+3.*noise(k*3.));r=U(r,crown,CAPC);r=U(r,tor(k-float3(0,.44,.02),1.145,.022),DARK);
 r=U(r,cyl(k-float3(0,.03,0),.815,.115,.02),BLACKGLOSS);
 float3 br=k-float3(0,-.10,.55);br.yz=rot(br.yz,.42);float bm=max(ell(br,float3(.80,.055,.60)),-(length(k.xz)-.77));r=U(r,bm,BLACKGLOSS);
 float edge=max(abs(length(br.xz/float2(.80,.60))-.93)-.045,abs(br.y+.01)-.045);edge=max(edge,-(length(k.xz)-.80));r=U(r,edge*.6,GOLD);
 r=U(r,max(tor(k-float3(0,-.04,0),.83,.032),-k.z+.1),GOLD);r=U(r,length(float3(abs(k.x),k.yz)-float3(.80,-.04,.16))-.055,GOLD);
 float3 bd=k-float3(0,.42,1.20);bd.yz=rot(bd.yz,-.02);bd/=1.15;float gear=length(bd.xy)-.185-.022*smoothstep(-.2,.2,sin(atan2(bd.y,bd.x)*12.));gear=max(gear,abs(bd.z)-.05);r=U(r,gear*.9,GOLD);r=U(r,max(star(bd.xy,.145),abs(bd.z-.05)-.03),SILVER);
 float3 wg=float3(abs(bd.x),bd.yz);float fe=1e5;for(int i=0;i<3;i++)fe=min(fe,ell(float3(rot(wg.xy-float2(.31,.0-.07*i),-.25),wg.z+.04+.22*wg.x),float3(.20-.035*i,.034,.05)));r=U(r,fe,GOLD);
#else
 float fold=.035*sin(b.y*9.+5.*noise(b*1.6)+bx.x*5.)*smoothstep(-1.6,-2.4,b.y)+.05*(fbm(b*2.5)-.5);r=U(r,T+fold-.03,CAMO);
 float3 co=bx-float3(.42,-1.98,.48);co.xy=rot(co.xy,-.55);r=U(r,box(co,float3(.20,.42,.10),.07)+fold*.4,CAMO);
 r=U(r,max(max(abs(bx.x-.9)-.36,abs(b.y+3.35)-.34),T-.075)-.02,CAMO);r=U(r,max(max(abs(bx.x-.9)-.38,abs(b.y+3.02)-.09-.05*(1.-min(1.,abs(bx.x-.9)*3.))),T-.12)-.015,CAMO);r=U(r,length(bx-float3(.9,-3.06,.80))-.045,BRASS);
 // bandolier of shells from one shoulder to the other hip
 float3 a0=float3(1.05,-1.55,.35),a1=float3(-1.15,-4.2,.72);float3 dir=normalize(a1-a0);float t=dot(b-a0,dir);float3 side=normalize(cross(dir,float3(0,0,1)));float s=dot(b-a0,side);
 r=U(r,max(max(abs(s)-.17,T-.085),-b.z)-.015,STRAP);float id=clamp(round(t/.205),0.,15.);float3 c=a0+dir*id*.205;
 float zf=.70-.0*c.x;float lt=t-id*.205;float ss=s;float zc=T-.13;float shell=length(float2(lt,zc))-.072*(ss>.12?max(.15,1.-(ss-.12)*4.2):1.);shell=max(max(shell,abs(ss+.02)-.33),-b.z);r=U(r,shell*.7,BRASS);
 r=U(r,max(max(length(float2(abs(lt)-.0,zc))-.09,abs(ss)-.05),-b.z)*.8,STRAP);
 // scrap plates bolted to one shoulder
 for(int i=0;i<3;i++){float3 q=b-float3(-1.50-.07*i,-1.62-.40*i,.12);q.xy=rot(q.xy,-.30-.22*i);float pl=abs(ell(q-float3(0,-.35,0),float3(.92-.02*i,.80,1.02)))-.035;pl=max(pl,-(q.y+.02));pl=max(pl,abs(q.z)-.98);pl+=.02*noise(q*6.);r=U(r,pl*.8,RUST);
  for(int j=-1;j<=1;j++){float an=.75*j;float3 bp=float3(-.0+.0,-.35,0)+float3(-.62,.55*cos(an),.86*sin(an));r=U(r,length(q-bp)-.05,SILVER);} }
 // scarf round neck and lower face
 float wv=.05*sin(h.y*13.+h.x*3.5+5.*noise(h*1.7))+.045*(fbm(h*4.)-.5);
 float sc=ell(h-float3(0,-.50,.10),float3(.71,.66,.80));sc=smin(sc,ell(h-float3(0,-.36,.66),float3(.24,.30,.26)),.3);
 float3 n1=b-float3(0,-1.28,.06);n1.xy=rot(n1.xy,.13);n1.yz=rot(n1.yz,.18);float3 n2=b-float3(0,-1.56,.10);n2.xy=rot(n2.xy,-.16);n2.yz=rot(n2.yz,.22);
 float nk=min(tor(n1,.55,.235),tor(n2,.68,.25));float wn=.045*sin(atan2(b.x,b.z)*4.+b.y*17.+4.*noise(b*2.));sc=smin(sc+wv,nk+wn,.12);
 float3 tl=b-float3(-.34,-2.35,.78);tl.xy=rot(tl.xy,.16);float tail=box(tl,float3(.24-.06*tl.y,.62,.06),.05)+.03*sin(tl.x*22.+2.*noise(tl*3.));sc=smin(sc,tail,.15);r=U(r,sc*.8,SCARF);
 // padded tank helmet
 float he=ell(h-float3(0,.20,-.06),float3(.86,.88,.95));float cut=box(h-float3(0,-.42,.85),float3(.60,.62,.62),.25);he=smax(he,-cut,.08);
 float rd=1e5;for(int i=-1;i<=1;i++){float3 q=h-float3(.40*i,.20,-.06);float R=i?.88:.96;float g=length(float2(length(q.yz)-R*(i?.93:.99),q.x))-.105;rd=min(rd,max(g,-(h.y-.42)));}
 he=smin(he,rd,.05);float brow=length(float2(length((h-float3(0,.44,-.06)).xz*float2(1.08,.97))-.90,(h.y-.44)*.8))-.10;brow=max(brow,-(h.z-.0));he=smin(he,brow,.04);
 float ear=ell(hx-float3(.83,-.12,-.02),float3(.17,.36,.32));he=smin(he,ear,.08);he+=.012*(fbm(h*9.)-.5);r=U(r,he,LEATHER);r=U(r,cyl((hx-float3(.99,-.10,0)).yxz,.13,.035,.02),DARK);
 r=U(r,cap(hx,float3(.84,-.3,.2),float3(.55,-1.02,.36),.05),STRAP);
 // goggles
 float3 g=hx-float3(.325,.08,.77);g.xz=rot(g.xz,-.22);r=U(r,max(cylz(g,.315,.13,.04),-cylz(g-float3(0,0,.12),.25,.12,.01)),BRASS);r=U(r,ell(g-float3(0,0,.03),float3(.27,.27,.09)),GLASS);
 r=U(r,ell(hx-float3(.33,.05,.60),float3(.42,.37,.20))+.01*sin(h.y*40.),DARK);r=U(r,cap(h,float3(-.10,.08,.90),float3(.10,.08,.90),.055),DARK);
 float gs=max(max(abs(ell(h-float3(0,.20,-.06),float3(.90,.92,.99)))-.035,abs(h.y-.10-.10*(1.-h.z))-.085),h.z-.72);r=U(r,gs*.8,STRAP);
#endif
 r.d*=.8;return r;}
static float3 sky(float3 d){float3 c;
#if WHO==0
 float y=d.y;c=mix(float3(.48,.72,.98),float3(.03,.15,.50),smoothstep(-.12,.36,y));float n=fbm(float3(d.x*5.,d.y*12.,1.3)+fbm(float3(d.xy*7.,4.))*.8);
 c=mix(c,float3(.97,.97,1.),smoothstep(.52,.82,n)*.85*smoothstep(-.2,.0,y));c+=float3(.35,.26,.12)*exp(-8.*length(d.xy-float2(.36,.0)));
 float m=-.10+.07*fbm(float3(d.x*6.,0,3))+.03*fbm(float3(d.x*24.,1,3));if(y<m+.03)c=mix(c,float3(.30,.42,.60)*(.8+.4*fbm(float3(d.xy*30.,1))),.85);float m2=-.165+.06*fbm(float3(d.x*8.,5,3));if(y<m2+.03)c=float3(.07,.15,.20)*(.6+.9*fbm(float3(d.xy*40.,1)));
#else
 float y=d.y;c=mix(float3(1.05,.50,.13),float3(.24,.19,.24),smoothstep(-.12,.34,y));c+=float3(1.,.62,.2)*1.1*exp(-7.*length((d.xy-float2(-.25,-.05))*float2(1,1.5)));
 float n=fbm(float3(d.x*4.,d.y*13.,2.)+fbm(float3(d.xy*6.,9.)));c=mix(c,float3(.98,.80,.55),smoothstep(.5,.85,n)*.6);
 for(int i=0;i<3;i++){float x0=i==0?-.27:(i==1?.25:.33);float up=max(0.,y+.14);float x=d.x-x0-up*(.22+.12*i)-.02*sin(up*20.+i);float w=.018+up*.26;float s=smoothstep(w*1.35,w*.3,abs(x)+.09*(fbm(float3(d.x*16.,(d.y-.1*i)*16.,i))-.5)*min(1.,up*6.));
  float sh=fbm(float3(d.xy*22.,i+5.));c=mix(c,mix(float3(.07,.055,.05),float3(.36,.25,.19),sh*sh*1.6),s*step(-.14,y)*smoothstep(.62,.2,up));if(i!=2)c+=float3(1.6,.6,.1)*exp(-60.*length(d.xy-float2(x0,-.125)));}
 float g=-.13+.02*fbm(float3(d.x*9.,0,1));if(y<g)c=mix(float3(.78,.52,.27),float3(.40,.26,.14),smoothstep(g,g-.12,y))*(.7+.6*fbm(float3(d.x*18.,d.y*70.,2)));
#endif
 return c;}
static float3 nrm(float3 p,float e){float2 k=float2(1,-1);return normalize(k.xyy*map(p+k.xyy*e).d+k.yyx*map(p+k.yyx*e).d+k.yxy*map(p+k.yxy*e).d+k.xxx*map(p+k.xxx*e).d);}
static float shadow(float3 o,float3 d){float r=1.,t=.03;for(int i=0;i<40;i++){float h=map(o+d*t).d;r=min(r,9.*h/t);t+=clamp(h,.02,.25);if(r<.01||t>5.)break;}r=clamp(r,0.,1.);return r*r*(3.-2.*r);}
static float ao(float3 p,float3 n){float o=0,s=1;for(int i=1;i<6;i++){float h=.05*i;o+=(h-map(p+n*h).d)*s;s*=.75;}return clamp(1.-1.5*o,0.,1.);}
static float ggx(float3 n,float3 v,float3 l,float a){float3 h=normalize(v+l);float nh=max(dot(n,h),0.),nl=max(dot(n,l),0.),nv=max(dot(n,v),.05);a*=a;float a2=a*a;float d=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.));float k=a*.5;return d*nl/(4.*(nl*(1.-k)+k)*(nv*(1.-k)+k));}
static float3 shade(float3 p,float3 rd,int m,float t){float3 b=bodyP(p),h=headP(p);float3 n=nrm(p,.0025);float3 alb=float3(.5);float ro=.7,me=0,bmp=0;float bs=20.;float3 em=0;
 if(m==CLOTH){alb=float3(.030,.050,.085);ro=.75;bmp=.12;bs=70.;if(lapelV(b)<0.&&b.z>.2&&b.y>-3.5){alb=float3(.75,.78,.82);}}
 else if(m==PAINT+100){float3 q=b-float3(.41,-2.79,0);int i=int(q.x/.185),j=int(q.y/.115);float u=fract(q.x/.185),v=fract(q.y/.115);float s=abs(u-.5);int c=(i*2+j*3)%5;float3 A=c==0?float3(.03,.10,.45):c==1?float3(.5,.03,.03):c==2?float3(.05,.28,.08):c==3?float3(.75,.42,.05):float3(.25,.05,.35);float3 B=c==0?float3(.8,.8,.75):c==1?float3(.85,.6,.08):c==2?float3(.75,.65,.4):c==3?float3(.08,.08,.1):float3(.7,.7,.75);alb=s>.36?A:s>.16?B:A;if(u<.05||v<.09)alb*=.15;ro=.6;}
 else if(m==PAINT){alb=float3(.46,.49,.51);ro=.34;me=.35;float w=fbm(h*7.);alb*=.75+.5*w;float sc=smoothstep(.66,.70,fbm(h*float3(5,16,5)));alb=mix(alb,float3(.16,.15,.14),sc*.7);ro+=.25*w;bmp=.05;if(abs(h.x+.33)<.045&&h.y<-.18&&h.y>-.40)alb=float3(.55,.05,.04);}
 else if(m==DARK){alb=float3(.035);ro=.42;me=.3;}
 else if(m==BLACKGLOSS){alb=float3(.012);ro=.13;}
 else if(m==CAPC){alb=float3(.028,.046,.080);ro=.8;bmp=.10;bs=70.;}
 else if(m==GOLD){alb=float3(1.,.68,.24);ro=.25;me=1;bmp=.15;bs=30.;}
 else if(m==SILVER){alb=float3(.86,.88,.92);ro=.25;me=1;}
 else if(m==WHITE){alb=float3(.78,.80,.84);ro=.7;}
 else if(m==GLOW){float3 e=h-float3(0,.02,.58);float r=length(e.xy);alb=float3(.03,0,0);ro=.08;em=float3(5.,.35,.12)*exp(-r*r*260.)+float3(1.6,.05,.02)*exp(-r*r*60.)+float3(.9,.04,.02)*smoothstep(.012,.0,abs(r-.115));}
 else if(m==LEATHER){float w=fbm(h*6.);alb=mix(float3(.085,.048,.026),float3(.20,.125,.07),w*w*1.7);ro=.42+.3*w;bmp=.35;bs=26.;}
 else if(m==SCARF){float3 q=length(h)<1.25?h:b;float2 u=float2(atan2(q.x,q.z+.0)*7.,q.y*8.5);u=rot(u,.5)+.5*float2(noise(q*4.),noise(q*4.+9.));float2 g=abs(fract(u)-.5);float ck=smoothstep(.30,.34,max(g.x,g.y))*smoothstep(.12,.2,abs(fract(u.x*2.+u.y*2.)-.5)+.12);alb=mix(float3(.62,.50,.34),float3(.23,.05,.035),ck*.85);alb*=.65+.6*fbm(q*5.);ro=.95;bmp=.3;bs=55.;}
 else if(m==GLASS){alb=float3(.02,.012,.006);ro=.06;}
 else if(m==BRASS){float w=fbm(b*9.);alb=mix(float3(.78,.50,.20),float3(.25,.14,.06),smoothstep(.45,.75,w));ro=.28+.4*w;me=.9;}
 else if(m==RUST){float w=fbm(b*4.5),w2=fbm(b*13.);float k=smoothstep(.42,.58,w*.7+w2*.3);alb=mix(float3(.24,.25,.22),float3(.36,.13,.045),k);ro=.4+.45*k;me=.6*(1.-k);bmp=.35;bs=22.;float s=abs(fract((b.x*.9+b.y)*2.1)-.5);if(b.y<-2.05&&b.y>-2.42&&w2<.62)alb=s>.25?float3(.62,.42,.04):float3(.03);}
 else if(m==CAMO){float w=noise(b*3.1+2.*noise(b*2.)),w2=noise(b*4.3+20.);alb=float3(.17,.155,.075);if(w>.56)alb=float3(.075,.085,.035);if(w2>.66)alb=float3(.28,.21,.11);if(w2<.23)alb=float3(.03,.03,.022);alb*=.75+.5*fbm(b*11.);ro=.9;bmp=.3;bs=60.;}
 else if(m==STRAP){alb=float3(.10,.055,.028)*(.6+.9*fbm(b*8.));ro=.55;bmp=.25;bs=30.;}
 if(bmp>0){float e=.012;float3 q=p*bs;float n0=noise(q);n=normalize(n-bmp*.35*(float3(noise(q+float3(e*bs,0,0)),noise(q+float3(0,e*bs,0)),noise(q+float3(0,0,e*bs)))-n0)/(e*bs)*2.);}
 float3 v=-rd;
#if WHO==0
 float3 L=normalize(float3(.75,.62,.70)),Lc=float3(1.,.90,.76)*3.1,R=normalize(float3(-.9,.35,-.35)),Rc=float3(.45,.68,1.)*2.6;
#else
 float3 L=normalize(float3(.62,.70,.72)),Lc=float3(1.,.88,.70)*3.3,R=normalize(float3(-.9,.25,-.40)),Rc=float3(1.,.52,.18)*3.6;
#endif
 float A=ao(p,n);float sh=shadow(p+n*.01,L);float3 f0=mix(float3(.04),alb,me),df=alb*(1.-me);float3 c=0;
 c+=(df/3.14159*max(dot(n,L),0.)+f0*ggx(n,v,L,ro))*Lc*sh*1.25;c+=(df/3.14159*max(dot(n,R),0.)+f0*ggx(n,v,R,ro))*Rc*A;
 float3 am=mix(WHO==0?float3(.20,.24,.30):float3(.30,.20,.12),WHO==0?float3(.55,.68,.88):float3(.70,.58,.46),n.y*.5+.5);c+=df*am*A*.62;
 float3 rf=reflect(rd,n);float fr=pow(1.-max(dot(n,v),0.),5.);float3 F=f0+(max(float3(1.-ro),f0)-f0)*fr;float3 en=mix(WHO==0?float3(.10,.13,.17):float3(.22,.13,.07),sky(normalize(float3(rf.x,rf.y*.6,-1.))),smoothstep(-.35,.15,rf.y));
 en+=(WHO==0?float3(1.4,1.35,1.3):float3(1.6,1.3,.9))*smoothstep(.62,.72,rf.y)*smoothstep(.0,.3,rf.z);c+=F*mix(en,am,ro)*mix(.35,1.,A)*(WHO==1&&m==GLASS?2.6:1.15);
 if(m==GLASS){float3 g=float3(abs(h.x)-.335,h.y-.08,0);c+=float3(.9,.32,.06)*.30*smoothstep(.28,.0,length(g.xy+float2(0,.10)));}
 return c+em;}
kernel void render(device float4*out[[buffer(0)]],constant int4&u[[buffer(1)]],uint2 g[[thread_position_in_grid]]){int S=u.x;int2 px=int2(g)+u.zw;if(px.x>=S||px.y>=S)return;
 float2 j=fract(float2(u.y*.7548777+.5,u.y*.5698403+.5));float2 uv=((float2(px)+j)/S*2.-1.)*float2(1,-1);
 float3 ro=float3(0,-.62,9.2),rd=normalize(float3(uv*.232,-1.));rd.yz=rot(rd.yz,0.);
 float t=6.5;H h={0,0};bool hit=false;for(int i=0;i<150;i++){h=map(ro+rd*t);if(h.d<.0008*1.){hit=true;break;}t+=h.d;if(t>13.)break;}
 float3 c;if(hit)c=shade(ro+rd*t,rd,h.m,t);else{c=sky(rd);t=16.;for(int i=0;i<70;i++){float d=farThing(ro+rd*t);if(d<.004){float3 p=ro+rd*t;float2 k=float2(1,-1);float e=.01;float3 n=normalize(k.xyy*farThing(p+k.xyy*e)+k.yyx*farThing(p+k.yyx*e)+k.yxy*farThing(p+k.yxy*e)+k.xxx*farThing(p+k.xxx*e));float l=max(dot(n,normalize(float3(.7,.6,.5))),0.);
   c=mix(WHO==0?float3(.16,.18,.21)*(.35+1.6*l):float3(.13,.08,.045)*(.3+1.6*l),c,WHO==0?.18:.22);break;}t+=d*.8;if(t>40.)break;}}
 c*=WHO==0?.60:.62;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),float3(1./2.2));c=mix(c,c*c*(3.-2.*c),.6);out[px.y*S+px.x]+=float4(c,1);}

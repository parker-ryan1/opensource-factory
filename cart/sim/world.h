// A pretend workshop: floor grid, robot body, motors, sensors, shelves and people. Metres, radians, 5 ms steps. Drives the real cart_core.h.
#pragma once
#include "../firmware/cart_controller/cart_core.h"
#include <cstdlib>
namespace sim {
using namespace cart;
struct Rng{ uint32_t s=1; float u(){ s^=s<<13; s^=s>>17; s^=s<<5; return (s>>8)/16777216.f; } float n(){ float a=0; for(int i=0;i<6;i++) a+=u(); return (a-3)*1.414f; } };
struct Shelf{ float x,y,th; bool up=false; }; struct Person{ float x,y,r; };
const float BF=.274f, BY=.185f, LEGC=.230f, LEGH=.010f, SH=.240f, SENSF=.240f;
struct World{
  Core c; In in; Rng rng; float x=0,y=0,th=0,vl=0,vr=0,z=0,cl=0,cr=0,scL=1,scR=1,tau=.10f,drag=.05f,batt=13.2f,noise=.04f; uint32_t t=0;
  Shelf sh[40]; int ns=0,held=-1; Person pe[8]; int np=0; float hist[12][3]; int hi=0;
  bool jam=false,encDead=false,encRev=false,tofDead=false,liftStuck=false,homeDead=false,power=true; float gapX0=9,gapX1=9; int missX=-1,missY=-1;    // faults to try
  int crashes=0,bumps=0,misdock=0; float minGap=9,worstPlace=0; bool touching=false;
  void init(uint32_t seed,int W,int H){ rng.s=seed*2654435761u+1; for(int i=0;i<20;i++) rng.u(); c.W=W;c.H=H; scL=1+.01f*(rng.u()*2-1); scR=1+.01f*(rng.u()*2-1); tau=.07f+.06f*rng.u(); drag=.03f+.04f*rng.u(); for(auto&h:hist) h[0]=h[1]=h[2]=4; }
  void add(int a,int b){ float q=rng.u()*6.283f,r=.008f*sqrtf(rng.u()); sh[ns++]={a*PITCH+r*cosf(q),b*PITCH+r*sinf(q),.035f*(rng.u()*2-1)}; c.shelf[a][b]=1; }   // set down by hand within the guide's limits: 8 mm and 2 degrees
  void toW(float a,float b,float&X,float&Y)const{ X=x+a*cosf(th)-b*sinf(th); Y=y+a*sinf(th)+b*cosf(th); }
  void toR(float X,float Y,float&a,float&b)const{ X-=x;Y-=y; a=X*cosf(th)+Y*sinf(th); b=-X*sinf(th)+Y*cosf(th); }
  float tape(float X,float Y){                                                         // darkness under one sensor
    float gx=roundf(X/PITCH),gy=roundf(Y/PITCH),d=9; bool ix=X>-.15f&&X<(c.W-1)*PITCH+.15f,iy=Y>-.15f&&Y<(c.H-1)*PITCH+.15f; bool miss=gx==missX&&gy==missY&&fabsf(X-gx*PITCH)<.2f&&fabsf(Y-gy*PITCH)<.2f;
    if(gy>=0&&gy<c.H&&ix&&!(X>gapX0&&X<gapX1)) d=fabsf(Y-gy*PITCH); if(gx>=0&&gx<c.W&&iy&&!miss){ float e=fabsf(X-gx*PITCH); if(e<d) d=e; }
    float k=(.0095f-d)/.004f+.5f; k=k<0?0:k>1?1:k; k=.05f+.88f*k+noise*rng.n(); return k<0?0:k>1?1:k; }
  static float ray(float ox,float oy,float dx,float dy,float X,float Y,float r){ X-=ox;Y-=oy; float b=X*dx+Y*dy,q=X*X+Y*Y-b*b; if(b<0||q>r*r) return 4; return b-sqrtf(r*r-q); }
  float look(float ly,float toe){ float ox,oy,best=4; toW(SENSF,ly,ox,oy); for(int k=-4;k<=4;k++){ float a=th+toe+k*.0589f,dx=cosf(a),dy=sinf(a);
      for(int i=0;i<np;i++){ float d=ray(ox,oy,dx,dy,pe[i].x,pe[i].y,pe[i].r); if(d<best) best=d; }
      for(int i=0;i<ns;i++) if(i!=held) for(int q=0;q<4;q++){ float lx,ly2; leg(i,q,lx,ly2); float d=ray(ox,oy,dx,dy,lx,ly2,.012f); if(d<best) best=d; } } return best>=4?4:best*(1+.015f*rng.n()); }
  void leg(int i,int q,float&X,float&Y)const{ float a=(q&1?1:-1)*LEGC,b=(q&2?1:-1)*LEGC; X=sh[i].x+a*cosf(sh[i].th)-b*sinf(sh[i].th); Y=sh[i].y+a*sinf(sh[i].th)+b*cosf(sh[i].th); }
  static float boxGap(float a,float b,float X,float Y,float r){ float dx=fabsf(a)-(X-r),dy=fabsf(b)-(Y-r); float ox=dx>0?dx:0,oy=dy>0?dy:0; float in=dx>dy?dx:dy; return sqrtf(ox*ox+oy*oy)+(in<0?in:0)-r; }   // distance from a point to a rounded box
  void contacts(){ bool hit=false; in.bumpF=in.bumpR=false;
    auto test=[&](float X,float Y,float r,bool person){ float a,b; toR(X,Y,a,b); float g=boxGap(a,b,BF,BY,.045f)-r; if(held>=0){ float a2,b2; float dx=X-sh[held].x,dy=Y-sh[held].y,t=sh[held].th; a2=dx*cosf(t)+dy*sinf(t); b2=-dx*sinf(t)+dy*cosf(t); float g2=boxGap(a2,b2,SH,SH,0)-r; if(g2<g) g=g2; }
      if(!person&&g<minGap) minGap=g; if(g<0){ hit=true; if(fabsf(b)<BY+r*.7f){ if(a>0) in.bumpF=true; else in.bumpR=true; } } };
    for(int i=0;i<np;i++) test(pe[i].x,pe[i].y,pe[i].r,true); for(int i=0;i<ns;i++) if(i!=held) for(int q=0;q<4;q++){ float X,Y; leg(i,q,X,Y); test(X,Y,LEGH*1.2f,false); }
    if(hit&&!touching) crashes++; touching=hit; }
  void step(){
    t+=5; const float dt=DT; bool on=power; float k=batt/12.8f*.785f;
    auto mot=[&](float &v,float p){ float target=on?p*k-(v>.001f?1:v<-.001f?-1:0)*drag*.6f:0; if(on&&fabsf(p*k)<drag*.5f&&fabsf(v)<.02f) target=0; v+=(target-v)*dt/(on?tau:.05f); };
    if(jam) vl=vr=0; else { mot(vl,c.out.pwmL); mot(vr,c.out.pwmR); }
    float v=(vl+vr)/2,w=(vr-vl)/TRACK; x+=v*cosf(th)*dt; y+=v*sinf(th)*dt; th+=w*dt; cl+=vl*dt*scL/M_CNT; cr+=vr*dt*scR/M_CNT;
    if(on&&!liftStuck){ z+=c.out.liftV*dt; if(z<-.3f) z=-.3f; }
    if(held>=0){ sh[held].x=x; sh[held].y=y; sh[held].th=th+heldTh; if(z<12){ float gx=roundf(x/PITCH)*PITCH,gy=roundf(y/PITCH)*PITCH,e=hypotf(x-gx,y-gy); if(e>worstPlace) worstPlace=e; held=-1; } }
    else if(z>12&&c.out.liftV>0) for(int i=0;i<ns;i++){ float e=hypotf(sh[i].x-x,sh[i].y-y); if(e<.2f){ float q=sh[i].th-th,r=remainderf(q,1.570796f); held=i; heldTh=q; if(e+.09f*fabsf(r)>.015f) misdock++; else heldTh=q-r+.004f*rng.n(); } }       // four cones pull it central and square, up to 15 mm out
    contacts(); if(in.bumpF||in.bumpR) bumps++;
    if(t%50==0){ hi=(hi+1)%12; hist[hi][0]=look(.105f,.1745f); hist[hi][1]=look(0,0); hist[hi][2]=look(-.105f,-.1745f); if(!tofDead){ int o=(hi+11)%12; for(int i=0;i<3;i++) in.tof[i]=hist[o][i]; in.tofAt=t; } }
    for(int i=0;i<8;i++){ float X,Y; toW(SENS_X,(3.5f-i)*.008f,X,Y); in.line[i]=tape(X,Y); }
    if(!encDead) in.encL=(int32_t)(encRev?-cl:cl); in.encR=(int32_t)cr; in.power=power; in.liftHome=!homeDead&&z<=0.05f; in.batt=batt+.03f*rng.n(); in.ms=t; c.step(in); }
  float heldTh=0;
};
}

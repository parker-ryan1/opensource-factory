// Tests the robot's real control code in a pretend workshop. sh cart/sim/build.sh
#include "world.h"
#include <memory>
#include <string>
using namespace sim; using namespace cart; static int ok=0,bad=0;
#define CHECK(n,e) do{ bool r_=(e); r_?ok++:bad++; printf("%s %s\n",r_?"ok  ":"FAIL",n); }while(0)
typedef std::unique_ptr<World> P;
static P make(uint32_t s,int W=5,int H=4){ P w(new World); w->init(s,W,H); w->step(); return w; }
static void home(World&w,int a=0,int b=0,int h=0){ w.x=a*PITCH+.004f*w.rng.n(); w.y=b*PITCH+.004f*w.rng.n(); w.th=h*1.5708f+.02f*w.rng.n(); w.c.cmd("LIFT DOWN"); for(int i=0;i<200;i++) w.step(); char b2[40]; sprintf(b2,"HOME %d %d %d",a,b,h); w.c.cmd(b2); }
static bool run(World&w,const char*s,float sec=180){ const char*r=w.c.cmd(s); if(strncmp(r,"OK",2)){ printf("     %s -> %s\n",s,r); return false; } for(int i=0;i<sec*200;i++){ w.step(); if(w.c.mode==IDLE) return true; if(w.c.mode==FAULT){ printf("     %s -> fault: %s at %.3f %.3f\n",s,w.c.why,w.x,w.y); return false; } } printf("     %s -> out of time: %s\n",s,w.c.note); return false; }
static void go(World&w,float s){ for(int i=0;i<s*200;i++) w.step(); }
static bool no(World&w,const char*s){ return !strncmp(w.c.cmd(s),"ERR",3); }
static bool faultIs(World&w,const char*s){ return w.c.mode==FAULT&&strstr(w.c.why,s)&&w.c.out.pwmL==0&&w.c.out.pwmR==0; }
int main(int n,char**v){
  int seeds=n>1?atoi(v[1]):40, first=n>2?atoi(v[2]):1;
  // long mixed shifts in differently built robots and floors
  int jobs=0,fails=0,wrongWay=0; float twist=0; int spare_=0,crash=0,mis=0; float place=0,gap=9,node=0; double secs=0;
  for(int s=first;s<first+seeds;s++){ P w=make(s); w->batt=12.4f+.8f*w->rng.u(); int cx[4]={2,4,1,3},cy[4]={1,2,3,3}; for(int i=0;i<4;i++) w->add(cx[i],cy[i]); home(*w);
    for(int k=0;k<8;k++){ int i=(int)(w->rng.u()*4)&3,a,b; do{ a=(int)(w->rng.u()*5); b=(int)(w->rng.u()*4); }while(w->c.shelf[a][b]||(a==0&&b==0)); char q[40]; uint32_t t0=w->t;
      sprintf(q,"FETCH %d %d",cx[i],cy[i]); if(no(*w,"STATUS")) fails++; if(w->c.route(cx[i],cy[i])<0&&!(w->c.x==cx[i]&&w->c.y==cy[i])) continue; jobs++; if(!run(*w,q)){ fails++; break; } if(w->held<0){ printf("     nothing on the lift\n"); fails++; break; }
      if(w->c.route(a,b)<0){ a=cx[i]; b=cy[i]; } int f=(int)(w->rng.u()*5)-1; if(f<0) sprintf(q,"PUT %d %d",a,b); else sprintf(q,"PUT %d %d %d",a,b,f); if(!run(*w,q)){ fails++; break; } for(int j=0;j<w->ns;j++){ int X=(int)roundf(w->sh[j].x/PITCH),Y=(int)roundf(w->sh[j].y/PITCH),r=((int)roundf(w->sh[j].th/1.570796f))&3; if(w->c.shelf[X][Y]!=1+r) wrongWay++; } if(f>=0&&w->c.shelf[a][b]!=1+f) wrongWay++; if(w->c.x!=a||w->c.y!=b||w->held>=0||!w->c.shelf[a][b]) fails++; cx[i]=a; cy[i]=b; secs+=(w->t-t0)/1000.;
      float e=hypotf(w->x-a*PITCH,w->y-b*PITCH); if(e>node) node=e; for(int j=0;j<w->ns;j++) if(hypotf(w->sh[j].x-w->x,w->sh[j].y-w->y)<.1f) twist=fmaxf(twist,fabsf(remainderf(w->sh[j].th,1.570796f))*57.3f); }
    crash+=w->crashes; mis+=w->misdock; place=fmaxf(place,w->worstPlace); gap=fminf(gap,w->minGap); }
  printf("     %d robots, %d shelf moves, %.0f s each, worst placing error %.1f mm, tightest gap to a shelf leg %.1f mm, touches %d, bad pick-ups %d, failed jobs %d\n",seeds,jobs,secs/(jobs?jobs:1),place*1000,gap*1000,crash,mis,fails);
  CHECK("shelf moves all finish",fails==0&&jobs>seeds*4); printf("     most twisted shelf %.1f degrees\n",twist); CHECK("shelves are left within the 3.2 degrees of twist the bin lift is tested for",twist<3.2f); CHECK("nothing is ever touched",crash==0); CHECK("always knows which way each shelf faces",wrongWay==0); CHECK("shelves land within 10 mm",place<.010f); CHECK("every pick-up is within the cone's reach",mis==0);
  { P w=make(1); CHECK("refuses to move before it knows where it is",no(*w,"GO 1 1")); home(*w); CHECK("refuses a cell outside the grid",no(*w,"GO 9 1")&&no(*w,"GO -1 0")); CHECK("refuses to fetch a shelf that is not there",no(*w,"FETCH 1 1")); CHECK("refuses nonsense",no(*w,"DRIVE nan 0")&&no(*w,"DRIVE 9 0")&&no(*w,"HELLO")&&no(*w,"HOME 0 0 7")&&no(*w,"GRID 99 1"));
    w->add(1,0); w->add(0,1); CHECK("refuses when shelves block every way",no(*w,"GO 3 3")); CHECK("refuses to put a shelf on a shelf",run(*w,"FETCH 1 0")&&no(*w,"PUT 0 1")); }
  { P w=make(2); w->add(2,0); w->add(3,0); home(*w); bool a=run(*w,"FETCH 2 0")&&run(*w,"PUT 2 0"); a=a&&run(*w,"GO 2 2"); CHECK("lifts a parked shelf to turn under it, then puts it back",a&&w->crashes==0&&w->c.shelf[2][0]&&!w->c.carrying&&hypotf(w->sh[0].x-1.4f,w->sh[0].y)<.012f); }
  { P w=make(3); home(*w); w->c.cmd("GO 4 0"); go(*w,2); w->pe[0]={w->x+.95f,.05f,.06f}; w->np=1; go(*w,6); bool stood=w->c.waiting&&fabsf(w->vl)<.01f&&w->crashes==0; w->np=0; go(*w,15); CHECK("stops for a person without touching, then carries on",stood&&w->c.mode==IDLE&&w->c.x==4); }
  { P w=make(4); home(*w); w->c.cmd("GO 4 0"); go(*w,2.2f); w->pe[0]={w->x+.274f+.055f,.0f,.05f}; w->np=1; go(*w,2); float x=w->x; go(*w,2); CHECK("bumper stops it dead and it stays stopped",faultIs(*w,"bumper")&&fabsf(w->x-x)<.001f); w->c.cmd("RESET"); for(int i=0;i<20;i++){ w->c.cmd("DRIVE 0.2 0"); go(*w,.1f); } bool f=w->x<=x+.002f; for(int i=0;i<20;i++){ w->c.cmd("DRIVE -0.1 0"); go(*w,.1f); } CHECK("after a bump it can only back away",f&&w->x<x-.05f); }
  { P w=make(5); home(*w); w->c.cmd("GO 4 0"); go(*w,2.2f); float x=w->x; w->power=false; go(*w,1); CHECK("E-stop stops it within 60 mm",w->x-x<.06f&&faultIs(*w,"E-stop")); CHECK("no reset while the E-stop is pressed",no(*w,"RESET")); w->power=true; x=w->x; go(*w,3); CHECK("does not restart when the E-stop is released",fabsf(w->x-x)<.001f&&w->c.mode==FAULT); w->c.cmd("RESET"); CHECK("must be told its position again",no(*w,"GO 4 0")); }
  { P w=make(6); w->add(2,0); home(*w); w->c.cmd("FETCH 2 0"); while(w->c.leg!=LIFT) w->step(); go(*w,1); w->power=false; go(*w,1); float z=w->z; w->power=true; w->step(); w->c.cmd("RESET"); w->c.cmd("HOME 2 0 0"); CHECK("E-stop during a lift: holds, then must be lowered first",z>5&&fabsf(w->z-z)<.01f&&no(*w,"GO 3 0")&&run(*w,"LIFT DOWN")&&w->z<.1f); }
  { P w=make(7); home(*w); for(int i=0;i<20;i++){ w->c.cmd("DRIVE 0.4 0"); go(*w,.1f); } float x=w->x; go(*w,2); CHECK("lost phone: stops within 350 mm",x>.3f&&w->x-x<.35f&&fabsf(w->vl)<.005f); for(int i=0;i<30;i++){ w->c.cmd("DRIVE 0 1.5"); go(*w,.1f); } CHECK("turns by hand",w->th>1.5f); }
  { P w=make(8); home(*w); w->c.cmd("GO 4 0"); go(*w,2.2f); w->jam=true; go(*w,2); CHECK("blocked wheels",faultIs(*w,"blocked")); }
  { P w=make(9); home(*w); w->c.cmd("GO 4 0"); go(*w,2); w->encDead=true; go(*w,2); CHECK("dead wheel sensor",faultIs(*w,"")&&w->crashes==0); }
  { P w=make(10); w->encRev=true; home(*w); w->c.cmd("GO 4 0"); go(*w,2); CHECK("wheel sensor wired backwards",faultIs(*w,"wrong way")&&fabsf(w->x)<.2f); }
  { P w=make(11); w->gapX0=1.0f; w->gapX1=1.3f; home(*w); w->c.cmd("GO 4 0"); go(*w,12); CHECK("missing tape",faultIs(*w,"line lost")); }
  { P w=make(12); w->gapX0=1.0f; w->gapX1=1.03f; home(*w); CHECK("short tape gap is crossed",run(*w,"GO 4 0")); }
  { P w=make(13); w->missX=2; w->missY=0; home(*w); w->c.cmd("GO 4 0"); go(*w,12); CHECK("missing crossing",faultIs(*w,"crossing missing")); }
  { P w=make(14); home(*w,1,0,0); w->c.cmd("HOME 0 0 0"); w->x+=.25f; w->c.cmd("GO 3 0"); go(*w,6); CHECK("put down in the wrong place",faultIs(*w,"wrong place")); }
  { P w=make(15); home(*w); w->c.cmd("GO 4 0"); go(*w,2); w->tofDead=true; go(*w,1); CHECK("distance sensors silent",faultIs(*w,"distance sensor")); }
  { P w=make(16); home(*w); w->batt=11.6f; go(*w,.1f); CHECK("low battery: takes no new job",no(*w,"GO 1 0")); w->batt=10.8f; go(*w,4); CHECK("empty battery: stops",faultIs(*w,"battery")); }
  { P w=make(17); w->add(1,0); home(*w); w->liftStuck=true; w->c.cmd("FETCH 1 0"); go(*w,20); CHECK("stuck lift is noticed going up",faultIs(*w,"lift did not move")); }
  { P w=make(18); w->homeDead=true; w->c.cmd("LIFT DOWN"); go(*w,8); CHECK("dead lift switch is noticed",faultIs(*w,"did not reach")); }
  { P w=make(19); w->add(1,0); home(*w); run(*w,"FETCH 1 0"); w->z-=4; w->c.cmd("PUT 3 0"); go(*w,30); CHECK("lift that lost steps is noticed",faultIs(*w,"lost steps")); }
  { P w=make(20); home(*w); w->c.cmd("GO 4 0"); go(*w,2.5f); w->c.cmd("STOP"); float x=w->x; go(*w,2); CHECK("STOP from the phone",w->x-x<.2f&&fabsf(w->vl)<.005f&&!w->c.known); }
  printf("%d passed, %d failed\n",ok,bad); return bad>0; }

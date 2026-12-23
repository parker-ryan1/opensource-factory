// Tests of the shared motion controller against pretend axes. sh common/test/build.sh
#include "../axis_core.h"
#include <memory>
using namespace axis; static int ok=0,bad=0;
#define CHECK(n,e) do{ bool r_=(e); r_?ok++:bad++; printf("%s %s\n",r_?"ok  ":"FAIL",n); }while(0)
static const Cfg C[]={{'X',0,300,150,600,40,-1,false,0},{'Z',0,900,120,400,30,-1,true,3}};
struct Rig{ Core c{C,2,"XZ",true}; In in; float real[2]={137,412}, sw0[2]={0,0}; bool jam=false,swDead=false,swStuck=false,encDead=false; float vmaxSeen[2]={},amax[2]={},last[2]={}; int events=0; char ev[96]="";
  void step(){ in.ms+=2; for(int k=0;k<2;k++){ float v=c.out.vel[k]; if(!(jam&&k==1)) real[k]+=v*DT; if(c.mode==MOVING||c.mode==READY){ vmaxSeen[k]=fmaxf(vmaxSeen[k],fabsf(v)); amax[k]=fmaxf(amax[k],fabsf(v-last[k])/DT); } last[k]=v; in.sw[k]=swStuck||(!swDead&&real[k]<=sw0[k]); if(!encDead) in.enc[k]=real[k]+55; } c.step(in); if(c.event[0]){ snprintf(ev,sizeof ev,"%s",c.event); c.event[0]=0; events++; } }
  bool wait(float sec=60){ int e=events; for(int i=0;i<sec/DT;i++){ step(); if(events>e) return !strcmp(ev,"DONE"); } return false; }
  bool home(){ return !strcmp(c.cmd("HOME"),"OK")&&wait(); } bool no(const char*s){ return !strncmp(c.cmd(s),"ERR",3); } };
static const char* rule(const float*a,const float*b,const bool*){ return a[0]>5&&fabsf(a[1]-b[1])>12?"pull the hook in before moving up or down":nullptr; }
#define NEW(r) std::unique_ptr<Rig> r##p(new Rig); Rig&r=*r##p
int main(){
  { NEW(r); r.step(); CHECK("refuses to move before homing",r.no("MOVE X10")); CHECK("homes both axes",r.home()&&fabsf(r.real[0])<.1f&&fabsf(r.real[1])<.1f);
    CHECK("refuses bad commands",r.no("MOVE X999")&&r.no("MOVE X-5")&&r.no("MOVE Q1")&&r.no("MOVE Xnan")&&r.no("MOVE X")&&r.no("MOVE")&&r.no("MOVE X1 F-3")&&r.no("SET 9 1")&&r.no("SET 1 7")&&r.no("HELLO"));
    CHECK("two-axis move ends on the spot",!strcmp(r.c.cmd("MOVE X200 Z650"),"OK")&&r.no("MOVE X1")&&r.wait()&&fabsf(r.real[0]-200)<.1f&&fabsf(r.real[1]-650)<.1f);
    bool g=true; for(int i=0;i<200;i++){ char b[60]; float x=(i*73)%300,z=(i*211)%900; sprintf(b,"MOVE X%.1f Z%.1f",x,z); g=g&&!strcmp(r.c.cmd(b),"OK")&&r.wait()&&fabsf(r.real[0]-x)<.15f&&fabsf(r.real[1]-z)<.15f; } CHECK("200 moves without drifting",g);
    printf("     top speed X %.0f Z %.0f, hardest acceleration X %.0f Z %.0f\n",r.vmaxSeen[0],r.vmaxSeen[1],r.amax[0],r.amax[1]); CHECK("never over the speed limits",r.vmaxSeen[0]<=150.5f&&r.vmaxSeen[1]<=120.5f); CHECK("never over twice the acceleration limits",r.amax[0]<=1200&&r.amax[1]<=800);
    CHECK("a move to where it already is finishes",!strcmp(r.c.cmd("MOVE X17"),"OK")&&r.wait()&&!strcmp(r.c.cmd("MOVE X17"),"OK")&&r.wait(1)); }
  { NEW(r); r.home(); r.c.cmd("PROBE X200 F20"); while(r.real[0]<77) r.step(); r.in.probe=true; r.step(); r.step(); float x=r.real[0]; for(int i=0;i<200;i++) r.step(); CHECK("touch: stops where it touches",!strcmp(r.ev,"DONE touched")&&x<77.2f&&r.real[0]==x&&r.no("PROBE X200")); r.in.probe=false; r.step(); r.c.cmd("PROBE X120 F50"); r.wait(); CHECK("touch: says when nothing was there",!strcmp(r.ev,"DONE nothing touched")); r.c.cmd("MOVE X0"); CHECK("normal moves ignore the touch sensor",r.wait()); }
  { NEW(r); r.home(); r.c.cmd("MOVE Z800"); for(int i=0;i<900;i++) r.step(); float z=r.real[1]; r.c.cmd("STOP"); r.wait(3); CHECK("STOP slows down and keeps its position",r.real[1]-z<40&&r.c.mode==READY&&fabsf(r.real[1]-r.c.pos[1])<.1f&&!strcmp(r.c.cmd("MOVE Z10"),"OK")&&r.wait()&&fabsf(r.real[1]-10)<.1f); }
  { NEW(r); r.home(); r.c.cmd("MOVE Z800"); for(int i=0;i<900;i++) r.step(); r.in.power=false; r.step(); float z=r.real[1]; for(int i=0;i<500;i++) r.step(); CHECK("E-stop: no motion from the next step",r.c.mode==FAULT&&fabsf(r.real[1]-z)<.3f&&r.no("RESET")); r.in.power=true; for(int i=0;i<500;i++) r.step(); CHECK("does not restart by itself, and must home again",fabsf(r.real[1]-z)<.3f&&!strcmp(r.c.cmd("RESET"),"OK")&&r.no("MOVE Z5")&&r.home()); }
  { NEW(r); r.home(); r.c.cmd("MOVE Z800"); for(int i=0;i<900;i++) r.step(); r.jam=true; for(int i=0;i<500;i++) r.step(); CHECK("jammed axis",r.c.mode==FAULT&&strstr(r.c.why,"stuck")); }
  { NEW(r); r.home(); r.c.cmd("MOVE Z800"); for(int i=0;i<300;i++) r.step(); r.encDead=true; for(int i=0;i<500;i++) r.step(); CHECK("dead position sensor",r.c.mode==FAULT); }
  { NEW(r); r.swDead=true; r.c.cmd("HOME"); r.wait(60); CHECK("missing home switch",r.c.mode==FAULT&&strstr(r.c.why,"not found")); }
  { NEW(r); r.swStuck=true; r.step(); r.c.cmd("HOME"); r.wait(60); CHECK("home switch wire broken",r.c.mode==FAULT&&strstr(r.c.why,"stuck on")); }
  { NEW(r); r.home(); r.c.cmd("MOVE X200"); r.wait(); r.swStuck=true; r.step(); CHECK("switch pressed in the wrong place",r.c.mode==FAULT); }
  { NEW(r); r.home(); r.c.cmd("MOVE X200"); for(int i=0;i<100;i++) r.step(); r.in.door=false; r.step(); CHECK("opening the guard stops it",r.c.mode==FAULT&&r.c.out.vel[0]==0); }
  { NEW(r); r.home(); r.in.door=false; r.step(); CHECK("will not start with the guard open",r.no("MOVE X5")&&r.no("HOME")); }
  { NEW(r); r.c.rule=rule; r.home(); r.c.cmd("MOVE X100"); r.wait(); CHECK("machine's own rule is kept",r.no("MOVE Z300")&&!strcmp(r.c.cmd("MOVE Z8"),"OK")&&r.wait()&&!strcmp(r.c.cmd("MOVE X0"),"OK")&&r.wait()&&!strcmp(r.c.cmd("MOVE Z300"),"OK")&&r.wait()); }
  printf("%d passed, %d failed\n",ok,bad); return bad>0; }

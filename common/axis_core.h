/* Shared motion controller for the shop machines: up to 4 stepper axes, switches, on/off outputs and an E-stop. Plain C++, so the same code runs on an ESP32 and in the PC tests.
 * Call step() every 2 ms. Units mm (or degrees for a turning axis) and seconds.
 * Commands: HOME | MOVE X10 Z-3.5 [F50] | PROBE X10 F20 (stops when the touch sensor is pressed) | SET n 0/1 | STOP | RESET | STATUS      Replies start OK or ERR. Later, on their own: DONE or FAULT reason.
 */
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
namespace axis {
const float DT=.002f; const int NA=4, NO=8;
struct Servo { int pin,outA,outB; int rest,usA,usB; };                                                   // hobby servo: pulse width in microseconds with both outputs off, with A on, with B on
struct Cfg { char name; float lo,hi,vmax,acc,homeV; int homeDir; bool enc; float tol; };   // homeDir -1: switch at lo, +1: at hi, 0: no switch, HOME just calls this spot 0 (for rollers and discs). enc: has a position sensor, tol: allowed lag in mm
struct In { bool sw[NA]={}; float enc[NA]={}; bool power=true, door=true, probe=false, aux[4]={}; uint32_t ms=0; };  // sw true = pressed or wire broken. door true = guard closed
struct Out { float vel[NA]={}; bool on[NO]={}; };                                            // vel in mm/s: the board turns it into steps
enum Mode { UNHOMED, HOMING, READY, MOVING, FAULT };
struct Core {
  const Cfg *cfg; int n; const char *order; bool needDoor;                                   // order: axis letters in the order they home, for example "XZ"
  const char *(*rule)(const float *from,const float *to,const bool *on)=nullptr;             // machine's own "not allowed" check; returns why, or nullptr
  In in; Out out; Mode mode=UNHOMED; char event[96]=""; const char *why="";
  float pos[NA]={},from[NA]={},to[NA]={},off[NA]={}; float s=0,sv=0,sMax=0,sAcc=0; bool stopping=false, was=false; unsigned count=0; int hi=0,hs=0; float hp=0; char reply[160]="";
  Core(const Cfg*c,int k,const char*o,bool d=false):cfg(c),n(k),order(o),needDoor(d){}
  int find(char c)const{ for(int i=0;i<n;i++) if(cfg[i].name==c) return i; return -1; }
  void halt(){ for(int i=0;i<n;i++) out.vel[i]=0; s=sv=0; }
  void fault(const char*w){ if(mode==FAULT) return; mode=FAULT; why=w; halt(); for(bool&o:out.on) o=false;                                        // outputs off, so nothing jumps when power comes back
    snprintf(event,sizeof event,"FAULT %s",w); }
  const char* cmd(const char*c){ snprintf(reply,sizeof reply,"%s",run(c)); return reply; }
  const char* run(const char*c){
    static char b[160];
    if(!strcmp(c,"STATUS")){ static const char*M[]={"UNHOMED","HOMING","READY","MOVING","FAULT"}; int k=snprintf(b,sizeof b,"OK %s",M[mode]); for(int i=0;i<n;i++) k+=snprintf(b+k,sizeof b-k," %c%.2f",cfg[i].name,pos[i]); k+=snprintf(b+k,sizeof b-k," IN %d%d%d%d%d N%u",in.probe,in.aux[0],in.aux[1],in.aux[2],in.aux[3],count); if(mode==FAULT) snprintf(b+k,sizeof b-k," %s",why); return b; }
    if(!strcmp(c,"STOP")){ if(mode==MOVING) stopping=true; else if(mode==HOMING){ halt(); mode=UNHOMED; } return "OK"; }
    if(!strcmp(c,"RESET")){ if(mode!=FAULT) return "OK"; if(!in.power) return "ERR release the E-stop first"; mode=UNHOMED; why=""; return "OK"; }
    if(mode==FAULT) return "ERR stopped by a fault: fix it, then RESET";
    if(!in.power) return "ERR E-stop is pressed"; int a,v; char tail;
    if(sscanf(c,"SET %d %d %c",&a,&v,&tail)==2){ if(a<0||a>=NO||(v!=0&&v!=1)) return "ERR output"; out.on[a]=v; return "OK"; }
    if(needDoor&&!in.door) return "ERR guard is open";
    if(mode==MOVING||mode==HOMING) return "ERR busy";
    if(!strcmp(c,"HOME")){ mode=HOMING; hi=0; hs=0; hp=0; return "OK"; }
    bool pr=!strncmp(c,"PROBE ",6); if(pr||!strncmp(c,"MOVE ",5)){ if(pr&&in.probe) return "ERR already touching"; if(mode!=READY) return "ERR HOME first"; float t[NA],f=1e9f; for(int i=0;i<n;i++) t[i]=pos[i]; const char*p=c+(pr?6:5); bool any=false;
      while(*p){ if(*p==' '){ p++; continue; } char k=*p++; char*e; float x=strtof(p,&e); if(e==p||!std::isfinite(x)) return "ERR number"; p=e; if(k=='F'){ if(x<=0) return "ERR speed"; f=x; continue; } int i=find(k); if(i<0) return "ERR no such axis"; if(x<cfg[i].lo-.001f||x>cfg[i].hi+.001f) return "ERR outside the travel"; t[i]=x; any=true; }
      if(!any) return "ERR nothing to move"; if(rule){ const char*w=rule(pos,t,out.on); if(w){ snprintf(b,sizeof b,"ERR %s",w); return b; } }
      sMax=1e9f; sAcc=1e9f; bool far=false; for(int i=0;i<n;i++){ from[i]=pos[i]; to[i]=t[i]; float d=fabsf(t[i]-pos[i]); if(d<1e-4f) continue; far=true; float vm=cfg[i].vmax<f?cfg[i].vmax:f; if(vm/d<sMax) sMax=vm/d; if(cfg[i].acc/d<sAcc) sAcc=cfg[i].acc/d; }
      probing=pr; if(!far){ snprintf(event,sizeof event,"DONE"); return "OK"; } s=sv=0; stopping=false; mode=MOVING; return "OK"; }
    return "ERR unknown command"; }
  void step(const In&i){
    in=i; if(in.probe&&!was) count++; was=in.probe;                                             // N in STATUS: how many times the probe input has come on, for counting parts
    if(!in.power){ if(mode!=FAULT) fault("E-stop pressed"); for(int k=0;k<n;k++) out.vel[k]=0; return; }
    if(needDoor&&!in.door&&(mode==MOVING||mode==HOMING)){ fault("guard opened while moving"); return; }
    if(mode==READY||mode==MOVING) for(int k=0;k<n;k++){ if(cfg[k].enc&&fabsf(in.enc[k]-off[k]-pos[k])>cfg[k].tol){ fault("axis is stuck, slipping or its sensor failed"); return; }
      if(!cfg[k].homeDir) continue; float edge=cfg[k].homeDir<0?pos[k]-cfg[k].lo:cfg[k].hi-pos[k]; if(in.sw[k]&&edge>4){ fault("limit switch pressed in the wrong place"); return; } }
    if(mode==MOVING&&probing&&in.probe){ probing=false; mode=READY; halt(); snprintf(event,sizeof event,"DONE touched"); return; }
    if(mode==MOVING){ float left=1-s, want=stopping?0:sqrtf(2*sAcc*left)*.98f; if(want>sMax) want=sMax; float dv=sAcc*DT; sv=want>sv+dv?sv+dv:want<sv-dv*1.5f?sv-dv*1.5f:want; float floor=sAcc*DT; if(!stopping&&sv<floor) sv=floor; float s2=s+sv*DT; if(s2>=1) s2=1;
      for(int k=0;k<n;k++){ float p=from[k]+(to[k]-from[k])*s2; out.vel[k]=(p-pos[k])/DT; pos[k]=p; } s=s2;
      if(s>=1){ mode=READY; for(int k=0;k<n;k++) pos[k]=to[k]; doneAfter=true; } else if(stopping&&sv<=0){ mode=READY; stopping=false; halt(); snprintf(event,sizeof event,"DONE stopped early"); } return; }
    for(int k=0;k<n;k++) out.vel[k]=0; if(doneAfter){ doneAfter=false; snprintf(event,sizeof event,probing?"DONE nothing touched":"DONE"); probing=false; }
    if(mode==HOMING){ if(!order[hi]){ mode=READY; snprintf(event,sizeof event,"DONE"); return; } int k=find(order[hi]); const Cfg&c=cfg[k]; if(!c.homeDir){ pos[k]=0; off[k]=in.enc[k]; hs=0; hp=0; hi++; return; } float d=(float)c.homeDir, v=0, full=(c.hi-c.lo)*1.1f+10;   // each axis: fast to the switch, back off, slowly again
      if(hs==0){ if(in.sw[k]){ hs=1; hp=0; } else v=d*c.homeV; if(hp>full){ fault("home switch not found"); return; } }
      else if(hs==1){ if(!in.sw[k]&&hp>2){ hs=2; hp=0; } else v=-d*c.homeV*.4f; if(hp>12){ fault("home switch is stuck on"); return; } }
      else { if(in.sw[k]){ pos[k]=d<0?c.lo:c.hi; off[k]=in.enc[k]-pos[k]; hs=0; hp=0; hi++; return; } v=d*c.homeV*.1f; if(hp>14){ fault("home switch not found"); return; } }
      out.vel[k]=v; hp+=fabsf(v)*DT; } }
  bool doneAfter=false, probing=false;
};
}

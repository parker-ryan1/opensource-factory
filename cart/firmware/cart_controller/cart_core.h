/* The robot's brain: plain C++ with no Arduino calls, so the same code runs on the ESP32, in the PC tests and in the browser version.
 * Floor: a grid of dark tape lines, PITCH apart. Cells are (x,y); heading 0=+x 1=+y 2=-x 3=-y. Call step() every 5 ms.
 * Commands:  HOME x y h | GRID w h | SHELF x y 0/1 [facing] | GO x y | FETCH x y | PUT x y [facing] | LIFT UP/DOWN | DRIVE m/s rad/s | STOP | RESET | STATUS | MAP
 * A shelf turns with the robot, so each one's facing is remembered: 0..3 like a heading, 0 = as it was first set down. MAP shows 0 for an empty cell, else 1 + facing.
 */
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
namespace cart {
const float PITCH=.700f, TRACK=.318f, WHEEL=.100f, SENS_X=.110f, CPR=4480.f;        // metres; encoder counts per wheel turn. Measure TRACK and WHEEL on yours
const float M_CNT=3.14159265f*WHEEL/CPR, DT=.005f, LIFT_MM=20.f, LIFT_V=8.f;
const float V_GO=.40f, V_LOAD=.30f, V_DOCK=.15f, V_MAN=.40f, W_MAX=1.5f, ACC=.5f, DECEL=.6f, W_TURN=1.2f, WACC=3.f;
const float NEAR_STOP=.20f, NEAR_DOCK=.18f, BATT_LOW=12.0f, BATT_OFF=11.2f; const uint32_t DEADMAN=400, SENSOR_OLD=300; const int NMAX=8;
struct In { int32_t encL=0,encR=0; float line[8]={0}; float tof[3]={4,4,4}; uint32_t tofAt=0; bool bumpF=false,bumpR=false,power=true,liftHome=true; float batt=13.2f; uint32_t ms=0; };   // line: 0 light .. 1 dark, [0] is the left end. power: E-stop released
struct Out { float pwmL=0,pwmR=0; float liftV=0; };                                       // pwm -1..1; liftV in mm/s, up positive
enum Mode { IDLE, MANUAL, RUN, FAULT };
enum Leg { NONE, TURN, ROLL, LIFT, SQUARE };
enum Job { J_NONE, J_GO, J_FETCH, J_PUT };
struct Core {
  Mode mode=IDLE; Leg leg=NONE; Job job=J_NONE; const char *why=""; In in; Out out; char reply[160]=""; char note[96]=""; bool fresh=true;
  bool known=false, carrying=false, liftKnown=false, liftUp=false, waiting=false; int x=0,y=0,h=0, tx=0,ty=0, W=5,H=4; uint8_t shelf[NMAX][NMAX]={}; int carryR=0, wantR=-1;            // shelf: 0 none, else 1 + facing. carryR: facing of the carried shelf seen from the robot
  float v=0,w=0,vG=0,wG=0, odo=0,th=0, mL=0,mR=0,iL=0,iR=0, linePos=0, lostAt=0, liftZ=0, liftGoal=0, liftS=0; int32_t pL=0,pR=0; uint32_t lastMan=0,stuckL=0,stuckR=0,wrongAt=0,clearAt=0,liftAt=0,lowAt=0,lowLog=0,settle=0,halfRun=0;
  float legOdo=0, legTh=0, crossAt=-1; bool sawLine=false, onCross=false, passed=false, homing=false, repark=false, trusted=false; int turnDir=0; float lastFix=0; bool squared=false; float sqAvg=0; uint32_t sqAt=0,sqOk=0;
  bool done=false;
  // ---- small helpers
  static float lim(float a,float m){ return a>m?m:a<-m?-m:a; }
  static float toward(float a,float g,float m){ return a+lim(g-a,m); }
  void say(const char *s){ snprintf(note,sizeof note,"%s",s); }
  void fault(const char *s){ if(mode==FAULT) return; mode=FAULT; why=s; leg=NONE; job=J_NONE; waiting=false; v=w=vG=wG=0; iL=iR=0; out.pwmL=out.pwmR=0; known=false; liftGoal=liftZ; homing=false; out.liftV=0; say(s); }
  bool dark(int i)const{ return in.line[i]>.5f; }
  int darkN()const{ int n=0; for(int i=0;i<8;i++) n+=dark(i); return n; }
  bool inGrid(int a,int b)const{ return a>=0&&b>=0&&a<W&&b<H; }
  // Shortest way with as few turns as possible. Shelves block the way; only the target cell may hold one. Returns the first heading, or -1
  int route(int gx,int gy)const{
    static const int dx[4]={1,0,-1,0}, dy[4]={0,1,0,-1}; int16_t c[NMAX][NMAX][4]; for(auto&p:c)for(auto&q:p)for(auto&r:q) r=30000;
    for(int k=0;k<4;k++) c[gx][gy][k]=0;                                             // cost from (cell, arriving heading) to the goal, relaxed until settled
    for(int it=0;it<NMAX*NMAX*2;it++){ bool ch=false;
      for(int a=0;a<W;a++)for(int b=0;b<H;b++)for(int k=0;k<4;k++){ if(a==gx&&b==gy) continue;
        for(int n=0;n<4;n++){ int p=a+dx[n],q=b+dy[n]; if(!inGrid(p,q)||(shelf[p][q]&&!(p==gx&&q==gy))) continue; int t=(n-k)&3; int cost=c[p][q][n]+10+(t==0?0:t==2?9:5); if(cost<c[a][b][k]){ c[a][b][k]=cost; ch=true; } } }
      if(!ch) break; }
    if(c[x][y][h]>=30000) return -1; int best=-1,bc=30000;
    for(int n=0;n<4;n++){ int p=x+dx[n],q=y+dy[n]; if(!inGrid(p,q)||(shelf[p][q]&&!(p==gx&&q==gy))) continue; int t=(n-h)&3; int cost=c[p][q][n]+10+(t==0?0:t==2?9:5); if(cost<bc){bc=cost;best=n;} }
    return best; }
  // ---- commands
  const char* start(Job j,int a,int b){
    if(mode==MANUAL&&(fabsf(v)>.01f||fabsf(w)>.02f)) return "ERR still moving"; if(mode==RUN) return "ERR busy: STOP first"; if(!known) return "ERR position unknown: put it on a crossing, then HOME x y h";
    if(!liftKnown) return "ERR lift position unknown: LIFT DOWN first"; if(!inGrid(a,b)) return "ERR outside the grid"; if(in.batt<BATT_LOW) return "ERR battery low: charge it";
    if(j==J_FETCH&&carrying) return "ERR already carrying a shelf"; if(j==J_FETCH&&!shelf[a][b]) return "ERR no shelf there"; if(j==J_PUT&&!carrying) return "ERR not carrying a shelf";
    if((carrying||j==J_GO)&&shelf[a][b]) return "ERR a shelf is parked there"; if(!(a==x&&b==y)&&route(a,b)<0) return "ERR no clear way";
    if(j==J_GO&&liftUp&&!carrying) return "ERR lower the lift first";
    repark=false; job=j; tx=a; ty=b; mode=RUN; leg=NONE; settle=in.ms; say("working"); return "OK"; }
  const char* cmd(const char *s){ snprintf(reply,sizeof reply,"%s",cmd_(s)); return reply; }
  const char* cmd_(const char *s){
    int a,b,c; float f,g; char up[8]; static char st[160];
    if(!strcmp(s,"STATUS")){ static const char*M[]={"IDLE","MANUAL","RUN","FAULT"}; snprintf(st,sizeof st,"OK %s %d %d %d V %.2f BATT %.1f LIFT %s%s%s%s NOTE %s",M[mode],known?x:-1,known?y:-1,h,v,in.batt,!liftKnown?"?":liftUp?"UP":"DOWN",carrying?" SHELF":"",waiting?" WAITING":"",in.power?"":" ESTOP",note); return st; }
    if(!strcmp(s,"MAP")){ int n=snprintf(st,sizeof st,"OK %d %d ",W,H); for(int j=0;j<H;j++)for(int i=0;i<W;i++) st[n++]='0'+shelf[i][j]; st[n]=0; return st; }
    if(!strcmp(s,"STOP")){ if(mode==MANUAL){ vG=wG=0; } else if(mode==RUN){ if(leg==LIFT){ liftGoal=liftZ; liftKnown=false; homing=false; } else known=false; leg=NONE; job=J_NONE; waiting=false; mode=MANUAL; vG=wG=0; lastMan=in.ms; say("stopped by you"); } return "OK"; }
    if(!strcmp(s,"RESET")){ if(mode!=FAULT) return "OK"; if(!in.power) return "ERR release the E-stop first"; if(in.batt<BATT_OFF) return "ERR battery empty"; mode=IDLE; why=""; say("ready: set position with HOME"); pL=in.encL; pR=in.encR; mL=mR=0; stuckL=stuckR=wrongAt=0; lowAt=0; return "OK"; }
    if(mode==FAULT) return "ERR stopped by a fault: fix it, then RESET";
    if(sscanf(s,"DRIVE %f %f",&f,&g)==2){ if(!(fabsf(f)<=V_MAN+.001f&&fabsf(g)<=W_MAX+.001f)) return "ERR speed"; if(mode==RUN) return "ERR busy: STOP first"; if(!liftKnown||homing) return "ERR LIFT DOWN first"; if(f||g){ known=false; mode=MANUAL; } if(mode==MANUAL){ vG=f; wG=g; } lastMan=in.ms; return "OK"; }
    if(mode==RUN) return "ERR busy: STOP first";
    if(sscanf(s,"HOME %d %d %d",&a,&b,&c)==3){ if(!inGrid(a,b)||c<0||c>3) return "ERR outside the grid"; if(fabsf(v)>.01f||fabsf(w)>.02f) return "ERR still moving"; x=a;y=b;h=c; known=true; mode=IDLE; say("position set"); return "OK"; }
    if(sscanf(s,"GRID %d %d",&a,&b)==2){ if(a<1||b<1||a>NMAX||b>NMAX) return "ERR grid size 1 to 8"; W=a;H=b; known=false; return "OK"; }
    { int r=0; if(sscanf(s,"SHELF %d %d %d %d",&a,&b,&c,&r)>=3){ if(!inGrid(a,b)) return "ERR outside the grid"; if(r<0||r>3) return "ERR facing 0 to 3"; shelf[a][b]=c?1+r:0; return "OK"; } }
    if(sscanf(s,"GO %d %d",&a,&b)==2) return start(J_GO,a,b);
    if(sscanf(s,"FETCH %d %d",&a,&b)==2) return start(J_FETCH,a,b);
    { int r=-1, k=sscanf(s,"PUT %d %d %d",&a,&b,&r); if(k>=2){ if(k==3&&(r<0||r>3)) return "ERR facing 0 to 3"; const char*e=start(J_PUT,a,b); if(e[0]=='O') wantR=k==3?r:-1; return e; } }
    if(sscanf(s,"LIFT %7s",up)==1){ bool u=!strcmp(up,"UP"); if(!u&&strcmp(up,"DOWN")) return "ERR LIFT UP or DOWN"; if(fabsf(v)>.01f||fabsf(w)>.02f) return "ERR still moving"; if(u&&!liftKnown) return "ERR LIFT DOWN first";
      if(!u&&carrying&&known&&shelf[x][y]) return "ERR a shelf is parked there"; job=J_NONE; mode=RUN; beginLift(u); return "OK"; }
    return "ERR unknown command"; }
  void beginLift(bool u){ leg=LIFT; liftS=1.5f; liftAt=in.ms; homing=!u; liftGoal=u?LIFT_MM:-2.f; liftUp=u; trusted=liftKnown; if(!u) liftKnown=false; say(u?"lifting":"lowering"); }
  // ---- moves between cells
  void beginTurn(int n){ squared=false; int t=(n-h)&3; leg=TURN; turnDir=t==3?-1:1; legTh=th; h=n; sawLine=false; lostAt=t==2?3.14159f:1.5708f; say("turning"); }
  void beginRoll(){ squared=false; leg=ROLL; legOdo=odo; crossAt=-1; onCross=darkN()>=7; passed=false; lostAt=odo; clearAt=0; say(carrying?"carrying":"driving"); }
  void next(){
    if(x==tx&&y==ty){ if(job==J_FETCH&&!liftUp){ beginLift(true); return; } if(job==J_PUT&&liftUp){ int g=(wantR-carryR)&3; if(wantR>=0&&g!=h){ beginTurn(g); return; } if(!squared){ leg=SQUARE; sqAt=sqOk=in.ms; sqAvg=.004f; say("squaring up"); return; } beginLift(false); return; } job=J_NONE; mode=IDLE; done=true; say("arrived"); return; }
    int n=route(tx,ty); if(n<0){ job=J_NONE; mode=IDLE; say("no clear way"); return; } 
    if(n!=h){ if(shelf[x][y]&&!carrying){ repark=true; beginLift(true); return; } beginTurn(n); return; }     // the legs leave no room to turn under a parked shelf: lift it, turn with it, put it back
    if(repark){ repark=false; beginLift(false); return; } beginRoll(); }
  float obstacleLimit(bool dock){                                                      // speed that still stops short of whatever the sensors see
    if(in.ms-in.tofAt>SENSOR_OLD||in.tof[1]<0||(!dock&&(in.tof[0]<0||in.tof[2]<0))) return -1;
    float d=in.tof[1]; if(!dock){ d=std_min(d,in.tof[0]); d=std_min(d,in.tof[2]); } float s=dock?NEAR_DOCK:NEAR_STOP; return d<=s?0:sqrtf(2*DECEL*.7f*(d-s))+.02f; }
  static float std_min(float a,float b){ return a<b?a:b; }
  void run(){
    if(leg==NONE){ vG=wG=0; if(fabsf(v)<.005f&&fabsf(w)<.01f&&fabsf(mL)<.01f&&fabsf(mR)<.01f){ if(in.ms-settle>250) next(); } else settle=in.ms; return; }
    if(leg==LIFT){ vG=wG=0; float z0=liftZ; liftS=toward(liftS,LIFT_V,20*DT); liftZ=toward(liftZ,liftGoal,liftS*DT); out.liftV=(liftZ-z0)/DT;
      if(!homing&&liftZ>=LIFT_MM-.01f&&in.ms-liftAt>200){ if(in.liftHome){ liftKnown=false; fault("lift did not move"); return; } leg=NONE; settle=in.ms; if(job==J_FETCH||repark){ carrying=true; if(known){ carryR=((shelf[x][y]?shelf[x][y]-1:0)-h)&3; shelf[x][y]=0; } } if(job==J_NONE){ mode=IDLE; say("lift is up"); } }
      if(homing&&in.liftHome){ bool slipped=trusted&&liftZ>1.5f; homing=false; out.liftV=0; liftZ=0; liftGoal=0; liftKnown=true; if(carrying){ if(known) shelf[x][y]=1+((carryR+h)&3); carrying=false; } leg=NONE; settle=in.ms; if(job==J_NONE){ mode=IDLE; say("lift is down"); } if(slipped) fault("lift lost steps: check load and grease"); }
      else if(homing&&liftZ<=liftGoal+.01f){ if(liftGoal>-3){ liftGoal=-LIFT_MM-4; } else fault("lift did not reach the bottom"); }
      return; }
    int n=darkN(); float sum=0,sw=0; for(int i=0;i<8;i++){ float d=in.line[i]>.25f?in.line[i]:0; sum+=d; sw+=d*(3.5f-i)*.008f; } if(n>0&&n<7) linePos=sw/sum;    // metres, left positive
    if(leg==SQUARE){ vG=0; if(n>0&&n<7) sqAvg+=.1f*(linePos-sqAvg); else sqOk=in.ms;                                   // turn on the spot until the line ahead is dead centre, so shelves are not left twisted
      if(fabsf(sqAvg)>.0008f) sqOk=in.ms; wG=fabsf(sqAvg)>.0005f?lim(sqAvg/SENS_X*3.f+(sqAvg>0?.06f:-.06f),.3f):0;
      if(in.ms-sqOk>200){ squared=true; leg=NONE; settle=in.ms; wG=0; } else if(in.ms-sqAt>6000) fault("cannot square up on the line"); return; }
    if(leg==TURN){ vG=0; float a=(th-legTh)*turnDir, left=lostAt-a;
      if(a>lostAt-.30f&&n>0&&n<7&&fabsf(linePos)<.006f){ leg=NONE; settle=in.ms; wG=0; w=lim(w,.3f); return; }
      if(left<-.35f){ fault("no line after turning"); return; } float s=sqrtf(2*WACC*.5f*(left>0?left:0)); s=s>W_TURN?W_TURN:s; if(s<.35f) s=.35f; wG=turnDir*s; return; }
    // ROLL: follow the line to the next crossing, then on until the wheels stand on it
    float go=odo-legOdo; bool target=false; { static const int dx[4]={1,0,-1,0},dy[4]={0,1,0,-1}; int p=x+dx[h],q=y+dy[h]; target=inGrid(p,q)&&shelf[p][q]; }
    if(n>=7){ if(!onCross&&go>.15f&&crossAt<0){ crossAt=odo; if(fabsf(go+SENS_X-PITCH)>.08f){ fault("crossing in the wrong place"); return; } } onCross=true; lostAt=odo; } else { onCross=false; if(n>0) lostAt=odo; }
    if(odo-lostAt>.06f){ fault("line lost"); return; } if(crossAt<0&&go+SENS_X>PITCH+.06f){ fault("crossing missing"); return; }
    float left=crossAt<0?PITCH-go:crossAt+SENS_X+.0095f-odo; bool dock=target&&go>.05f;                       // crossing is seen at its near edge: half the tape further is its middle
    float cap=dock?V_DOCK:carrying?V_LOAD:V_GO, o=obstacleLimit(dock||target); if(o<0){ fault("distance sensor not answering"); return; }
    if(o<=0){ waiting=true; clearAt=in.ms; } else if(waiting&&in.ms-clearAt>1000) waiting=false; if(waiting){ vG=wG=0; say("waiting: something is in the way"); if(fabsf(v)<.01f) lostAt=odo; return; } if(note[0]=='w') say(carrying?"carrying":"driving");
    float s=sqrtf(2*DECEL*.6f*(left>0?left:0)); cap=std_min(cap,o); vG=std_min(cap,s<.04f?.04f:s); float e=(n>0&&n<7)?linePos:0; wG=lim((e*6.f)*(.12f+v)/SENS_X*.9f,1.0f);
    if(left<=.001f){ static const int dx[4]={1,0,-1,0},dy[4]={0,1,0,-1}; x+=dx[h]; y+=dy[h]; leg=NONE; settle=in.ms; vG=v=0; wG=0; } }
  // ---- every 5 ms
  void step(const In &i){
    in=i; if(fresh){ pL=in.encL; pR=in.encR; fresh=false; say("ready: LIFT DOWN, then HOME"); }
    float dl=(in.encL-pL)*M_CNT, dr=(in.encR-pR)*M_CNT; pL=in.encL; pR=in.encR; odo+=(dl+dr)/2; th+=(dr-dl)/TRACK; mL+=.25f*(dl/DT-mL); mR+=.25f*(dr/DT-mR);
    out.liftV=0;
    if(!in.power&&mode!=FAULT){ liftKnown=liftKnown&&leg!=LIFT; fault("E-stop pressed"); }
    if(in.batt<BATT_OFF){ if(!lowAt) lowAt=in.ms; else if(in.ms-lowAt>3000&&mode!=FAULT) fault("battery empty"); } else lowAt=0;
    if((in.bumpF||in.bumpR)&&mode==RUN&&leg!=LIFT) fault("bumper hit");
    if(mode==FAULT||mode==IDLE){ v=w=vG=wG=0; iL=iR=0; out.pwmL=out.pwmR=0; stuckL=stuckR=wrongAt=0; return; }
    if(mode==MANUAL){ if(in.ms-lastMan>DEADMAN) vG=wG=0; float o=obstacleLimit(false); if(vG>0){ if(o<0) vG=std_min(vG,.10f); else vG=std_min(vG,o); } if(vG<-.15f) vG=-.15f; if(carrying){ vG=lim(vG,V_LOAD); wG=lim(wG,.8f); }
      if(in.bumpF){ if(vG>0) vG=0; if(v>0) v=0; wG=0; } if(in.bumpR){ if(vG<0) vG=0; if(v<0) v=0; wG=0; } }
    else run();
    if(mode==FAULT||mode==IDLE) { out.pwmL=out.pwmR=0; return; }
    v=toward(v,vG,(fabsf(vG)<fabsf(v)?DECEL:ACC)*DT*1.5f); w=toward(w,wG,WACC*DT*(leg==ROLL?4.f:1.f));
    wheel(v-w*TRACK/2,mL,iL,out.pwmL,stuckL); if(mode!=FAULT) wheel(v+w*TRACK/2,mR,iR,out.pwmR,stuckR); if(mode==FAULT) out.pwmL=out.pwmR=0; }
  void wheel(float g,float m,float &I,float &pwm,uint32_t &stuck){
    if(fabsf(g)<.002f&&fabsf(m)<.01f){ I=0; pwm=0; stuck=0; return; }
    float e=g-m; I=lim(I+e*6.f*DT,.6f); pwm=lim(g/.78f+(g>0?.04f:g<0?-.04f:0)+e*1.2f+I,1.f);
    bool wrong=fabsf(g)>.03f&&m*g<0&&fabsf(m)>.03f, bad=wrong||(fabsf(g)>.03f&&fabsf(m)<.15f*fabsf(g)&&fabsf(pwm)>.15f);
    if(bad){ if(!stuck) stuck=in.ms; else if(in.ms-stuck>(wrong?250u:800u)) fault(wrong?"wheel turns the wrong way: check wiring":"wheel blocked or encoder dead"); } else stuck=0; }
};
}

// Standing, walking and carrying. The balance idea: the "capture point" (where the robot would tip towards) is steered
// by moving the pressure point under the feet, and if that isn't enough, by changing where the next foot lands.
#pragma once
#include "robot.hpp"
struct Hands{ bool on=false; V3 p[2]; Mat3 R[2]; double w=30; };   // wanted hand places, in the frame between the feet or the world
struct Control{
  Robot r; Balance b; const double dt=.002; double W=P("W",.22), Tds=P("DS",.14), Tss0=P("SS",.55),Tss=Tss0, H=P("LIFT",.04), zc; double om; bool walking=false; double t=0; int st=L; Foot at[2]; double lift[2]={0,0};
  Foot goal; bool haveGoal=false; Vec px,py,cx,cy; V3 liftP; double liftYaw; Foot tgt; V3 adj; bool closing=false; int steps=0; double chestLean=0,crouch=P("CROUCH",.027); Vec u; Hands hands; Vec qPost; double landT=0; bool landed=true; double yawRef=0; V3 comRef; V3 pcmd; double footLoad[2]={0,0}; V3 stopRef; double maxErr=0; double standW=1;
  Control(const string&x):r(x),b(r){ u.assign(r.m->nu,0); qPost.assign(r.m->nq,0); post("shoulder_roll",-9); post("elbow",20); post("hip_roll",-1); post("knee",35); post("hip_pitch",18); post("ankle_pitch",-17); post("shoulder_pitch",-4); zc=.76; om=sqrt(9.81/zc); }
  void post(const string&n,double deg){ for(string s:{"_l","_r"}) qPost[r.qadr(n+s)]=deg*M_PI/180; }
  static V3 off(const Foot&f,double lat,double fwd){ return f.p+turn(yawR(f.yaw),{lat,-fwd,0}); }
  static double side(int s){ return s==L?1:-1; }
  V3 centre(int s)const{ return off(at[s],-side(s)*.006,0); }                       // aim a little inside the middle of the sole
  Foot mid(int s,const Foot&f)const{ Foot m=f; m.p=off(f,-side(s)*W/2,0); return m; }
  Foot next(int s,const Foot&stance)const{                                         // where foot s should land, one step closer to the goal
    Foot m=mid(1-s,stance); V3 e=turn(yawR(-m.yaw),goal.p-m.p); double f=-e.y,l=e.x,dy=wrap(goal.yaw-m.yaw); double far=hypot(f,l);
    double k=min(1.,min(f>0?P("STRIDE",.16)/max(f,1e-6):.12/max(-f,1e-6),.07/max(fabs(l),1e-6))); f*=k; l*=k; { double ty=r.load>.8?P("LTURN",.12):.2; dy=clampd(dy,-ty,ty); } { /* small strides while there is still a lot of turning to do, growing smoothly as the turn finishes */ (void)far; double g=clampd((.75-fabs(wrap(goal.yaw-m.yaw)))/.55,0,1),top=r.load>.8?P("LSTRIDE",.10):.16; double lim=.03+(top-.03)*g; f=clampd(f,-min(lim,r.load>.8?.07:.12),lim); }
    Foot q; q.yaw=wrap(m.yaw+dy); V3 c=m.p+turn(yawR(m.yaw),{l,-f,0}); q.p=c; q.p=off(q,side(s)*W/2,0); q.p.z=0; return q; }
  bool there(int s)const{ if(!haveGoal) return true; Foot m=mid(s,at[s]); return hypot(m.p.x-goal.p.x,m.p.y-goal.p.y)<.012&&fabs(wrap(m.yaw-goal.yaw))<.03; }
  bool near(int s,double e)const{ Foot m=mid(s,at[s]); return hypot(m.p.x-goal.p.x,m.p.y-goal.p.y)<e&&fabs(wrap(m.yaw-goal.yaw))<.06; }
  // the wanted pressure point over the next steps, and the capture point path that goes with it (worked out backwards)
  void plan(double ds,double wait){
    px.clear(); py.clear(); int s=st; Foot f[2]={at[L],at[R]}; V3 from=pcmd; auto seg=[&](V3 a,V3 c,double T){ int n=T/dt; for(int i=0;i<n;i++){ double k=(i+1.)/n; px.push_back(a.x+(c.x-a.x)*k); py.push_back(a.y+(c.y-a.y)*k); } };
    if(wait>0) seg(from,from,wait); for(int k=0;k<4;k++){ V3 c=off(f[s],-side(s)*.006,0); seg(from,c,k?Tds:ds-wait); seg(c,c,Tss); f[1-s]=k?next(1-s,f[s]):tgt; from=c; s=1-s;
      Foot m0=mid(L,f[L]),m1=mid(R,f[R]); auto done=[&](const Foot&m){ return hypot(m.p.x-goal.p.x,m.p.y-goal.p.y)<.012&&fabs(wrap(m.yaw-goal.yaw))<.03; }; if(done(m0)&&done(m1)) break; }
    V3 e=(f[L].p+f[R].p)*.5; seg(from,e,.35); seg(e,e,.8); stopRef=e; int n=px.size(); cx.resize(n); cy.resize(n); double x=e.x,y=e.y,q=exp(-om*dt); for(int i=n-1;i>=0;i--){ x=px[i]+(x-px[i])*q; y=py[i]+(y-py[i])*q; cx[i]=x; cy[i]=y; } }
  void startStep(int stance,double ds,double wait=0){ ds+=wait; st=stance; t=0; dsNow=ds; int s=1-st; tgt=next(s,at[st]); liftP=at[s].p; liftYaw=at[s].yaw; adj={0,0,0}; plan(ds,wait); steps++; if(SLOG){ Foot m=mid(st,at[st]); V3 xi=r.com+r.vcom*(1/om); V3 e=turn(yawR(-m.yaw),goal.p-m.p),d=turn(yawR(-m.yaw),V3{xi.x-cx[0],xi.y-cy[0],0}); V3 w=turn(yawR(-at[st].yaw),tgt.p-at[st].p); printf("  step %d on %s: goal ahead %.3f side %.3f turn %.2f | foot goes side %.3f fwd %.3f turn %.2f | balance off by side %.3f fwd %.3f wait %.2f\n",steps,st==L?"left":"right",-e.y,e.x,wrap(goal.yaw-m.yaw),w.x,-w.y,wrap(tgt.yaw-at[st].yaw),d.x,-d.y,wait); } landed=false; } double dsNow=.14;
  void walkTo(V3 p,double yaw){ goal.p=p; goal.p.z=0; goal.yaw=yaw; haveGoal=true; }
  Foot midNow()const{ Foot m; m.p=(at[L].p+at[R].p)*.5; m.yaw=atan2(sin(at[L].yaw)+sin(at[R].yaw),cos(at[L].yaw)+cos(at[R].yaw)); return m; }
  // q,v: joint angles and speeds; load: upward force on each foot from its load cells
  void tick(const double*q,const double*v,const double*load){
    if(tare<=0) tare=r.mass; if(zeroing&&!walking) tare+=((load[L]+load[R])/9.81-tare)*dt/.25; // zero the foot scales while the hands are empty
    if(weigh&&!walking&&!holdLoad){ double e=clampd((load[L]+load[R])/9.81-tare,0,12); r.load+=(e-r.load)*dt/.25; } else if(!weigh) r.load=max(0.,r.load-dt*4); r.update(q,v); int nv=r.nv; for(int s:{L,R}){ footLoad[s]=load[s]; } double w=(r.mass+r.load)*9.81;
    V3 xi=r.com+r.vcom*(1/om); double maxL[2]={2.5*w,2.5*w}; V3 dref,xref;
    if(!walking){ for(int s:{L,R}) at[s]=r.foot(s); if(haveGoal&&!(there(L)&&there(R))){ walking=true; Foot m=midNow(); V3 e=turn(yawR(-m.yaw),goal.p-m.p); startStep(e.x>0?R:L,P("DS0",1.1)); }
      V3 in=xi; in.z=0; V3 was=in; double mx[2]={2.5*w,2.5*w}; pcmd=pcmd; inside(in,mx); V3 o=was-in; if(!walking&&hypot(o.x,o.y)>.004){ walking=true; recovers++; Foot m=midNow(); goal=m; goal.p=m.p+o*(P("RGO",.12)/hypot(o.x,o.y)); goal.p.z=0; haveGoal=true; catching=true; Tss=P("RSS",.30); startStep(load[L]>load[R]?L:R,P("RDS",.04)); } }
    if(walking){ int s=1-st; at[st]=r.foot(st); t+=dt; double T=dsNow+Tss;
      if(t<dsNow) maxL[s]=1.3*w*clampd((dsNow-t)/(dsNow<.3?dsNow:.3),0,1); else maxL[s]=0;
      double ts=t-dsNow; if(ts>.55*Tss&&load[s]>.12*w){ at[s]=r.foot(s); int was=st; bool calm=near(L,.03)&&near(R,.03)&&hypot(xi.x-(at[L].p.x+at[R].p.x)/2,xi.y-(at[L].p.y+at[R].p.y)/2)<.09; if((there(L)&&there(R))||calm){ walking=false; haveGoal=false; catching=false; Tss=Tss0; pcmd=centre(st); } else startStep(s,Tds,max(0.,T-t)); (void)was; }
    }
    if(walking){ int i=min((int)(t/dt),(int)px.size()-1); xref={cx[i],cy[i],0}; V3 pr{px[i],py[i],0}; V3 e=xi-xref; e.z=0; maxErr=max(maxErr,hypot(e.x,e.y)); double k=1+P("KD",3.2)/om; V3 p=pr+e*k; V3 want=p; inside(p,maxL); pcmd=p;
      int s=1-st; double T=dsNow+Tss; if(t>dsNow+.04){ double left=max(T-t,.0),g=exp(om*left); V3 can=(p-pr)*(g-1); V3 miss=e*g-can; Foot n=next(s,at[st]); V3 lm=turn(yawR(-at[st].yaw),miss); lm.x=clampd(lm.x,-.16,.16); { double my=catching?.4:.2; lm.y=clampd(lm.y,-my,my); } if(hypot(miss.x,miss.y)<.012) lm={0,0,0};
        V3 a=turn(yawR(at[st].yaw),lm); adj=adj+(a-adj)*(catching?.2:.08); if(left>.05){ V3 q=n.p+adj; V3 rel=turn(yawR(-at[st].yaw),q-at[st].p); double mn=P("MIN",.165); if(side(s)*rel.x<mn) rel.x=side(s)*mn; if(side(s)*rel.x>.46) rel.x=side(s)*.46; tgt.p=at[st].p+turn(yawR(at[st].yaw),rel); tgt.p.z=0; tgt.yaw=n.yaw; } }
    } else { V3 c=(centre(L)+centre(R))*.5; V3 a=pcmd; xref=c; V3 e=xi-c; e.z=0; V3 p=c+e*(1+3.0/om); inside(p,maxL); pcmd=p; }
    // --- wanted accelerations
    b.begin(maxL); Vec Jp(3*nv),Jr(3*nv),Dp(3*nv),Dr(3*nv); auto dot=[&](const Vec&J){ V3 o; mju_mulMatVec(&o.x,J.data(),v,3,nv); return o; };
    double zr=comZ(q); V3 ca{om*om*(r.com.x-pcmd.x),om*om*(r.com.y-pcmd.y),120*(zr-r.com.z)-20*r.vcom.z}; double wc[3]={P("WC",1000),P("WC",1000),P("WCZ",20)}; b.task(r.Jcom.data(),&ca.x,wc,3);
    for(int s:{L,R}){ bool sw=walking&&s==1-st&&t>=dsNow; const double*Rf=r.d->site_xmat+9*r.soleS[s]; V3 p=r.site(r.soleS[s]); mj_jac(r.m,r.d,Jp.data(),Jr.data(),&p.x,r.footB[s]); mj_jacDot(r.m,r.d,Dp.data(),Dr.data(),&p.x,r.footB[s]); V3 vp=dot(Jp),vr=dot(Jr),ap,ar;
      if(!sw){ ap=vp*-30.; ar=vr*-30.; V3 e=rotErr(yawR(at[s].yaw),Rf); ar=ar+V3{e.x,e.y,0}*60.; double wt[3]={800,800,800}; ap=ap-dot(Dp); ar=ar-dot(Dr); b.task(Jp.data(),&ap.x,wt,3); double w2[3]={60,60,P("WTY",60)}; b.task(Jr.data(),&ar.x,w2,3); }
      else { double ts=t-dsNow,Th=Tss-.05,k=clampd(ts/Th,0,1),h=k*k*k*(10-15*k+6*k*k),hd=30*k*k*(1-k)*(1-k)/Th; V3 to=tgt.p; V3 pd=liftP+(to-liftP)*h,vd=(to-liftP)*hd; double u1=clampd(ts/(.42*Tss),0,1),u2=clampd((ts-.42*Tss)/(.52*Tss),0,1); auto sm=[](double x){return x*x*x*(10-15*x+6*x*x);}; auto sd=[](double x){return 30*x*x*(1-x)*(1-x);};
        pd.z=H*(sm(u1)-sm(u2)); vd.z=H*(sd(u1)/(.42*Tss)-sd(u2)/(.52*Tss)); if(ts>.94*Tss){ pd.z=-(ts-.94*Tss)*.25; vd.z=-.25; }
        V3 e=pd-p,ev=vd-vp; ap=e*P("KS",500)+ev*P("KSD",42); ap=ap-dot(Dp); double ws=P("WS",60),wt[3]={ws,ws,ws}; b.task(Jp.data(),&ap.x,wt,3); double y=liftYaw+wrap(tgt.yaw-liftYaw)*h; V3 er=rotErr(yawR(y),Rf); ar=er*400.+vr*-36.; ar=ar-dot(Dr); double w2[3]={12,12,P("WSY",2)}; b.task(Jr.data(),&ar.x,w2,3); } }
    Foot m=midNow(); if(walking){ int s=1-st; double k=clampd((t-dsNow)/Tss,0,1); m.yaw=at[st].yaw+wrap(liftYaw+wrap(tgt.yaw-liftYaw)*k-at[st].yaw)/2; }
    yawRef+=clampd(wrap(m.yaw-yawRef),-1.2*dt,1.2*dt); const double*Rp=r.d->xmat+9*r.pelB; mj_jacBody(r.m,r.d,Jp.data(),Jr.data(),r.pelB); { V3 e=rotErr(yawR(yawRef),Rp),vr=dot(Jr),ar=e*180.+vr*-26.; double wo=P("WO",15),wt[3]={wo,wo,walking?P("WYAW",1):10}; b.task(Jr.data(),&ar.x,wt,3); }
    for(size_t i=6;i<r.C.size();i++){ int a=r.C[i]; if(a==r.waistBend) continue; int j=r.m->dof_jntid[a],qa=r.m->jnt_qposadr[j]; const char*nm=mj_id2name(r.m,mjOBJ_JOINT,j); bool arm=strstr(nm,"shoulder")||strstr(nm,"arm_")||strstr(nm,"elbow")||strstr(nm,"wrist"),up=strstr(nm,"waist")||strstr(nm,"neck")||strstr(nm,"head"); double wt=arm?(hands.on?P("WARM",6):1.2):up?(strstr(nm,"waist")?(walking?P("WWAIST",.3):4):4):.02,kp=arm?(hands.on?200:60):up?150:20; double qs=qPost[qa];
      if(arm&&!hands.on&&!steady&&walking&&strstr(nm,"shoulder_pitch")){ int sd=strstr(nm,"_l")?L:R; V3 f=turn(yawR(-yawRef),r.site(r.soleS[1-sd])-r.com); qs+=clampd(-f.y*P("ARM",2),-.5,.5); }
      b.joint(a,kp*(qs-q[qa])-2*sqrt(kp)*v[a],wt); }
    { double e=chestLean-q[r.waistBendQ]; b.fix(r.waistBend,clampd(-v[r.waistBend]*20,-5,5)); (void)e; }
    if(hands.on) for(int s:{L,R}){ V3 p=r.site(r.gripS[s]); mj_jac(r.m,r.d,Jp.data(),Jr.data(),&p.x,r.palmB[s]); mj_jacDot(r.m,r.d,Dp.data(),Dr.data(),&p.x,r.palmB[s]); Foot f=refFrame(); V3 goalP=f.p+turn(yawR(f.yaw),hands.p[s]); ik(s,goalP,mul(yawR(f.yaw),hands.R[s])); V3 e=goalP-p; double l=mju_norm3(&e.x); if(l>.03) e=e*(.03/l); V3 a=e*220.+(dot(Jp)-refVel())*-28.; a=a-dot(Dp); double wt[3]={hands.w,hands.w,hands.w}; b.task(Jp.data(),&a.x,wt,3); V3 er=rotErr(mul(yawR(f.yaw),hands.R[s]),r.d->site_xmat+9*r.gripS[s]); double ln=mju_norm3(&er.x); if(ln>.25) er=er*(.25/ln); a=er*150.+dot(Jr)*-24.; double wr=P("HR",2),w2[3]={wr,wr,wr}; b.task(Jr.data(),&a.x,w2,3); }
    if(!b.solve(u.data(),v)) held++; u[r.waistBendA]=chestLean;
    // the arm motors also hold position themselves (their built-in position loop), which beats joint friction
    for(auto&a:r.A){ const char*n=a.name.c_str(); double K=strstr(n,"shoulder")?80:strstr(n,"elbow")?60:strstr(n,"arm_yaw")?40:strstr(n,"wrist")?25:0; if(K>0){ if(!hands.on&&!steady) K*=.15; double lim=a.l.peak; u[a.id]=clampd(u[a.id]+K*clampd(qPost[a.q]-q[a.q],-.15,.15)-K*.03*v[a.dof],-lim,lim); } } }
  // arm angles that put a hand at a wanted place, improved a little every tick from where they were
  mjData*k=0; void ik(int s,V3 p,const Mat3&Rw){ static const char*N[6]={"shoulder_pitch","shoulder_roll","arm_yaw","elbow","wrist_twist","wrist_bend"}; if(!k) k=mj_makeData(r.m); int nv=r.nv; Vec Jp(3*nv),Jr(3*nv); mju_copy(k->qpos,r.d->qpos,r.m->nq); int qa[6],dv[6]; double lo[6],hi[6]; for(int i=0;i<6;i++){ int j=r.joint(string(N[i])+(s==L?"_l":"_r")); qa[i]=r.m->jnt_qposadr[j]; dv[i]=r.m->jnt_dofadr[j]; lo[i]=r.m->jnt_range[2*j]+.03; hi[i]=r.m->jnt_range[2*j+1]-.03; }
    for(int it=0;it<3;it++){ for(int i=0;i<6;i++) k->qpos[qa[i]]=qPost[qa[i]]; mj_kinematics(r.m,k); mj_comPos(r.m,k); V3 h{k->site_xpos[3*r.gripS[s]],k->site_xpos[3*r.gripS[s]+1],k->site_xpos[3*r.gripS[s]+2]}; V3 e=p-h,w=rotErr(Rw,k->site_xmat+9*r.gripS[s]); double n=mju_norm3(&e.x); if(n>.05) e=e*(.05/n); n=mju_norm3(&w.x); if(n>.2) w=w*(.2/n); mj_jac(r.m,k,Jp.data(),Jr.data(),&h.x,r.palmB[s]); double A[36]={0},b[6]={0}; const double wp=5,wo=.4; for(int i=0;i<6;i++){ for(int c=0;c<3;c++){ double a=Jp[c*nv+dv[i]]*wp,o=Jr[c*nv+dv[i]]*wo; b[i]+=a*e[c]*wp+o*w[c]*wo; for(int j=0;j<6;j++) A[i*6+j]+=a*Jp[c*nv+dv[j]]*wp+o*Jr[c*nv+dv[j]]*wo; } A[i*7]+=.02; } mju_cholFactor(A,6,0); double dx[6]; mju_cholSolve(dx,A,b,6); for(int i=0;i<6;i++) qPost[qa[i]]=clampd(qPost[qa[i]]+clampd(dx[i],-.006,.006),lo[i],hi[i]); } }
  void armPose(double pitch,double roll,double yaw,double el,double tw,double be){ post("shoulder_pitch",pitch); post("shoulder_roll",roll); post("arm_yaw",yaw); post("elbow",el); post("wrist_twist",tw); post("wrist_bend",be); }
  int held=0,recovers=0; double tare=0; bool zeroing=false; const bool SLOG=getenv("SLOG"); bool catching=false; double comShift=0; bool holdLoad=false,steady=false,handsWorld=false,weigh=false;
  // hands are guided relative to the pelvis while carrying, or to a fixed place while reaching
  // keep the pelvis at its height; the wanted height of the balance point follows from where the arms and load are now
  double comZ(const double*q)const{ return -crouch-q[2]+r.com.z; }
  Foot refFrame()const{ Foot f; if(handsWorld) return f; f.p={r.d->xpos[3*r.pelB],r.d->xpos[3*r.pelB+1],0}; f.yaw=yawOf(r.d->xmat+9*r.pelB); return f; }
  V3 refVel()const{ if(handsWorld) return{0,0,0}; return{r.d->qvel[0],r.d->qvel[1],0}; }
  // keep the pressure point inside the feet that are carrying weight
  void inside(V3&p,const double*maxL)const{ const double hx=.034,hy=.074; double w=(r.mass+r.load)*9.81; bool on[2]={maxL[L]>.15*w,maxL[R]>.15*w}; if(on[L]&&on[R]){ V3 a=at[L].p,c=at[R].p; V3 ab=c-a; double L2=ab.x*ab.x+ab.y*ab.y,k=clampd(((p.x-a.x)*ab.x+(p.y-a.y)*ab.y)/L2,0,1); V3 n=a+ab*k; Foot f{n,yawRef}; box(p,f,hx,hy); } else { int s=on[L]?L:R; box(p,at[s],hx,hy); } }
  static void box(V3&p,const Foot&f,double hx,double hy){ V3 e=turn(yawR(-f.yaw),p-f.p); e.x=clampd(e.x,-hx,hx); e.y=clampd(e.y,-hy,hy); e.z=0; p=f.p+turn(yawR(f.yaw),e); }
};

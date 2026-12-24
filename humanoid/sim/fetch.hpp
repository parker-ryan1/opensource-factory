// The shop job: walk to the bench, slide both hands under the tote's rims, lift, carry it to the other bench, set it down.
#pragma once
#include "world.hpp"
#include <functional>
inline void fetch(Control&c,World&w,std::function<void(double)> go,bool dbg){
  const double GY=P("GY",-.115),REACH=P("REACH",.36),RIM=.170-.006,THICK=.0135; auto fail=[&](const char*s){ printf("  stopped: %s\n",s); };
  auto tote=[&]{ V3 p{w.d->qpos[w.toteQ],w.d->qpos[w.toteQ+1],w.d->qpos[w.toteQ+2]}; return p; }; auto toteTilt=[&]{ return acos(clampd(w.d->xmat[9*w.toteB+8],-1,1))*57.3; };
  auto say=[&](const char*s){ V3 t=tote(); printf("  %5.1f s  %-34s tote %.3f %.3f %.3f tilt %.1f  carrying %.1f kg  hands L %.3f %.3f %.3f R %.3f %.3f %.3f\n",w.d->time,s,t.x,t.y,t.z,toteTilt(),c.r.load,c.r.site(c.r.gripS[L]).x,c.r.site(c.r.gripS[L]).y,c.r.site(c.r.gripS[L]).z,c.r.site(c.r.gripS[R]).x,c.r.site(c.r.gripS[R]).y,c.r.site(c.r.gripS[R]).z); if(getenv("HDBG")) printf("         palm up L %.2f R %.2f  pelvis lean %.1f  limits %s\n",-w.d->site_xmat[9*c.r.gripS[L]+6],w.d->site_xmat[9*c.r.gripS[R]+6],acos(w.d->xmat[9*c.r.pelB+8])*57.3,c.b.limits().c_str()); if(getenv("HDBG")){ const double*gR=w.d->site_xmat+9*c.r.gripS[L]; printf("         left fingers point %.2f up, tote pitch %.1f\n",-gR[8],asin(clampd(w.d->xmat[9*w.toteB+7],-1,1))*57.3); for(int i=0;i<w.d->ncon;i++){ auto&q=w.d->contact[i]; int a=w.m->geom_bodyid[q.geom[0]],b=w.m->geom_bodyid[q.geom[1]]; if((a==w.toteB)==(b==w.toteB)) continue; int o=a==w.toteB?b:a; const char*nm=mj_id2name(w.m,mjOBJ_BODY,o); if(strstr(nm,"bench")||strstr(nm,"_r")) continue; double f[6],l[3],z[3]; mj_contactForce(w.m,w.d,i,f); for(int k=0;k<3;k++) z[k]=q.pos[k]-w.d->xpos[3*w.toteB+k]; mju_mulMatTVec3(l,w.d->xmat+9*w.toteB,z); printf("         %s touches tote at %.3f %.3f %.3f  %.1f N  normal %.2f %.2f %.2f\n",nm,l[0],l[1],l[2],f[0],q.frame[0],q.frame[1],q.frame[2]); } } };
  Mat3 up[2]; { double l[9]={0,-1,0, 0,0,1, -1,0,0},r[9]={0,1,0, 0,0,1, 1,0,0}; memcpy(up[L].m,l,72); memcpy(up[R].m,r,72); }
  auto walk=[&](V3 p,double yaw){ c.walkTo(p,yaw); double t=0; go(.1); while(c.haveGoal&&!w.fallen&&t<70){ go(.1); t+=.1; } go(.6); return !w.fallen&&!c.haveGoal; };
  if(getenv("HDBG")) setbuf(stdout,0);
  // move both hands together to a place given for the left hand in the frame f; the right hand mirrors it
  auto hands=[&](Foot f,V3 to,double speed){ V3 a=c.hands.p[L]; Foot now=c.handsWorld?Foot():c.refFrame(); auto local=[&](V3 g){ return turn(yawR(-f.yaw),g-f.p); }; (void)now; V3 st=local(a),sr=local(c.hands.p[R]); double d=max({fabs(to.x-st.x),fabs(to.y-st.y),fabs(to.z-st.z)}),T=max(.3,d/speed*1.5*P("SLOW",3)); int n=T/.02; for(int i=1;i<=n&&!w.fallen;i++){ double k=(double)i/n; k=k*k*k*(10-15*k+6*k*k); for(int s:{L,R}){ V3 g{s==L?to.x:-to.x,to.y,to.z}; V3 l=s==L?st+(g-st)*k:sr+(g-sr)*k; c.hands.p[s]=f.p+turn(yawR(f.yaw),l); c.hands.R[s]=mul(yawR(f.yaw),up[s]); } go(.02); } if(getenv("HDBG")) say("  hands moved"); };
  go(1); std::normal_distribution<double> N(0,1); V3 seen=tote(); seen.x+=N(w.g)*.004*w.noise; seen.y+=N(w.g)*.004*w.noise; double bench=seen.z; say("tote seen on the bench");
  // arms up first, a little back from the bench: ease the joints to a ready pose with the palms up
  if(!walk({seen.x,seen.y+REACH+.30,0},0)) return fail("could not reach the bench"); say("near the bench");
  { double a[6]={-4,-9,0,20,0,0},b[6]={-8,-20,0,86,86,10}; for(int i=1;i<=200;i++){ double k=i/200.,q[6]; k=k*k*(3-2*k); for(int j=0;j<6;j++) q[j]=a[j]+(b[j]-a[j])*k; c.armPose(q[0],q[1],q[2],q[3],q[4],q[5]); go(.02); } go(.5); } c.steady=true;
  if(!walk({seen.x,seen.y+REACH,0},0)) return fail("could not reach the bench"); say("at the bench");
  Foot f; f.p=seen; f.p.z=bench; f.yaw=0; c.handsWorld=true; for(int s:{L,R}){ c.hands.p[s]=c.r.site(c.r.gripS[s]); c.hands.R[s]=up[s]; } c.hands.on=true; c.hands.w=P("HW",30);
  double under=RIM-THICK; hands(f,{.33,REACH-.22,under-.02},.5); hands(f,{.33,GY,under-.025},.6); hands(f,{.275,GY,under-.025},.2); c.zeroing=true; go(1.2); c.zeroing=false; say("hands under the rims");
  c.weigh=true; const double IN=P("IN",.250); hands(f,{IN,GY,under+.004},.08); go(.6); say("taking the weight"); for(int i=0;i<20;i++){ w.curl[L]=w.curl[R]=.1+(P("CURL",.8)-.1)*(i+1)/20; go(.1); } hands(f,{IN,GY,under+.09},.12); go(.5); say("lifted");
  if(tote().z<bench+.05) return fail("the tote did not come up");
  // hold the hands still relative to the body and carry
  c.handsWorld=false; Foot b=c.refFrame(); for(int s:{L,R}){ V3 e=turn(yawR(-b.yaw),c.hands.p[s]-b.p); c.hands.p[s]={(s==L?1:-1)*IN,e.y,e.z}; c.hands.R[s]=up[s]; } go(.8); c.holdLoad=true; if(P("JHOLD",1)){ c.hands.on=false; c.steady=true; go(.5); } c.hands.w=P("CHW",30); say("ready to carry");
  if(getenv("STOPUP")) return;
  // the foot load cells tell the robot whether it still has the tote
  double had=c.r.load; auto holding=[&]{ c.holdLoad=false; go(.8); bool ok=c.r.load>had*.6; c.holdLoad=true; return ok; };
  if(!walk({seen.x,seen.y+REACH+.30,0},0)) return fail("fell stepping back"); say("backed away"); if(!holding()) return fail("dropped the tote"); double B=M_PI/2;
  // aim with where the tote really sits in front of the body, from the arm joint angles
  Foot bd=c.midNow(); V3 hd=turn(yawR(-bd.yaw),(c.r.site(c.r.gripS[L])+c.r.site(c.r.gripS[R]))*.5-bd.p); double ahead=-hd.y+GY+P("SLIDE",.022); double bx=1.665-ahead,by=-.35;
  if(!walk({bx-.30,by,0},B)) return fail("fell while carrying"); say("turned and carried"); if(!holding()) return fail("dropped the tote"); if(!walk({bx,by,0},B)) return fail("fell at the second bench"); say("at the second bench"); if(!holding()) return fail("dropped the tote");
  f.p=tote(); f.p.z=bench; Foot m=c.refFrame(); if(!c.hands.on){ for(int s:{L,R}){ V3 e=turn(yawR(-m.yaw),c.r.site(c.r.gripS[s])-m.p); c.hands.p[s]=e; } c.hands.on=true; } c.hands.w=P("HW",30); f.yaw=m.yaw; f.p=m.p+turn(yawR(m.yaw),{0,c.hands.p[L].y-GY,0}); f.p.z=bench; for(int s:{L,R}) c.hands.p[s]=m.p+turn(yawR(m.yaw),c.hands.p[s]); c.handsWorld=true;
  hands(f,{IN,GY,under+.01},.12); c.holdLoad=false; hands(f,{IN,GY,under-.008},.05); for(int i=0;i<20;i++){ w.curl[L]=w.curl[R]=P("CURL",.8)*(1-(i+1)/20.); go(.1); } hands(f,{.275,GY,under-.03},.08); c.weigh=c.holdLoad=false; go(.5); say("set down"); hands(f,{.33,GY,under-.025},.2); hands(f,{.33,REACH-.22,under-.02},.4); c.hands.on=false; c.armPose(-8,-20,0,86,86,10); go(1);
  if(!walk({bx-.35,by,0},B)) return fail("fell backing off"); say("done"); V3 e=tote(); bool ok=fabs(e.z-bench)<.01&&toteTilt()<2&&hypot(e.x-1.665,e.y+.35)<.08; printf("  %s: tote %.0f mm from its mark, tilt %.1f deg\n",ok?"DELIVERED":"NOT DELIVERED",hypot(e.x-1.665,e.y+.35)*1000,toteTilt()); w.motors(); }

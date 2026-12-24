// The robot as its own control program sees it: joints, motors, and a whole-body balance solver.
// Every 2 ms the solver picks joint accelerations and foot forces that best follow the wanted motion, while keeping
// every motor inside its torque and speed limits and every foot force inside the friction cone.
#pragma once
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
#include <mujoco/mujoco.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
#include <string>
#include <vector>
#include <random>
using Vec=std::vector<double>; using std::max; using std::min; using std::string;
struct V3{ double x=0,y=0,z=0; double&operator[](int i){return (&x)[i];} double operator[](int i)const{return (&x)[i];} };
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};} inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};} inline V3 operator*(V3 a,double k){return{a.x*k,a.y*k,a.z*k};}
inline double clampd(double v,double a,double b){return v<a?a:v>b?b:v;} inline double wrap(double a){return atan2(sin(a),cos(a));}
#include <chrono>
inline double P(const char*n,double d){ const char*e=getenv(n); return e?atof(e):d; }   // lets a test try another setting without a rebuild
inline double clk(){ return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
struct Mat3{ double m[9]={1,0,0,0,1,0,0,0,1}; };
inline Mat3 mul(const Mat3&a,const Mat3&b){Mat3 r; mju_mulMatMat(r.m,a.m,b.m,3,3,3); return r;} inline V3 turn(const Mat3&a,V3 v){V3 r; mju_mulMatVec3(&r.x,a.m,&v.x); return r;}
inline Mat3 rot(V3 ax,double t){ double q[4]; mju_axisAngle2Quat(q,&ax.x,t); Mat3 r; mju_quat2Mat(r.m,q); return r; } inline Mat3 yawR(double t){return rot({0,0,1},t);}
inline V3 rotErr(const Mat3&want,const double*is){ double a[9]; mju_mulMatMatT(a,want.m,is,3,3,3); double q[4],v[3]; mju_mat2Quat(q,a); mju_quat2Vel(v,q,1); return{v[0],v[1],v[2]}; }
inline double yawOf(const double*R){ return atan2(R[3]-R[1],R[0]+R[4]); }
enum{L=0,R=1};
constexpr double KR=25./55.;                 // ankle roll per crank turn, from the calf linkage
struct Lim{ double peak,rated,w0; double at(double w,double dir)const{ double s=w*dir>0?fabs(w):0; return peak*clampd((w0-s)/(.5*w0),0,1); } };  // full torque to half speed, then falling to nothing at no-load speed
struct Foot{ V3 p; double yaw=0; };

struct Robot{
  mjModel*m; mjData*d; int nv; std::vector<int> C; std::vector<int> dofOf,qOf; int nc; Vec M; int soleS[2],gripS[2],footB[2],palmB[2],pelB,chestB; double mass,load=0; V3 com,vcom; Vec Jcom;
  struct Act{ int id,dof,q; Lim l; string name; }; std::vector<Act> A; int calf[2][2],dp[2],dr[2],waistBend,waistBendQ,waistBendA; std::vector<int> col;
  int body(const char*n){ int i=mj_name2id(m,mjOBJ_BODY,n); if(i<0){printf("no body %s\n",n); exit(2);} return i; }
  int joint(const string&n){ int i=mj_name2id(m,mjOBJ_JOINT,n.c_str()); if(i<0){printf("no joint %s\n",n.c_str()); exit(2);} return i; }
  int dof(const string&n){ return m->jnt_dofadr[joint(n)]; } int qadr(const string&n){ return m->jnt_qposadr[joint(n)]; }
  Robot(const string&xml){
    char e[1000]=""; m=mj_loadXML(xml.c_str(),0,e,1000); if(!m){printf("%s\n",e); exit(2);} d=mj_makeData(m); nv=m->nv; M.resize(nv*nv);
    const char*S="lr"; for(int s:{L,R}){ string t=string("_")+S[s]; soleS[s]=mj_name2id(m,mjOBJ_SITE,("sole"+t).c_str()); gripS[s]=mj_name2id(m,mjOBJ_SITE,("grip"+t).c_str()); footB[s]=body(("foot"+t).c_str()); palmB[s]=body(("palm"+t).c_str()); dp[s]=dof("ankle_pitch"+t); dr[s]=dof("ankle_roll"+t); calf[s][0]=mj_name2id(m,mjOBJ_ACTUATOR,("calf_a"+t).c_str()); calf[s][1]=mj_name2id(m,mjOBJ_ACTUATOR,("calf_b"+t).c_str()); }
    pelB=body("pelvis"); chestB=body("chest"); mass=m->body_subtreemass[pelB]; waistBend=dof("waist_bend"); waistBendQ=qadr("waist_bend"); waistBendA=mj_name2id(m,mjOBJ_ACTUATOR,"waist_bend");
    for(int i=0;i<6;i++) C.push_back(i);
    for(string n:{"waist_turn","waist_bend","neck_turn","head_nod"}) C.push_back(dof(n));
    for(string t:{"_l","_r"}) for(string n:{"hip_pitch","hip_roll","hip_yaw","knee","ankle_pitch","ankle_roll","shoulder_pitch","shoulder_roll","arm_yaw","elbow","wrist_twist","wrist_bend"}) C.push_back(dof(n+t));
    nc=C.size(); col.assign(nv,-1); for(int i=0;i<nc;i++) col[C[i]]=i;
    for(int a=0;a<m->nu;a++) if(m->actuator_trntype[a]==mjTRN_JOINT&&a!=waistBendA){ int j=m->actuator_trnid[2*a]; Act x{a,m->jnt_dofadr[j],m->jnt_qposadr[j],{m->actuator_user[3*a],m->actuator_user[3*a+1],m->actuator_user[3*a+2]},mj_id2name(m,mjOBJ_ACTUATOR,a)}; A.push_back(x); }
    Jcom.resize(3*nv);
  }
  // take in the joint angles and speeds, then work out positions, weights and bias forces
  void update(const double*q,const double*v){
    mju_copy(d->qpos,q,m->nq); mju_copy(d->qvel,v,nv); mj_fwdPosition(m,d); mj_fwdVelocity(m,d); mj_fullM(m,d,M.data());
    mj_jacSubtreeCom(m,d,Jcom.data(),pelB); com={d->subtree_com[3*pelB],d->subtree_com[3*pelB+1],d->subtree_com[3*pelB+2]};
    if(load>.05){ V3 g=(site(gripS[L])+site(gripS[R]))*.5; Vec j(3*nv); double k=load/(mass+load); com=com*(1-k)+g*k; for(double&x:Jcom) x*=1-k; for(int s:{L,R}){ mj_jacSite(m,d,j.data(),0,gripS[s]); mju_addToScl(Jcom.data(),j.data(),k/2,3*nv); } }
    mju_mulMatVec(&vcom.x,Jcom.data(),v,3,nv);
  }
  V3 site(int s)const{ return{d->site_xpos[3*s],d->site_xpos[3*s+1],d->site_xpos[3*s+2]}; }
  Foot foot(int s)const{ return{site(soleS[s]),yawOf(d->site_xmat+9*soleS[s])}; }
};

// Weighted least squares with hard limits, solved by MuJoCo's quadratic solver
struct Balance{
  Robot&r; int nf=0,n; Vec H,g,lo,hi,A,al,ah,x,work; std::vector<int> act; Vec Jf; std::vector<V3> rays; std::vector<int> rfoot; double mu=.55; int fails=0; std::vector<int> last; int ln=0,lm=0; double tQP=0,tA=0;
  Balance(Robot&r):r(r){}
  void begin(const double*maxLoad){ // maxLoad[s]: greatest upward force allowed on each foot
    int nv=r.nv,nc=r.nc; std::vector<Vec> cols; rays.clear(); rfoot.clear(); Vec J(3*nv); hiRay.clear();
    for(int s:{L,R}) if(maxLoad[s]>1){ const double*Rm=r.d->site_xmat+9*r.soleS[s]; V3 c=r.site(r.soleS[s]); Mat3 F; memcpy(F.m,Rm,72); double yb=.082,yf=-.082;
      for(double ex:{-.041,.041}) for(double ey:{yf,yb}){ V3 p=c+turn(F,{ex,ey,0}); mj_jac(r.m,r.d,J.data(),0,&p.x,r.footB[s]);
        for(int k=0;k<4;k++){ V3 f{mu*.7071*(k&1?1:-1),mu*.7071*(k&2?1:-1),1}; Vec c1(nc); for(int i=0;i<nc;i++){ int a=r.C[i]; c1[i]=J[a]*f.x+J[nv+a]*f.y+J[2*nv+a]*f.z; } cols.push_back(c1); rays.push_back(f); rfoot.push_back(s); hiRay.push_back(maxLoad[s]/4); } } }
    nf=cols.size(); n=nc+nf; H.assign(n*n,0); g.assign(n,0); Jf.assign(nc*nf,0); for(int k=0;k<nf;k++) for(int i=0;i<nc;i++) Jf[i*nf+k]=cols[k][i];
    lo.assign(n,-2000); hi.assign(n,2000); for(int k=0;k<nf;k++){ lo[nc+k]=0; hi[nc+k]=hiRay[k]; H[(nc+k)*(n+1)]=2e-5; } for(int i=0;i<nc;i++) H[i*(n+1)]=1e-4;
  } Vec hiRay;
  // want: J*acceleration = target (J has one row per nv)
  void task(const double*J,const double*want,const double*w,int k){ int nc=r.nc; for(int t=0;t<k;t++) if(w[t]>0){ double c[80]; for(int i=0;i<nc;i++) c[i]=J[t*r.nv+r.C[i]]; for(int i=0;i<nc;i++) if(c[i]!=0){ double a=w[t]*c[i]; g[i]-=a*want[t]; double*h=&H[i*n]; for(int j=0;j<nc;j++) h[j]+=a*c[j]; } } }
  void joint(int dof,double want,double w){ int i=r.col[dof]; H[i*(n+1)]+=w; g[i]-=w*want; }
  void fix(int dof,double acc){ int i=r.col[dof]; lo[i]=hi[i]=acc; }
  // returns torques for every actuator in u; false if no answer was found (the last good one is then kept)
  bool solve(double*u,const double*v){
    int nc=r.nc,nv=r.nv; Vec h(nc); for(int i=0;i<nc;i++) h[i]=r.d->qfrc_bias[r.C[i]];
    if(r.load>.05){ Vec J(3*nv); for(int s:{L,R}){ mj_jacSite(r.m,r.d,J.data(),0,r.gripS[s]); for(int i=0;i<nc;i++) h[i]+=J[2*nv+r.C[i]]*r.load*9.81/2; } }
    // stay inside the joint limits
    for(int j=0;j<r.m->njnt;j++){ int a=r.m->jnt_dofadr[j]; if(r.m->jnt_type[j]!=mjJNT_HINGE||r.col[a]<0||a==r.waistBend) continue; double q=r.d->qpos[r.m->jnt_qposadr[j]],a0=r.m->jnt_range[2*j]+.01,a1=r.m->jnt_range[2*j+1]-.01,T=.04; int i=r.col[a]; lo[i]=clampd(2/(T*T)*(a0-q-v[a]*T),-2000,1000); hi[i]=clampd(2/(T*T)*(a1-q-v[a]*T),-1000,2000); if(lo[i]>hi[i]) lo[i]=hi[i]; }
    int nt=0; for(auto&a:r.A) if(r.col[a.dof]>=0) nt++; int m=6+nt+4; A.assign(m*n,0); al.assign(m,0); ah.assign(m,0); auto row=[&](int k,int dof,double s){ int i=r.col[dof]; for(int j=0;j<nc;j++) A[k*n+j]+=s*r.M[r.C[i]*nv+r.C[j]]; for(int j=0;j<nf;j++) A[k*n+nc+j]-=s*Jf[i*nf+j]; al[k]-=s*h[i]; ah[k]-=s*h[i]; };
    for(int k=0;k<6;k++) row(k,k,1); int k=6;
    for(auto&a:r.A) if(r.col[a.dof]>=0){ row(k,a.dof,1); al[k]-=.95*a.l.at(v[a.dof],-1); ah[k]+=.95*a.l.at(v[a.dof],1); k++; }
    Lim cal{17,6,42.9}; for(int s:{L,R}) for(int c:{0,1}){ double q=c?1:-1,w=v[r.dp[s]]+q*KR*v[r.dr[s]]; row(k,r.dp[s],.5); row(k,r.dr[s],q*.5/KR); al[k]-=.95*cal.at(w,-1); ah[k]+=.95*cal.at(w,1); k++; }
    x.assign(n,0); if(ln==n&&lm==m) act=last; else act.assign(n+m,0); ln=n; lm=m; double t0=clk(); static Vec wk; wk.resize(n*n+(n+m)*(2*n+m+13)); Vec th(n+m,1e10),cp(n+m,0); for(int i=6;i<m;i++){ th[n+i]=2000; cp[n+i]=1e-4; } for(int i=0;i<nc;i++) if(lo[i]<hi[i]){ th[i]=2000; cp[i]=1e-2; }
    int ok=mju_QP(x.data(),0,act.data(),wk.data(),H.data(),g.data(),n,lo.data(),hi.data(),A.data(),al.data(),ah.data(),m,th.data(),cp.data());
    tQP+=clk()-t0; last=act; if(ok<0){ fails++; ln=0; if(getenv("QPDEBUG")) printf("solver %d\n",ok); return false; }
    auto tau=[&](int dof){ int i=r.col[dof]; double t=h[i]; for(int j=0;j<nc;j++) t+=r.M[r.C[i]*nv+r.C[j]]*x[j]; for(int j=0;j<nf;j++) t-=Jf[i*nf+j]*x[nc+j]; return t; };
    for(auto&a:r.A) if(r.col[a.dof]>=0) u[a.id]=tau(a.dof); for(int s:{L,R}){ double p=tau(r.dp[s]),q=tau(r.dr[s]); u[r.calf[s][0]]=p/2-q/(2*KR); u[r.calf[s][1]]=p/2+q/(2*KR); }
    return true; }
  string limits(){ string o; if((int)last.size()<n) return o; for(int i=0;i<r.nc;i++) if(last[i]&&lo[i]<hi[i]) o+=string(mj_id2name(r.m,mjOBJ_JOINT,r.m->dof_jntid[r.C[i]]))+(last[i]>0?"^ ":"v "); int k=6; for(auto&a:r.A) if(r.col[a.dof]>=0){ if(last[n+k]) o+="T:"+a.name+" "; k++; } for(int s:{0,1}) for(int c:{0,1}){ if(last[n+k]) o+=string("T:calf")+"ab"[c]+"_"+"lr"[s]+" "; k++; } int f=0; for(int j=0;j<nf;j++) if(last[r.nc+j]>0) f++; if(f) o+="load"+std::to_string(f); return o; }
  V3 force(int s){ V3 f; for(int k=0;k<nf;k++) if(rfoot[k]==s) f=f+rays[k]*x[r.nc+k]; return f; }
};

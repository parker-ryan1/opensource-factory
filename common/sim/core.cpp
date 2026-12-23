// Wraps one machine's real control code for the Python simulations. Built by common/sim/shop.py.
#include "../axis_core.h"
#include MACHINE_H
#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C"
#endif
using namespace axis;
API Core* make_core(){ Core*c=new Core(CFG,N_AXES,HOME_ORDER,NEED_DOOR); c->rule=RULE; return c; }
API void free_core(Core*c){ delete c; }
API int n_axes(){ return N_AXES; }
API void axis_info(int k,char*name,float*lo,float*hi,int*dir){ *name=CFG[k].name; *lo=CFG[k].lo; *hi=CFG[k].hi; *dir=CFG[k].homeDir; }
API const char* core_cmd(Core*c,const char*s){ return c->cmd(s); }
// real: true positions, changed here. jam: bit per axis that will not turn. bits: 1 power, 2 door, 4 probe, 8.. aux. swBroken: bit per switch with a broken wire. Runs until n steps, an event, or the probe distance is reached
API int core_run(Core*c,float*real,int n,int bits,int jam,int swBroken,int probeAxis,float probeAt,float probeSign,char*ev,unsigned char*on){
  In in=c->in; for(int i=0;i<n;i++){ in.ms+=2; for(int k=0;k<N_AXES;k++){ if(bits&1&&!(jam>>k&1)) real[k]+=c->out.vel[k]*DT; in.sw[k]=(swBroken>>k&1)||(CFG[k].homeDir<0?real[k]<=CFG[k].lo:CFG[k].homeDir>0&&real[k]>=CFG[k].hi); in.enc[k]=real[k]+31; }
    in.power=bits&1; in.door=bits>>1&1; in.probe=(bits>>2&1)||(probeAxis>=0&&(real[probeAxis]-probeAt)*probeSign>=0); for(int k=0;k<4;k++) in.aux[k]=bits>>(3+k)&1;
    c->step(in); for(int k=0;k<NO;k++) on[k]=c->out.on[k]; if(c->event[0]){ strcpy(ev,c->event); c->event[0]=0; return i+1; } } ev[0]=0; return n; }

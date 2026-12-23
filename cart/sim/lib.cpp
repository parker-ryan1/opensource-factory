// The pretend workshop as a library, for the factory controller's simulation. Built by control/sim.py
#include "world.h"
#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C"
#endif
using namespace sim;
API World* rb_new(int seed,int W,int H){ World*w=new World; w->init(seed,W,H); w->step(); return w; }
API void rb_free(World*w){ delete w; }
API void rb_add(World*w,int a,int b){ w->add(a,b); }
API const char* rb_cmd(World*w,const char*s){ return w->c.cmd(s); }
API void rb_step(World*w,int n){ while(n-->0) w->step(); }
API void rb_power(World*w,int on){ w->power=on; }
API void rb_place(World*w,int i,float x,float y){ if(i<0){ w->np=0; return; } w->pe[w->np++]={x,y,.07f}; }
API void rb_get(World*w,float*o){ o[0]=w->x; o[1]=w->y; o[2]=w->th; o[3]=w->held; o[4]=w->crashes; o[5]=w->ns; for(int i=0;i<w->ns;i++){ o[6+3*i]=w->sh[i].x; o[7+3*i]=w->sh[i].y; o[8+3*i]=w->sh[i].th; } }

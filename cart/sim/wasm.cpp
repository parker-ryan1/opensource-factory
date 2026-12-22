// Browser version: the same control code and pretend workshop, built to WebAssembly by build_page.py
#include "world.h"
using namespace sim; static World *w=nullptr; static char buf[200];
#define X(n) extern "C" __attribute__((export_name(#n)))
X(w_init) void w_init(int seed){ delete w; w=new World; w->init(seed,5,4); w->step(); w->add(2,1); w->add(4,2); w->add(1,3); w->add(3,3); }
X(w_step) void w_step(int n){ while(n-->0) w->step(); }
X(w_buf) char* w_buf(){ return buf; }
X(w_cmd) const char* w_cmd(){ return w->c.cmd(buf); }
X(w_get) float w_get(int i){ switch(i){ case 0:return w->x; case 1:return w->y; case 2:return w->th; case 3:return w->z; case 4:return w->ns; case 5:return w->held; case 6:return w->crashes; case 7:return w->np; case 8:return w->in.tof[0]; case 9:return w->in.tof[1]; case 10:return w->in.tof[2]; case 11:return w->power; case 12:return w->vl; case 13:return w->vr; } if(i>=100&&i<300){ auto&s=w->sh[(i-100)/4]; int k=(i-100)%4; return k==0?s.x:k==1?s.y:s.th; } if(i>=300){ auto&p=w->pe[(i-300)/4]; int k=(i-300)%4; return k==0?p.x:k==1?p.y:p.r; } return 0; }
X(w_person) void w_person(float x,float y){ for(int i=0;i<w->np;i++) if(hypotf(w->pe[i].x-x,w->pe[i].y-y)<.15f){ w->pe[i]=w->pe[--w->np]; return; } if(w->np<8) w->pe[w->np++]={x,y,.07f}; }
X(w_power) void w_power(int on){ w->power=on; }

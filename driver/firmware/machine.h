// Screwdriving robot: X head, Y table, Z head height (0 = as drawn, -26 = lowest)
#pragma once
#define MACHINE "screwdriving robot"
const axis::Cfg CFG[]={{'X',-150,150,150,800,30,-1,false,0},{'Y',-120,95,150,800,30,-1,false,0},{'Z',-26,20,20,200,8,1,false,0}};
const int N_AXES=3; const char HOME_ORDER[]="ZXY"; const bool NEED_DOOR=true;                       // the head lifts first
inline const char* RULE(const float*a,const float*b,const bool*){
  bool side=fabsf(a[0]-b[0])>.01f||fabsf(a[1]-b[1])>.01f; if(side&&(a[2]<19.9f||b[2]<19.9f)) return "lift the head before moving sideways"; return nullptr; }
const int PIN_STEP[]={25,27,4}, PIN_DIR[]={26,14,13}, PIN_SW[]={32,33,15}, PIN_POWER=36, PIN_DOOR=34, PIN_PROBE=35, PIN_AUX[]={18,19,-1,-1}, PIN_OUT[]={5,16,23,17,-1,-1,-1,-1};   // pins 34 and 35 need a 10k resistor to 3.3 V. probe: driver pushed up on its springs. aux0 screw held (vacuum switch), aux1 driver at its torque limit. out0 light, out1 driver on, out2 vacuum pump, out3 vent valve
const float STEPS_MM[]={80,80,1600}, ENC_MM=1; const bool FLIP[]={false,false,false};

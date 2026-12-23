// Bin lift station: X reach (0 = pulled in), Y sideways, Z height of the tray's top
#pragma once
#define MACHINE "bin lift station"
const axis::Cfg CFG[]={{'X',0,215,80,400,25,-1,false,0},{'Y',-130,130,120,500,30,-1,false,0},{'Z',200,765,20,60,8,-1,true,2}};
const int N_AXES=3; const char HOME_ORDER[]="XYZ"; const bool NEED_DOOR=true;                       // X homes first, so the hook is out of the shelf before anything else moves
inline const char* RULE(const float*a,const float*b,const bool*){
  bool side=fabsf(a[1]-b[1])>.01f, up=fabsf(a[2]-b[2])>.01f, reach=fabsf(a[0]-b[0])>.01f;
  if((a[0]>1||b[0]>1)&&side) return "pull the hook in before moving sideways"; if(reach&&up) return "reach and lift one at a time"; if(a[0]>1&&fabsf(a[2]-b[2])>17) return "pull the hook in before moving up or down"; return nullptr; }
const int PIN_STEP[]={25,27,4}, PIN_DIR[]={26,14,13}, PIN_SW[]={32,33,15}, PIN_POWER=36, PIN_DOOR=16, PIN_PROBE=17, PIN_AUX[]={18,19,-1,-1}, PIN_OUT[]={5,-1,-1,-1,-1,-1,-1,-1};   // aux0 bin on the tray, aux1 shelf in place. out0 busy light
const float STEPS_MM[]={101.86f,80,1600}, ENC_MM=2; const bool FLIP[]={false,false,false};             // X 20-tooth module 1 pinion, Y 20-tooth GT2, Z 2 mm lead; 3200 steps a turn

// Box packing cell: P plunger (0 = up, 209 = box floor pushed onto the table), S slide (0 = behind the forming place), T label feed in mm
#pragma once
#define MACHINE "box packing cell"
const axis::Cfg CFG[]={{'P',0,209,60,300,15,-1,false,0},{'S',0,930,150,500,40,-1,false,0},{'T',-20,4000,150,500,10,0,false,0}};
const int N_AXES=3; const char HOME_ORDER[]="PST"; const bool NEED_DOOR=true;                       // the plunger lifts first
inline const char* RULE(const float*a,const float*b,const bool*){
  bool pl=fabsf(a[0]-b[0])>.01f, sl=fabsf(a[1]-b[1])>.01f; if(sl&&(a[0]>1||b[0]>1)) return "lift the plunger before the slide moves"; if(pl&&a[1]>1) return "bring the slide back before the plunger moves"; return nullptr; }
const int PIN_STEP[]={25,27,4}, PIN_DIR[]={26,14,13}, PIN_SW[]={32,33,15}, PIN_POWER=36, PIN_DOOR=16, PIN_PROBE=17, PIN_AUX[]={18,19,23,-1}, PIN_OUT[]={5,-1,-1,-1,-1,-1,-1,-1};   // probe: gap sensor at the peel edge, on between labels. aux0 blank in place, aux1 FILLED button, aux2 box at the filling place. out0 light: waiting for a person
const float STEPS_MM[]={400,80,42.44f}, ENC_MM=1; const bool FLIP[]={false,false,false};              // 8 mm lead screw; 20-tooth GT2; 24 mm roller

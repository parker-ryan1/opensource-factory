// Print farm unloader: X jaw (0 = pulled back over the tray, 305 = in front), Z height of the tray's top
#pragma once
#define MACHINE "print farm unloader"
const axis::Cfg CFG[]={{'X',0,305,60,300,20,-1,false,0},{'Z',160,1240,13,40,8,-1,true,3}};
const int N_AXES=2; const char HOME_ORDER[]="XZ"; const bool NEED_DOOR=true;                        // the jaw homes first, so it is out of the printer before the tray moves
inline const char* RULE(const float*a,const float*b,const bool*){
  bool reach=fabsf(a[0]-b[0])>.01f, up=fabsf(a[1]-b[1])>.01f; if(reach&&up) return "reach and lift one at a time"; if(a[0]>1&&fabsf(a[1]-b[1])>16) return "pull the jaw back before moving up or down"; return nullptr; }
const int PIN_STEP[]={25,4}, PIN_DIR[]={26,13}, PIN_SW[]={32,15}, PIN_POWER=36, PIN_DOOR=16, PIN_PROBE=-1, PIN_AUX[]={18,19,23,-1}, PIN_OUT[]={5,-1,-1,-1,-1,-1,-1,-1};   // aux0 sheet on the tray, aux1 and aux2 printer 0 and 1 finished and cool. out0 busy light, out1 close the jaw
const float STEPS_MM[]={80,2400}, ENC_MM=1.3333f; const bool FLIP[]={false,false};                   // Z: 3200 steps x 30 worm over 40 mm; the angle sensor is on the worm's motor side, 1.33 mm a turn
#define HAS_SERVO
const axis::Servo SERVOS[]={{33,1,-1,1300,1900,1300}};                                               // jaw open, closed

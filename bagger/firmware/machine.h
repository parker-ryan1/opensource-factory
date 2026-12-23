// Counting and bagging machine: A disc angle in degrees, no home switch: the slot eye finds the notches
#pragma once
#define MACHINE "counting and bagging machine"
const axis::Cfg CFG[]={{'A',-400,4000,120,900,10,0,false,0}};
const int N_AXES=1; const char HOME_ORDER[]="A"; const bool NEED_DOOR=true;
inline const char* RULE(const float*,const float*,const bool*on){ return on[1]?"open the sealing bar before counting":nullptr; }
const int PIN_STEP[]={25}, PIN_DIR[]={26}, PIN_SW[]={32}, PIN_POWER=36, PIN_DOOR=16, PIN_PROBE=17, PIN_AUX[]={18,19,33,-1}, PIN_OUT[]={5,-1,23,-1,-1,-1,-1,-1};   // probe: light gate, counts in N. aux0 slot eye sees a notch, aux1 bag is hung, aux2 thermostat says hot. out0 light, out1 close the sealing bar, out2 allow the heater
const float STEPS_MM[]={8.8889f}, ENC_MM=1; const bool FLIP[]={false};                              // 3200 steps a turn
#define HAS_SERVO
#define PROBE_LATCH                                                                                 // catches a part that falls through the gate between two looks
const axis::Servo SERVOS[]={{27,1,-1,600,2400,600}};                                                // half a turn: open, closed

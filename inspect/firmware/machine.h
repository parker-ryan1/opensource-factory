// Inspection station: no stepper axes in use; a servo sweeper, two lights and a load cell
#pragma once
#define MACHINE "inspection station"
const axis::Cfg CFG[]={{'X',0,1,1,1,1,0,false,0}};                                                   // a stand-in axis, so HOME and the E-stop work as on the other machines
const int N_AXES=1; const char HOME_ORDER[]="X"; const bool NEED_DOOR=false;
inline const char* RULE(const float*,const float*,const bool*on){ return nullptr; }
const int PIN_STEP[]={25}, PIN_DIR[]={26}, PIN_SW[]={32}, PIN_POWER=36, PIN_DOOR=-1, PIN_PROBE=-1, PIN_AUX[]={18,-1,-1,-1}, PIN_OUT[]={5,-1,-1,23,19,-1,-1,-1};   // aux0 start button. out0 busy light, out1 sweep to the good bin, out2 sweep to the reject bin, out3 glowing plate, out4 ring light
const float STEPS_MM[]={1}, ENC_MM=1; const bool FLIP[]={false};
#define HAS_SERVO
const axis::Servo SERVOS[]={{33,1,2,1500,2200,800}};                                                // 270 degree servo: 7.4 us a degree, so 95 degrees each way
#define PIN_HX_DATA 16
#define PIN_HX_CLOCK 17

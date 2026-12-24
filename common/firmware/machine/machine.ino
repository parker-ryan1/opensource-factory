/* One ESP32 program for all the stepper machines (bin lift, print unloader, storage tower and so on). ESP32 DevKit V1, Arduino-ESP32 core 3.x, no extra libraries.
 * Before uploading, copy the machine's own firmware/machine.h and common/axis_core.h into this folder. All decisions are in those two files.
 * Commands come over USB at 115200, one per line; see axis_core.h. The E-stop cuts motor power through a relay without help from this program; PIN_POWER only reports it.
 */
#include <Arduino.h>
#include <Wire.h>
#include <esp_task_wdt.h>
#include "axis_core.h"
#include "machine.h"
axis::Core core(CFG,N_AXES,HOME_ORDER,NEED_DOOR); SemaphoreHandle_t lock; hw_timer_t*tick; const int TICK=40000;   // step pulses are counted, so position cannot drift from rounding
volatile int32_t inc[4]={0,0,0,0}; volatile uint32_t ph[4]={0,0,0,0}; volatile bool hi[4]={false,false,false,false};
void IRAM_ATTR pulse(){ for(int k=0;k<N_AXES;k++){ if(hi[k]){ digitalWrite(PIN_STEP[k],LOW); hi[k]=false; } uint32_t a=inc[k]<0?-inc[k]:inc[k], was=ph[k]; ph[k]=was+a; if(ph[k]<was){ digitalWrite(PIN_STEP[k],HIGH); hi[k]=true; } } }
#ifdef PROBE_LATCH
volatile bool seen=false; void IRAM_ATTR sawIt(){ seen=true; }
#endif
#ifdef HAS_SERVO
void servos(const bool*on){ for(const axis::Servo&v:SERVOS){ int us=on[v.outA]?v.usA:v.outB>=0&&on[v.outB]?v.usB:v.rest; ledcWrite(v.pin,(uint32_t)(us*65536.0/20000)); } }
#endif
#ifdef PIN_HX_DATA
bool weigh(long&sum){ sum=0; for(int k=0;k<8;k++){ uint32_t t=millis(); while(digitalRead(PIN_HX_DATA)){ if(millis()-t>300) return false; delay(1); } uint32_t v=0; portDISABLE_INTERRUPTS(); for(int i=0;i<25;i++){ digitalWrite(PIN_HX_CLOCK,HIGH); delayMicroseconds(1); if(i<24) v=v<<1|digitalRead(PIN_HX_DATA); digitalWrite(PIN_HX_CLOCK,LOW); delayMicroseconds(1); } portENABLE_INTERRUPTS(); sum+=(int32_t)(v<<8)>>8; } sum/=8; return true; }   // HX711, middle of 8 readings
#endif
float turns=0; int rawWas=-1; bool angleOk=true;
void readAngle(){ Wire.beginTransmission(0x36); Wire.write(0x0C); if(Wire.endTransmission(false)||Wire.requestFrom(0x36,2)!=2){ angleOk=false; return; } int r=(Wire.read()&15)<<8; r|=Wire.read(); if(rawWas>=0){ int d=r-rawWas; if(d>2048) d-=4096; if(d<-2048) d+=4096; turns+=d/4096.f; } rawWas=r; }   // AS5600 on the lead screw
void control(void*){
  esp_task_wdt_add(NULL); TickType_t t=xTaskGetTickCount(); axis::In in; int off=0; float ph0[4]={0,0,0,0};
  for(;;){ vTaskDelayUntil(&t,pdMS_TO_TICKS(2)); esp_task_wdt_reset(); in.ms=millis(); for(int k=0;k<N_AXES;k++){ in.sw[k]=digitalRead(PIN_SW[k]); if(CFG[k].enc){ readAngle(); in.enc[k]=angleOk?turns*ENC_MM:1e6f; } }   // switches are normally closed to ground: a broken wire reads as pressed
    off=digitalRead(PIN_POWER)?0:off+1; in.power=off<3; in.door=PIN_DOOR<0||!digitalRead(PIN_DOOR); in.probe=PIN_PROBE>=0&&digitalRead(PIN_PROBE);
#ifdef PROBE_LATCH
    if(seen){ in.probe=true; seen=false; }
#endif
    for(int i=0;i<4;i++) in.aux[i]=PIN_AUX[i]>=0&&!digitalRead(PIN_AUX[i]);
    xSemaphoreTake(lock,portMAX_DELAY); core.step(in); axis::Out o=core.out; char e[96]; strcpy(e,core.event); core.event[0]=0; xSemaphoreGive(lock);
    for(int k=0;k<N_AXES;k++){ digitalWrite(PIN_DIR[k],(o.vel[k]>0)!=FLIP[k]); inc[k]=(int32_t)(o.vel[k]*STEPS_MM[k]*(4294967296.0/TICK)); }
    for(int i=0;i<8;i++) if(PIN_OUT[i]>=0) digitalWrite(PIN_OUT[i],o.on[i]&&in.power); 
#ifdef HAS_SERVO
    servos(o.on);
#endif
    if(e[0]) Serial.println(e); } }
void setup(){
  for(int k=0;k<N_AXES;k++){ pinMode(PIN_STEP[k],OUTPUT); pinMode(PIN_DIR[k],OUTPUT); pinMode(PIN_SW[k],INPUT_PULLUP); } for(int i=0;i<8;i++) if(PIN_OUT[i]>=0){ pinMode(PIN_OUT[i],OUTPUT); digitalWrite(PIN_OUT[i],LOW); }
  pinMode(PIN_POWER,INPUT); if(PIN_DOOR>=0) pinMode(PIN_DOOR,INPUT_PULLUP); if(PIN_PROBE>=0) pinMode(PIN_PROBE,INPUT_PULLUP); for(int i=0;i<4;i++) if(PIN_AUX[i]>=0) pinMode(PIN_AUX[i],INPUT_PULLUP);
  
#ifdef PROBE_LATCH
  attachInterrupt(digitalPinToInterrupt(PIN_PROBE),sawIt,RISING);
#endif
#ifdef HAS_SERVO
  for(const axis::Servo&v:SERVOS) ledcAttach(v.pin,50,16);
#endif
#ifdef PIN_HX_DATA
  pinMode(PIN_HX_DATA,INPUT); pinMode(PIN_HX_CLOCK,OUTPUT); digitalWrite(PIN_HX_CLOCK,LOW);
#endif
  Serial.begin(115200); Wire.begin(21,22); Wire.setClock(400000); core.rule=RULE; lock=xSemaphoreCreateMutex();
  tick=timerBegin(1000000); timerAttachInterrupt(tick,pulse); timerAlarm(tick,1000000/TICK,true,0);
  esp_task_wdt_config_t wd={.timeout_ms=200,.idle_core_mask=0,.trigger_panic=true}; esp_task_wdt_reconfigure(&wd); xTaskCreatePinnedToCore(control,"control",8192,NULL,10,NULL,1); Serial.println(MACHINE " ready"); }
void loop(){                       // the Arduino tools misread "static" on this line, so it starts on the next
  static char b[100]; static uint8_t n=0; while(Serial.available()){ char c=Serial.read(); if(c=='\n'||c=='\r'){ b[n]=0;
#ifdef PIN_HX_DATA
    if(!strcmp(b,"WEIGH")){ long w; if(weigh(w)) Serial.printf("OK %ld\n",w); else Serial.println("ERR scale does not answer"); n=0; continue; }
#endif
    if(n){ xSemaphoreTake(lock,portMAX_DELAY); String r=core.cmd(b); xSemaphoreGive(lock); Serial.println(r); } n=0; } else if(n<sizeof b-1) b[n++]=c; } delay(2); }

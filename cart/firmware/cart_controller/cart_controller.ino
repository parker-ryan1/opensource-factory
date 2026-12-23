/* Shelf robot. ESP32 DevKit V1, Arduino-ESP32 core 3.x, library "VL53L1X" by Pololu. All decisions are in cart_core.h; this file only reads sensors and drives pins.
 * Control: join the robot's own Wi-Fi (name and password are printed on USB at 115200) and open http://192.168.4.1, or type the same commands over USB.
 * The E-stop cuts motor power through a relay without any help from this program. MOTOR_V is measured after that relay, so it shows both E-stop and battery.
 */
#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <Wire.h>
#include <SPI.h>
#include <VL53L1X.h>
#include <esp_task_wdt.h>
#include "cart_core.h"
#include "page.h"
const int PWM_L=25,DIR_L=26,PWM_R=27,DIR_R=14, EA_L=32,EB_L=33,EA_R=34,EB_R=35, STEP=4,SDIR=13,SEN=15, CS=5, BUMP_F=39,BUMP_R=17,LIFT_SW=16, MOTOR_V=36;   // 34 35 36 39 have no pull-ups: fit 10k to 3.3 V on 34, 35, 39
const uint8_t PCF=0x20;                          // PCF8574: P0..P2 switch the three distance sensors on one at a time (left, centre, right)
const float VDIV=6.6f/1000, STEPS_MM=1600/2.0f;  // battery divider 56k over 10k; 8 microsteps, 2 mm screw
const bool FLIP_L=true, FLIP_R=false;            // the motors face each other, so one runs backwards
float DARK[8],LIGHT[8]; volatile int32_t cntL=0,cntR=0; volatile uint8_t qL=0,qR=0;
cart::Core core; SemaphoreHandle_t lock; WebServer web(80); Preferences store; VL53L1X eye[3]; bool eyeOk=false; volatile float seen[3]={-1,-1,-1}; volatile uint32_t seenAt[3]={0,0,0};
const int8_t Q[16]={0,-1,1,0,1,0,0,-1,-1,0,0,1,0,1,-1,0};
void IRAM_ATTR isrL(){ qL=((qL<<2)|(digitalRead(EA_L)<<1)|digitalRead(EB_L))&15; cntL+=FLIP_L?-Q[qL]:Q[qL]; }
void IRAM_ATTR isrR(){ qR=((qR<<2)|(digitalRead(EA_R)<<1)|digitalRead(EB_R))&15; cntR+=FLIP_R?-Q[qR]:Q[qR]; }
int adc(int ch){ digitalWrite(CS,LOW); SPI.transfer(1); int h=SPI.transfer((8+ch)<<4)&3, l=SPI.transfer(0); digitalWrite(CS,HIGH); return (h<<8)|l; }   // MCP3008
void motor(int pwm,int dir,float v,bool flip){ if(flip) v=-v; digitalWrite(dir,v>0); ledcWrite(pwm,(uint32_t)(fabsf(v)*1023)); }
void lift(float v){ static float was=0; if(v==was) return; was=v; digitalWrite(SDIR,v>0); if(v==0) ledcWrite(STEP,0); else ledcWriteTone(STEP,(uint32_t)(fabsf(v)*STEPS_MM)); }
void control(void*){
  esp_task_wdt_add(NULL); TickType_t t=xTaskGetTickCount(); cart::In in; float vm=13; int off=0;
  for(;;){ vTaskDelayUntil(&t,pdMS_TO_TICKS(5)); esp_task_wdt_reset(); in.ms=millis(); in.encL=cntL; in.encR=cntR;
    for(int i=0;i<8;i++){ float d=(adc(i)-LIGHT[i])/(DARK[i]-LIGHT[i]); in.line[i]=constrain(d,0.f,1.f); }
    uint32_t oldest=in.ms; for(int i=0;i<3;i++){ in.tof[i]=seen[i]; if((int32_t)(oldest-seenAt[i])>0) oldest=seenAt[i]; } in.tofAt=oldest;
    in.bumpF=digitalRead(BUMP_F); in.bumpR=digitalRead(BUMP_R); in.liftHome=digitalRead(LIFT_SW);   // normally closed switches to ground: a broken wire reads as pressed
    float v=analogReadMilliVolts(MOTOR_V)*VDIV; off=v<8?off+1:0; in.power=off<4; if(in.power&&v>=8) vm+=.01f*(v-vm); in.batt=vm;
    xSemaphoreTake(lock,portMAX_DELAY); core.step(in); cart::Out o=core.out; xSemaphoreGive(lock);
    motor(PWM_L,DIR_L,o.pwmL,FLIP_L); motor(PWM_R,DIR_R,o.pwmR,FLIP_R); lift(o.liftV); } }
String ask(const char*c){ xSemaphoreTake(lock,portMAX_DELAY); String r=core.cmd(c); String m=(!strncmp(c,"STATUS",6)||!strncmp(c,"DRIVE",5))?"":core.cmd("MAP"); xSemaphoreGive(lock);
  static String saved; if(m.length()&&m!=saved){ saved=m; store.putString("map",m); } return r; }   // remembers where the shelves are after power-off
void calibrate(){ float lo[8],hi[8]; for(int i=0;i<8;i++){ lo[i]=1023; hi[i]=0; } Serial.println("Slide the line sensor slowly across a tape line for 6 seconds"); for(uint32_t t=millis();millis()-t<6000;delay(4)) for(int i=0;i<8;i++){ float a=adc(i); lo[i]=min(lo[i],a); hi[i]=max(hi[i],a); }
  bool good=true; for(int i=0;i<8;i++) good&=hi[i]-lo[i]>200; if(good){ store.putBytes("dark",hi,sizeof hi); store.putBytes("light",lo,sizeof lo); } Serial.println(good?"Saved":"Not enough contrast: check sensor height and tape"); }
void setup(){
  for(int p:{PWM_L,DIR_L,PWM_R,DIR_R,STEP,SDIR,CS,SEN}) pinMode(p,OUTPUT); digitalWrite(SEN,HIGH); digitalWrite(CS,HIGH); for(int p:{EA_L,EB_L,EA_R,EB_R,BUMP_F,MOTOR_V}) pinMode(p,INPUT); pinMode(EA_L,INPUT_PULLUP); pinMode(EB_L,INPUT_PULLUP); pinMode(BUMP_R,INPUT_PULLUP); pinMode(LIFT_SW,INPUT_PULLUP);
  ledcAttach(PWM_L,18000,10); ledcAttach(PWM_R,18000,10); ledcAttach(STEP,1000,10); ledcWrite(PWM_L,0); ledcWrite(PWM_R,0); ledcWrite(STEP,0);
  Serial.begin(115200); SPI.begin(18,19,23,CS); SPI.setFrequency(1000000); store.begin("robot"); lock=xSemaphoreCreateMutex();
  Serial.println("Type C within 3 seconds to calibrate the line sensor"); for(uint32_t t=millis();millis()-t<3000;delay(10)) if(Serial.read()=='C'){ calibrate(); break; }
  if(store.getBytes("dark",DARK,sizeof DARK)!=sizeof DARK||store.getBytes("light",LIGHT,sizeof LIGHT)!=sizeof LIGHT) for(int i=0;i<8;i++){ DARK[i]=800; LIGHT[i]=100; }
  int W,H; char cells[70]=""; String m=store.getString("map",""); if(sscanf(m.c_str(),"OK %d %d %69s",&W,&H,cells)==3&&W>0&&H>0&&W<=cart::NMAX&&H<=cart::NMAX&&(int)strlen(cells)==W*H){ core.W=W; core.H=H; for(int i=0;i<W*H;i++) core.shelf[i%W][i/W]=cells[i]>='0'&&cells[i]<='4'?cells[i]-'0':0; }
  Wire.begin(21,22); Wire.setClock(400000); Wire.beginTransmission(PCF); Wire.write(0xF8); Wire.endTransmission(); delay(10); eyeOk=true;
  for(int i=0;i<3;i++){ Wire.beginTransmission(PCF); Wire.write(0xF8|((2<<i)-1)); Wire.endTransmission(); delay(10); eye[i].setTimeout(100); if(!eye[i].init()){ eyeOk=false; Serial.printf("distance sensor %d does not answer\n",i); continue; } eye[i].setAddress(0x30+i); eye[i].setDistanceMode(VL53L1X::Short); eye[i].setMeasurementTimingBudget(33000); eye[i].setROISize(16,4); eye[i].startContinuous(40); }   // wide but flat view, so the floor stays out of it
  attachInterrupt(EA_L,isrL,CHANGE); attachInterrupt(EB_L,isrL,CHANGE); attachInterrupt(EA_R,isrR,CHANGE); attachInterrupt(EB_R,isrR,CHANGE);
  String pass=store.getString("pass",""); if(pass.length()<12){ const char*A="abcdefghjkmnpqrstuvwxyz23456789"; pass=""; WiFi.mode(WIFI_AP); for(int i=0;i<12;i++) pass+=A[esp_random()%31]; store.putString("pass",pass); }   // made on first start, different on every robot
  WiFi.softAP("shelf-robot",pass.c_str()); Serial.printf("Wi-Fi: shelf-robot  password: %s  page: http://192.168.4.1\n",pass.c_str());
  const char*keep[]={"X-Robot"}; web.collectHeaders(keep,1); web.on("/",HTTP_GET,[]{ web.send_P(200,"text/html",PAGE); });
  web.on("/cmd",HTTP_POST,[]{ if(web.header("X-Robot")!="1"){ web.send(403,"text/plain","ERR"); return; } String c=web.arg("plain"); if(c.length()>40){ web.send(400,"text/plain","ERR too long"); return; } web.send(200,"text/plain",ask(c.c_str())); });   // the header stops other web pages from sending commands
  web.begin(); esp_task_wdt_config_t wd={.timeout_ms=200,.idle_core_mask=0,.trigger_panic=true}; esp_task_wdt_reconfigure(&wd); digitalWrite(SEN,LOW);
  xTaskCreatePinnedToCore(control,"control",8192,NULL,10,NULL,1); }                              // if this task ever hangs, the chip restarts with the motors off
void loop(){
  web.handleClient(); static char b[48]; static uint8_t n=0; while(Serial.available()){ char c=Serial.read(); if(c=='\n'||c=='\r'){ b[n]=0; if(n) Serial.println(ask(b)); n=0; } else if(n<sizeof b-1) b[n++]=c; }
  if(eyeOk) for(int i=0;i<3;i++) if(eye[i].dataReady()){ uint16_t d=eye[i].read(false); auto s=eye[i].ranging_data.range_status; seen[i]=s==VL53L1X::RangeValid?d/1000.f:4.f; seenAt[i]=millis(); }
  static uint32_t save=0; if(millis()-save>2000){ save=millis(); ask("MAP"); } delay(2); }

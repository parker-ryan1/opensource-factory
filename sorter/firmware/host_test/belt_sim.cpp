// Runs the belt's real firmware against a simulated motor, belt and encoder. Same line protocol as arm_sim. _JAM, _FREE, _POWER0, _POWER1, _ENC0 change the world.
#include "Wire.h"
#include "../belt_controller/belt_controller.ino"
uint32_t T=1,US=1000; int PINV[40]; int MV[40]; std::string OUT; void(*ISR_)(); Ser Serial; TW2 Wire; int RAW=0; bool ENC_DEAD=false; int analogReadMilliVolts(int){return 0;}
int main(){ double belt=0; int32_t last=0; bool jam=false,power=true; setup(); char b[200];
 while(fgets(b,200,stdin)){ int ms=0,k=0; sscanf(b,"%d %n",&ms,&k); char*c=b+k; c[strcspn(c,"\r\n")]=0;
  if(!strcmp(c,"_JAM"))jam=true; else if(!strcmp(c,"_FREE"))jam=false; else if(!strcmp(c,"_POWER0"))power=false; else if(!strcmp(c,"_POWER1"))power=true; else if(!strcmp(c,"_ENC0"))ENC_DEAD=true;
  else if(*c){ for(char*p=c;*p;p++)Serial.in.push_back(*p); Serial.in.push_back('\n'); }
  for(int i=0;i<ms*8;i++){ US+=125; if(i%8==7)T++; loop(); if(steps!=last){ if(!jam&&power&&!PINV[PIN_EN]) belt+=(steps-last)*MM_REV/STEPS_REV*0.997; last=steps; } RAW=((int)floor(belt/MM_REV*4096))&4095; }
  for(char&x:OUT) if(x=='\n') x='|'; printf("%.3f;%s\n",belt,OUT.c_str()); OUT.clear(); fflush(stdout); } }

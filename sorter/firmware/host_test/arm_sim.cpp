// Runs the arm's real firmware against simulated hardware. Reads "<ms> <text>" lines: sends the text, advances the clock, prints the state.
#include "../../../firmware/arm_controller/arm_controller.ino"
#include <cstdlib>
uint32_t T=1; int PINV[40]; int MV[40]; std::string OUT; void(*ISR_)(); Ser Serial; TW Wire; bool k1=false;
int analogReadMilliVolts(int p){ if(p==PIN_V12) return k1?2105:0; return 1250; }
int main(){ PINV[PIN_ESTOP]=LOW; PINV[PIN_SW_J2]=PINV[PIN_SW_J3]=HIGH; setup(); char b[200];
 while(fgets(b,200,stdin)){ int ms=0,k=0; sscanf(b,"%d %n",&ms,&k); char*c=b+k; c[strcspn(c,"\r\n")]=0;
  if(!strcmp(c,"_BUTTON")){ if(PINV[PIN_PERMIT]&&!PINV[PIN_ESTOP]) k1=true; } else if(!strcmp(c,"_ESTOP1")){ PINV[PIN_ESTOP]=HIGH; ISR_(); } else if(!strcmp(c,"_ESTOP0")) PINV[PIN_ESTOP]=LOW;
  else if(*c){ for(char*p=c;*p;p++)Serial.in.push_back(*p); Serial.in.push_back('\n'); }
  for(int i=0;i<ms;i++){ T++; loop(); if(!PINV[PIN_PERMIT]||PINV[PIN_ESTOP]) k1=false; PINV[PIN_SW_J2]=q[J2]>114.5f; PINV[PIN_SW_J3]=q[J3]<-109.5f; }
  for(char&x:OUT) if(x=='\n') x='|';
  printf("%s;%.3f %.3f %.3f %.3f %.3f %.3f;%.2f;%d;%s\n",SN[state],q[0],q[1],q[2],q[3],q[4],q[5],loadS,(int)k1,OUT.c_str()); OUT.clear(); fflush(stdout); } }

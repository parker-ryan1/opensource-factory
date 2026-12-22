#include "../arm_controller/arm_controller.ino"
#include <cstdlib>
uint32_t T=1; int PINV[40]; int MV[40]; std::string OUT; void(*ISR_)(); Ser Serial; TW Wire;
bool k1=false; float I12=0; int fails=0,n=0;
int analogReadMilliVolts(int p){ if(p==PIN_V12) return k1?2105:0; if(p==PIN_I12) return 1250+I12*20; return 1250; }
void relay(){ if(!PINV[PIN_PERMIT]||PINV[PIN_ESTOP]) k1=false; }
void run(int ms){ for(int i=0;i<ms;i++){T++; loop(); relay();} }
std::string send(const char*s,int ms=60){ OUT.clear(); for(const char*c=s;*c;c++)Serial.in.push_back(*c); Serial.in.push_back('\n'); run(ms); return OUT; }
void ck(bool ok,const char*w){ n++; if(!ok){fails++; printf("FAIL %s | %s\n",w,OUT.c_str());} }
bool has(const char*s){return OUT.find(s)!=std::string::npos;}
int main(){
 PINV[PIN_ESTOP]=LOW; PINV[PIN_SW_J2]=PINV[PIN_SW_J3]=HIGH; setup(); run(50);
 ck(PINV[PIN_OE]==HIGH,"pulses off after boot"); ck(PINV[PIN_PERMIT]==HIGH&&state==WAIT_RESET,"self-test passes, waits for button"); ck(Wire.reg[0xFE]==121,"prescale 121 = 50 Hz");
 send("HOME"); ck(has("ERR")&&PINV[PIN_OE]==HIGH,"HOME refused without rail"); k1=true; run(50); ck(state==WAIT_HOME,"rail seen");
 send("J 0 0 0 0 0"); ck(has("not homed"),"move refused before homing");
 PINV[PIN_SW_J3]=LOW; send("HOME",700); ck(has("ERR"),"HOME refused off the park switch"); PINV[PIN_SW_J3]=HIGH; send("HOME",700); ck(state==READY,"homed");
 for(int i=0;i<NCH;i++){float u=Wire.us(CH[i].ch); ck(u>=497&&u<=2503,"pulse in 500-2500");}
 ck(fabsf(Wire.us(1)+Wire.us(2)-3000)<11,"shoulder pair mirrored");
 // IK round trip
 srand(1); int hit=0; float worst=0; for(int k=0;k<200000;k++){ float a[NJ]={0}; for(int i=0;i<5;i++)a[i]=JT[i].lo+(JT[i].hi-JT[i].lo)*(rand()/(float)RAND_MAX); if(a[J3]>-2)continue; Pt e,w,t; fk(a,e,w,t); if(t.r<40||w.r<0)continue; hit++;
  float o[NJ]; float x=t.r*cosf(radians(a[0])),y=t.r*sinf(radians(a[0])); if(!ik(x,y,t.z,a[1]+a[2]+a[3],a[4],o)){ck(false,"ik solves");break;} Pt t2; fk(o,e,w,t2); worst=max(worst,max(hypotf(t2.r-t.r,t2.z-t.z),fabsf(o[0]-a[0]))); }
 printf("IK: %d random poses, worst error %.4f mm\n",hit,worst); ck(worst<0.1&&hit>10000,"ik round trip");
 // straight-out torque agrees with calc/torque.py
 float z[NJ]={0},t2,t3,t4; gravity(z,1.5f,t2,t3,t4); printf("torque at full reach, 1.5 kg: J2 %.2f J3 %.2f J4 %.2f\n",t2,t3,t4); ck(fabsf(t2-13.70f)<.1&&fabsf(t3-6.85f)<.08&&fabsf(t4-2.75f)<.05,"torque model matches calc");
 // velocity limit and motion
 send("SAFE",20); ck(state==MOVING,"SAFE moves"); float pv[NJ],vm=0; memcpy(pv,q,sizeof q); for(int i=0;i<400&&state==MOVING;i++){run(20); for(int j=0;j<5;j++)vm=max(vm,fabsf(q[j]-pv[j])/.02f/JT[j].vmax); memcpy(pv,q,sizeof q);} ck(state==READY,"SAFE done"); printf("peak speed / limit %.2f\n",vm); ck(vm<=1.1,"slew limit");
 send("J 0 200 0 0 0"); ck(has("soft limit"),"soft limit"); send("XYZ 900 0 200 0 0"); ck(has("out of reach"),"reach"); send("XYZ 300 0 -50 -90 0"); ck(has("ERR"),"bench guard");
 send("PAYLOAD 1.5"); ck(has("OK"),"payload"); send("J 0 0 0 0 0",8000); ck(state==READY&&fabsf(q[J2])<.01,"1.5 kg at 550 allowed");
 send("PAYLOAD 3"); ck(has("ERR")&&payloadKg==1.5f,"3 kg at 550 refused"); send("PARK",9000); ck(state==READY&&atPark(),"park"); loadS=0;
 send("SAFE",6000); send("PAYLOAD 3"); ck(has("ERR"),"3 kg with forearm level refused"); send("XYZ 275 0 150 -90 0",6000); send("PAYLOAD 3"); ck(has("OK"),"3 kg accepted at 275 tool-down"); send("XYZ 275 0 120 -90 0",6000); ck(state==READY&&fabsf(q[J2]+q[J3]+q[J4]+90)<.1,"3 kg at 275 tool-down allowed"); send("XYZ 275 0 200 0 0"); ck(has("ERR"),"3 kg at 275 level tool refused");
 loadS=61; send("XYZ 275 0 150 -90 0"); ck(has("duty"),"duty limit"); loadS=0; send("PAYLOAD 0");
 // payload declared mid-move must not skip the torque check
 send("PARK",9000); loadS=0; send("J 0 0 0 0 0",1500); ck(state==MOVING,"moving to full reach"); send("PAYLOAD 3"); ck(payloadKg<3,"3 kg refused while moving to 550"); run(9000); { float t2,t3,t4; gravity(q,payloadKg,t2,t3,t4); ck(fabsf(t2)<=LIM2+.01f&&fabsf(t3)<=LIM3+.01f,"torque still inside limits at the end"); } send("PAYLOAD 0"); loadS=0; send("PARK",9000); loadS=0;
 // stall
 send("PARK",20); I12=25; run(100); ck(has("overcurrent")||state==READY,"stops on overcurrent"); run(900); ck(state==FAULT&&PINV[PIN_PERMIT]==LOW&&!k1,"stall cuts power"); I12=0;
 send("RESET",500); k1=true; run(50); send("HOME",700); ck(state==READY,"recovers from fault");
 // E-stop mid-move
 send("SAFE",300); ck(state==MOVING,"moving"); PINV[PIN_ESTOP]=HIGH; ISR_(); ck(PINV[PIN_OE]==HIGH&&PINV[PIN_PERMIT]==LOW,"ISR drops outputs at once"); relay(); run(50); ck(state==ESTOPPED&&!k1,"latched");
 PINV[PIN_ESTOP]=LOW; run(500); ck(state==ESTOPPED&&PINV[PIN_PERMIT]==LOW,"stays latched after release"); send("J 0 90 -90 0 0"); ck(has("ERR"),"no motion while latched");
 PINV[PIN_ESTOP]=HIGH; send("RESET",500); ck(state==FAULT,"RESET refused while pressed"); PINV[PIN_ESTOP]=LOW; send("RESET",500); ck(state==WAIT_RESET&&PINV[PIN_OE]==HIGH,"needs button and HOME again");
 k1=true; send("RESET"); cutPower(); k1=true; arm(); ck(state==FAULT,"welded relay caught"); k1=false; Wire.dead=true; arm(); ck(state==FAULT,"missing PCA9685 caught");
 printf("%d checks, %d failed\n",n,fails); return fails; }

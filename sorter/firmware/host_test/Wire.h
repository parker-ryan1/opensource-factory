#pragma once
#include "Arduino.h"
extern uint32_t US; inline uint32_t micros(){return US;} inline void delayMicroseconds(int){}
extern int RAW; extern bool ENC_DEAD;
struct TW2{int k=0;void begin(int,int){}void setClock(int){}void beginTransmission(int){}void write(int){}int endTransmission(bool s=true){(void)s;return ENC_DEAD?2:0;}int requestFrom(int,int n){k=0;return n;}int read(){return k++?RAW&255:RAW>>8;}};
extern TW2 Wire;

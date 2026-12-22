#pragma once
#include "Arduino.h"
struct TW{uint8_t b[8];int n=0;bool dead=false;uint8_t reg[256]={0};void begin(int,int){}void setClock(int){}void beginTransmission(int){n=0;}void write(int v){b[n++]=v;}
 int endTransmission(){if(dead)return 2;for(int i=1;i<n;i++)reg[b[0]+i-1]=b[i];return 0;} float us(int ch){return (reg[8+4*ch]|reg[9+4*ch]<<8)*20000.f/4096;}};
extern TW Wire;

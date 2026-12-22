// Minimal PC stand-in for the ESP32 Arduino core: simulated clock, pins, relay and PCA9685. Test use only.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cmath>
#include <cstdarg>
#include <string>
#include <deque>
#include <algorithm>
using std::min; using std::max;
#define IRAM_ATTR
enum{LOW,HIGH,INPUT_PULLUP,OUTPUT,RISING};
#define radians(d) ((d)*0.017453292519943295f)
#define degrees(r) ((r)*57.29577951308232f)
#define constrain(x,a,b) ((x)<(a)?(a):((x)>(b)?(b):(x)))
extern uint32_t T; extern int PINV[40]; extern int MV[40]; extern std::string OUT;
inline uint32_t millis(){return T;} inline void delay(uint32_t d){T+=d;}
inline void pinMode(int,int){} inline void digitalWrite(int p,int v){PINV[p]=v;} inline int digitalRead(int p){return PINV[p];}
int analogReadMilliVolts(int p); inline int digitalPinToInterrupt(int p){return p;}
extern void(*ISR_)(); inline void attachInterrupt(int,void(*f)(),int){ISR_=f;}
struct Ser{std::deque<char> in; void begin(int){} int available(){return in.size();} char read(){char c=in.front();in.pop_front();return c;}
 void print(const char*s){OUT+=s;} void println(const char*s){OUT+=s;OUT+="\n";}
 void printf(const char*f,...){char b[400];va_list a;va_start(a,f);vsnprintf(b,400,f,a);va_end(a);OUT+=b;}};
extern Ser Serial;

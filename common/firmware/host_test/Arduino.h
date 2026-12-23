// Just enough of the ESP32 Arduino core to let a PC compiler check cart_controller.ino for mistakes. Not a simulation: cart/sim does that.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <algorithm>
#include <string>
#include <functional>
using std::min; using std::max;
#define IRAM_ATTR
#define PROGMEM
#define constrain(x,a,b) ((x)<(a)?(a):((x)>(b)?(b):(x)))
enum{LOW,HIGH,INPUT,OUTPUT,INPUT_PULLUP,CHANGE,RISING}; int digitalPinToInterrupt(int); void delayMicroseconds(uint32_t); void portDISABLE_INTERRUPTS(); void portENABLE_INTERRUPTS(); uint32_t millis(); void delay(uint32_t); void pinMode(int,int); void digitalWrite(int,int); int digitalRead(int); int analogReadMilliVolts(int); uint32_t esp_random(); void attachInterrupt(int,void(*)(),int);
bool ledcAttach(uint8_t,uint32_t,uint8_t); bool ledcWrite(uint8_t,uint32_t); uint32_t ledcWriteTone(uint8_t,uint32_t);
struct String{ std::string s; String(const char*c=""):s(c){} const char*c_str()const{return s.c_str();} size_t length()const{return s.size();} String&operator+=(char c){s+=c;return*this;} bool operator!=(const String&o)const{return s!=o.s;} bool operator!=(const char*o)const{return s!=o;} };
struct Ser{ void begin(int); int available(); int read(); void println(const char*); void println(const String&); void printf(const char*,...); }; extern Ser Serial;
typedef uint32_t TickType_t; typedef void*SemaphoreHandle_t; const TickType_t portMAX_DELAY=~0u; TickType_t pdMS_TO_TICKS(int); TickType_t xTaskGetTickCount(); void vTaskDelayUntil(TickType_t*,TickType_t); SemaphoreHandle_t xSemaphoreCreateMutex(); int xSemaphoreTake(SemaphoreHandle_t,TickType_t); int xSemaphoreGive(SemaphoreHandle_t); int xTaskCreatePinnedToCore(void(*)(void*),const char*,uint32_t,void*,int,void*,int);
struct hw_timer_t; hw_timer_t*timerBegin(uint32_t); void timerAttachInterrupt(hw_timer_t*,void(*)()); void timerAlarm(hw_timer_t*,uint64_t,bool,uint64_t);

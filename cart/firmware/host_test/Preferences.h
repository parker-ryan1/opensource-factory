#pragma once
#include "Arduino.h"
struct Preferences{bool begin(const char*);size_t putString(const char*,const String&);String getString(const char*,const char*);size_t putBytes(const char*,const void*,size_t);size_t getBytes(const char*,void*,size_t);};

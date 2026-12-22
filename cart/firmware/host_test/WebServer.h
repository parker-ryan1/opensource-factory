#pragma once
#include "Arduino.h"
enum{HTTP_GET,HTTP_POST}; struct WebServer{WebServer(int);void collectHeaders(const char**,size_t);void on(const char*,int,std::function<void()>);void send_P(int,const char*,const char*);void send(int,const char*,const char*);void send(int,const char*,const String&);String header(const char*);String arg(const char*);void begin();void handleClient();};

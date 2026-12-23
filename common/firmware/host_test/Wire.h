#pragma once
struct TW{void begin(int,int);void setClock(int);void beginTransmission(int);void write(int);int endTransmission(bool=true);int requestFrom(int,int);int read();}; extern TW Wire;

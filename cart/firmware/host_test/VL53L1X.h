#pragma once
#include <cstdint>
struct VL53L1X{enum M{Short,Medium,Long};enum R{RangeValid};struct{R range_status;}ranging_data;void setTimeout(int);bool init();void setAddress(int);bool setDistanceMode(M);bool setMeasurementTimingBudget(uint32_t);void setROISize(int,int);void startContinuous(uint32_t);bool dataReady();uint16_t read(bool);};

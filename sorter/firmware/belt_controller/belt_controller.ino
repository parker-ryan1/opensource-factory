/* Conveyor belt controller. ESP32 DevKit + TMC2209 stepper driver (STEP/DIR/EN) + AS5600 magnetic encoder on the idler roller.
 * The motor supply comes from the arm's switched 12 V rail, so the arm's hardware E-stop also stops the belt.
 * The idler is turned by the belt itself, so comparing it with the motor steps shows a slipping or jammed belt.
 * Commands, 115200 baud, newline ended:  RUN mm/s | GOTO mm | MOVE mm | STOP | STATUS | RESET      Replies start OK, ERR, DONE or FAULT.
 */
#include <Arduino.h>
#include <Wire.h>
#include <math.h>
const int PIN_STEP = 18, PIN_DIR = 19, PIN_EN = 23, B_SDA = 21, B_SCL = 22;   // EN is active low, external 10k pull-up: motor off at boot
const uint8_t AS5600 = 0x36;
const float MM_REV = 102.10f;            // belt travel per roller turn: pi * (31 + 1.5). Measure and correct with a ruler over 10 turns
const float STEPS_REV = 3200.0f;         // 200 steps x 16 microsteps
const float VMAX = 120.0f, ACC = 400.0f; // mm/s, mm/s2
const float SLIP_MM = 6.0f;              // belt behind the motor by more than this -> fault
const float CREEP = 0.02f;               // belts normally creep up to about 1 percent; twice that is forgiven
const uint32_t QUIET_MS = 2000;          // a RUN with no message from the PC for this long stops the belt

float v = 0, vGoal = 0, posCmd = 0, goal = 0, enc = 0, slip0 = 0, lastCmd = 0;
bool going = false, faulted = false; int32_t steps = 0, ticks = 0;            // position is kept in whole steps and ticks, so it never drifts
 float frac = 0; int lastRaw = -1;
uint32_t lastUs = 0, lastEnc = 0, lastMsg = 0; char bl[48]; uint8_t bn = 0;

int rawAngle() {
  Wire.beginTransmission(AS5600); Wire.write(0x0C); if (Wire.endTransmission(false) != 0) return -1;
  if (Wire.requestFrom((int)AS5600, 2) != 2) return -1;
  int h = Wire.read(), l = Wire.read(); return ((h << 8) | l) & 0x0FFF;
}
void beltFault(const char *w) { v = vGoal = 0; going = false; faulted = true; digitalWrite(PIN_EN, HIGH); Serial.print("FAULT "); Serial.println(w); }
void readEnc() {
  int r = rawAngle(); if (r < 0) { if (!faulted) beltFault("encoder does not answer"); return; }
  if (lastRaw >= 0) { int d = r - lastRaw; if (d > 2048) d -= 4096; if (d < -2048) d += 4096; ticks += d; enc = (float)(ticks * (double)MM_REV / 4096.0); }
  lastRaw = r;
  float moved = fabsf(posCmd - lastCmd) * CREEP, off = (posCmd - enc) - slip0; lastCmd = posCmd;   // forgive normal creep, so it cannot add up over a long run
  slip0 += off > moved ? moved : off < -moved ? -moved : off;
  if (!faulted && fabsf((posCmd - enc) - slip0) > SLIP_MM) beltFault("belt slipping or jammed");
}
void beltCommand(char *c) {
  float a; lastMsg = millis(); for (char *p = c; *p; p++) *p = toupper(*p);
  if (!strcmp(c, "STATUS")) { Serial.printf("OK POS %.2f V %.1f %s\n", enc, v, faulted ? "FAULT" : going ? "GOING" : fabsf(vGoal) > 0 ? "RUNNING" : "IDLE"); return; }
  if (!strcmp(c, "STOP")) { vGoal = 0; going = false; Serial.println("OK"); return; }
  if (!strcmp(c, "RESET")) { faulted = false; slip0 = posCmd - enc; digitalWrite(PIN_EN, LOW); Serial.println("OK"); return; }
  if (faulted) { Serial.println("ERR faulted: clear the belt, then RESET"); return; }
  if (sscanf(c, "RUN %f", &a) == 1) { if (!(fabsf(a) <= VMAX)) { Serial.println("ERR speed"); return; } going = false; vGoal = a; Serial.println("OK"); }
  else if (sscanf(c, "GOTO %f", &a) == 1 || sscanf(c, "MOVE %f", &a) == 1) {
    if (!(fabsf(a) < 1e6f)) { Serial.println("ERR number"); return; }
    goal = (c[0] == 'M' ? enc : 0) + a; going = true; vGoal = 0; Serial.println("OK"); }
  else Serial.println("ERR RUN GOTO MOVE STOP STATUS RESET");
}
void setup() {
  pinMode(PIN_EN, OUTPUT); digitalWrite(PIN_EN, HIGH); pinMode(PIN_STEP, OUTPUT); pinMode(PIN_DIR, OUTPUT);
  Serial.begin(115200); Wire.begin(B_SDA, B_SCL); Wire.setClock(400000); lastRaw = rawAngle();
  if (lastRaw < 0) beltFault("encoder does not answer"); else digitalWrite(PIN_EN, LOW);
  lastUs = micros(); lastEnc = millis();
}
void loop() {
  while (Serial.available()) { char ch = Serial.read(); if (ch == '\n' || ch == '\r') { bl[bn] = 0; if (bn) beltCommand(bl); bn = 0; } else if (bn < sizeof bl - 1) bl[bn++] = ch; }
  uint32_t n = micros(); float dt = (n - lastUs) * 1e-6f; if (dt < 100e-6f) return; lastUs = n; if (dt > 0.01f) dt = 0.01f;
  if (millis() - lastEnc >= 5) { lastEnc = millis(); readEnc(); }
  if (faulted) return;
  if (!going && fabsf(vGoal) > 0 && millis() - lastMsg > QUIET_MS) { vGoal = 0; Serial.println("WARN no message from the PC, belt stopped"); }
  float want = vGoal;
  if (going) {                                             // the encoder closes the loop, so small slip does not add up
    float d = goal - enc; want = copysignf(min(VMAX, 0.8f * sqrtf(2 * ACC * fabsf(d))), d); if (fabsf(d) < 4) want = d * 8;
    if (fabsf(d) < 0.06f && fabsf(v) < 4) { going = false; vGoal = v = want = 0; slip0 = posCmd - enc; Serial.println("DONE"); }
  }
  float dv = want - v, m = ACC * dt * 1.5f; v += dv > m ? m : dv < -m ? -m : dv;
  frac += v * dt * STEPS_REV / MM_REV;
  if (fabsf(frac) >= 1) { int s = frac > 0 ? 1 : -1; digitalWrite(PIN_DIR, s > 0); digitalWrite(PIN_STEP, HIGH); delayMicroseconds(2); digitalWrite(PIN_STEP, LOW); steps += s; frac -= s; posCmd = (float)(steps * (double)MM_REV / STEPS_REV); }
}

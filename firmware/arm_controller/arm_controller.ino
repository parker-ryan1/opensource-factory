/* 5-DOF arm + gripper controller. ESP32 DevKit + PCA9685 (I2C 0x40).
 * No external libraries: Wire and Preferences ship with the ESP32 Arduino core.
 *
 * SAFETY MODEL: the E-stop is HARDWARE. Its NC contact breaks the K2 latch coil, which drops K1 and removes
 * both servo rails with or without this firmware. Firmware can only WITHHOLD power (PERMIT low), never force it on:
 * someone must press the physical RESET button. Losing power lets a raised arm SINK - keep clear underneath.
 *
 * Angles: J1 + = left (CCW from above). J2 = 0 horizontal, + up. J3, J4 = 0 straight, + up. J5 + = CCW seen from the front.
 */
#include <Arduino.h>
#include <Wire.h>
#include <Preferences.h>
#include <math.h>
struct Pt;                    // the Arduino tools list every function up here, so they need this name early

// ---------------- pins ----------------
const int PIN_SDA = 21, PIN_SCL = 22;
const int PIN_OE = 25;        // PCA9685 /OE, external 10k pull-up to 3V3 -> pulses off at boot
const int PIN_PERMIT = 26;    // gate of Q1, external 10k pull-down -> no servo power at boot
const int PIN_ESTOP = 27;     // E-stop 2nd NC contact to GND: LOW = healthy, HIGH = pressed or broken wire
const int PIN_SW_J2 = 32, PIN_SW_J3 = 33;  // park switches, NC to GND: HIGH = at park (or broken wire)
const int PIN_I12 = 34;       // ACS758LCB-050B, 40 mV/A, through 10k/10k divider
const int PIN_I7 = 35;        // ACS712-20A, 100 mV/A, through 10k/10k divider
const int PIN_V12 = 36;       // switched 12 V servo rail, 47k/10k divider
const int PIN_LED = 2;

// ---------------- configuration ----------------
const uint8_t PCA_ADDR = 0x40;
const float PWM_HZ = 50.0f;          // specification value. One count = 4.9 us = 0.44-0.66 deg. 200 gives 4x finer steps
const float PCA_OSC_HZ = 25000000.0f; // trim per board if a scope shows the period off
const uint32_t TICK_MS = 20;
const float L1 = 215, L2 = 175, L3 = 160, ZS = 194;   // mm, same as CAD parameters
const float I12_TRIP = 20.0f, I7_TRIP = 12.0f;        // A, sustained for STALL_MS -> fault
const uint32_t STALL_MS = 700;
const float LOAD_LIMIT_S = 60.0f, REST_PER_S = 3.0f/7.0f; // 60 s on needs 140 s parked = 30 % duty

enum { J1, J2, J3, J4, J5, GR, NJ };
struct Joint { const char *name; float lo, hi, vmax, amax, park; };
const Joint JT[NJ] = {                       // soft limits: hard stops sit 5 deg outside
  {"J1", -125, 125, 40, 110,   0},
  {"J2",  -20, 115, 35,  80, 115},
  {"J3", -110,  65, 40, 100, -110},
  {"J4",  -90,  90, 60, 200, -90},
  {"J5", -120, 120, 90, 300,   0},
  {"GRIP",  0,  30, 25, 100,   0}};          // mm travel per jaw, 0 = closed
// servo channels. The shoulder has two mirrored servos.
enum { NCH = 7 };
struct Chan { uint8_t ch, joint; float usLo, usHi; };   // pulse at the joint's lo / hi soft limit
Chan CH[NCH] = {
  {0, J1,  574, 2426}, {1, J2, 2250,  750}, {2, J2, 750, 2250}, {3, J3, 528, 2472},
  {4, J4, 2167,  833}, {5, J5,  611, 2389}, {6, GR, 2030, 970}};
const float US_MIN = 500, US_MAX = 2500;

enum State { WAIT_RESET, WAIT_HOME, READY, MOVING, ESTOPPED, FAULT };
const char *SN[] = {"WAIT_RESET", "WAIT_HOME", "READY", "MOVING", "ESTOP", "FAULT"};
State state = WAIT_RESET;
volatile bool estopHit = false;
Preferences prefs;
float q[NJ], qs[NJ], qt[NJ];
float moveT = 0, moveDur = 0, payloadKg = 0, loadS = 0, zeroI12 = 1.25f, zeroI7 = 1.25f;
uint32_t lastTick = 0, overSince = 0;
char line[96]; uint8_t ln = 0;

// ---------------- power and E-stop ----------------
void IRAM_ATTR onEstop() { estopHit = true; digitalWrite(PIN_OE, HIGH); digitalWrite(PIN_PERMIT, LOW); }
void cutPower() { digitalWrite(PIN_OE, HIGH); digitalWrite(PIN_PERMIT, LOW); }
void fault(const char *why) { cutPower(); state = FAULT; Serial.print("FAULT: "); Serial.println(why); Serial.println("Servo power removed. Support the arm, fix the cause, send RESET."); }
float adcV(int pin) { uint32_t s = 0; for (int i = 0; i < 8; i++) s += analogReadMilliVolts(pin); return s / 8000.0f; }
float rail12() { return adcV(PIN_V12) * 5.7f; }
float amps12() { return (adcV(PIN_I12) - zeroI12) / 0.020f; }
float amps7() { return (adcV(PIN_I7) - zeroI7) / 0.050f; }

// ---------------- PCA9685 ----------------
bool wr(uint8_t r, uint8_t v) { Wire.beginTransmission(PCA_ADDR); Wire.write(r); Wire.write(v); return Wire.endTransmission() == 0; }
bool pcaInit() {
  if (!wr(0x00, 0x10)) return false;                                     // sleep
  uint8_t pre = (uint8_t)lroundf(PCA_OSC_HZ / (4096.0f * PWM_HZ)) - 1;
  bool ok = wr(0xFE, pre) && wr(0x00, 0x20); delay(1);                   // auto-increment on
  return ok && wr(0x01, 0x04);                                           // totem-pole outputs
}
bool writeUs(uint8_t ch, float us) {
  us = constrain(us, US_MIN, US_MAX);
  uint16_t off = (uint16_t)lroundf(us * 1e-6f * PWM_HZ * 4096.0f);
  Wire.beginTransmission(PCA_ADDR); Wire.write(0x06 + 4 * ch); Wire.write(0); Wire.write(0); Wire.write(off & 0xFF); Wire.write(off >> 8);
  return Wire.endTransmission() == 0;
}
float chanUs(const Chan &c, float v) { const Joint &j = JT[c.joint]; return c.usLo + (v - j.lo) * (c.usHi - c.usLo) / (j.hi - j.lo); }
bool writeAll() { bool ok = true; for (int i = 0; i < NCH; i++) ok &= writeUs(CH[i].ch, chanUs(CH[i], q[CH[i].joint])); return ok; }

// ---------------- kinematics ----------------
struct Pt { float r, z; };
void fk(const float *a, Pt &el, Pt &wr_, Pt &tip) {
  float a2 = radians(a[J2]), a3 = a2 + radians(a[J3]), a4 = a3 + radians(a[J4]);
  el = {L1 * cosf(a2), ZS + L1 * sinf(a2)};
  wr_ = {el.r + L2 * cosf(a3), el.z + L2 * sinf(a3)};
  tip = {wr_.r + L3 * cosf(a4), wr_.z + L3 * sinf(a4)};
}
// Elbow-up IK for a tip position (mm, z from the bench) and tool pitch (0 = level, -90 = straight down). STUB: one solution branch only.
bool ik(float x, float y, float z, float pitch, float roll, float *o) {
  float p = radians(pitch), r = sqrtf(x * x + y * y), rw = r - L3 * cosf(p), zw = z - ZS - L3 * sinf(p), d2 = rw * rw + zw * zw;
  float c3 = (d2 - L1 * L1 - L2 * L2) / (2 * L1 * L2);
  if (c3 > 1.0005f || c3 < -1) return false;
  c3 = min(c3, 1.0f);
  float a3 = -acosf(c3), a2 = atan2f(zw, rw) - atan2f(L2 * sinf(a3), L1 + L2 * cosf(a3));
  o[J1] = degrees(atan2f(y, x)); o[J2] = degrees(a2); o[J3] = degrees(a3); o[J4] = pitch - o[J2] - o[J3]; o[J5] = roll;
  return true;
}
// Gravity torque with the declared payload. Masses (kg) and centres (mm) come from calc/cad_masses.json.
void gravity(const float *a, float pay, float &t2, float &t3, float &t4) {
  Pt e, w, t; fk(a, e, w, t); const float g = 9.81e-3f;
  float a4 = radians(a[J2] + a[J3] + a[J4]), a3 = radians(a[J2] + a[J3]), a2 = radians(a[J2]);
  const float mU = 0.778f, cU = 95, mF = 0.943f, cF = 80, mT = 0.459f, cT = 82;
  float xU = cU * cosf(a2), xF = e.r + cF * cosf(a3), xT = w.r + cT * cosf(a4);
  t4 = g * (mT * (xT - w.r) + pay * (t.r - w.r));
  t3 = g * (mF * (xF - e.r) + mT * (xT - e.r) + pay * (t.r - e.r));
  t2 = g * (mU * xU + mF * xF + mT * xT + pay * t.r);
}
const float LIM2 = 13.93f, LIM3 = 6.96f, LIM4 = 3.19f;   // Nm, half of stall = safety factor 2
const char *poseBad(const float *a) {
  static char m[80];
  for (int i = 0; i < NJ; i++) if (!(a[i] >= JT[i].lo - 0.01f && a[i] <= JT[i].hi + 0.01f)) { snprintf(m, sizeof m, "%s outside soft limit (%.1f)", JT[i].name, a[i]); return m; }
  Pt e, w, t; fk(a, e, w, t);
  if (t.z < 15 || w.z < 40 || e.z < 40) return "too close to the bench";
  if ((fabsf(t.r) < 125 && t.z < 150) || (fabsf(w.r) < 140 && w.z < 165)) return "would hit the base";
  float t2, t3, t4; gravity(a, payloadKg, t2, t3, t4);
  if (fabsf(t2) > LIM2 || fabsf(t3) > LIM3 || fabsf(t4) > LIM4) { snprintf(m, sizeof m, "torque margin below 2 (J2 %.1f J3 %.1f J4 %.1f Nm)", t2, t3, t4); return m; }
  return nullptr;
}
bool startMove(const float *goal) {
  if (state != READY && state != MOVING) { Serial.println("ERR not homed"); return false; }
  if (state == MOVING) { Serial.println("ERR busy (send STOP first)"); return false; }
  bool toPark = true; for (int i = J1; i <= J5; i++) toPark &= fabsf(goal[i] - JT[i].park) < 0.5f;
  if (loadS >= LOAD_LIMIT_S && !toPark) { Serial.println("ERR duty limit: send PARK and let the servos cool"); return false; }
  for (int s = 1; s <= 20; s++) {                    // check the whole joint-space path, not only its end
    float a[NJ]; for (int i = 0; i < NJ; i++) a[i] = q[i] + (goal[i] - q[i]) * s / 20.0f;
    const char *b = poseBad(a); if (b) { Serial.print("ERR path: "); Serial.println(b); return false; }
  }
  moveDur = 0.1f;
  for (int i = 0; i < NJ; i++) { float d = fabsf(goal[i] - q[i]); moveDur = max(moveDur, max(1.875f * d / JT[i].vmax, sqrtf(5.774f * d / JT[i].amax))); qs[i] = q[i]; qt[i] = goal[i]; }
  moveT = 0; state = MOVING; Serial.printf("OK move %.2f s\n", moveDur); return true;
}
void parkPose(float *a) { for (int i = 0; i < NJ; i++) a[i] = JT[i].park; a[GR] = q[GR]; }

// ---------------- self-test, homing ----------------
bool selfTest() {
  bool ok = true; auto rep = [&](const char *n, bool r) { Serial.printf("  %-34s %s\n", n, r ? "ok" : "FAIL"); ok &= r; };
  Serial.println("Self-test"); cutPower(); delay(300);
  rep("PCA9685 answers at 0x40", pcaInit());
  rep("E-stop loop closed", digitalRead(PIN_ESTOP) == LOW);
  rep("servo rail dead (K1 not welded)", rail12() < 2.0f);
  zeroI12 = adcV(PIN_I12); zeroI7 = adcV(PIN_I7);
  rep("current sensors near mid-scale", fabsf(zeroI12 - 1.25f) < 0.15f && fabsf(zeroI7 - 1.25f) < 0.15f);
  return ok;
}
bool atPark() { return digitalRead(PIN_SW_J2) == HIGH && digitalRead(PIN_SW_J3) == HIGH; }
void arm() {   // permit power; the operator must still press the hardware RESET button
  estopHit = false;
  if (!selfTest()) { fault("self-test failed"); return; }
  digitalWrite(PIN_PERMIT, HIGH); state = WAIT_RESET;
  Serial.println("Put the arm in the park cradle, J1 on its mark, J4 straight down, then press the RESET button.");
}
// Hobby servos have absolute feedback but do not report it: at the first pulse they jump at full speed to the commanded angle.
// So the arm has to be at PARK already. J2/J3 are proven by switches; J1, J4, J5 have none and need the operator's confirmation.
void home() {
  if (state != WAIT_HOME) { Serial.println("ERR servo rail is not on"); return; }
  if (!atPark()) { Serial.println("ERR J2/J3 park switches are not both pressed"); return; }
  for (int i = 0; i < NJ; i++) q[i] = qt[i] = JT[i].park;
  if (!writeAll()) { fault("I2C"); return; }
  delay(30); digitalWrite(PIN_OE, LOW);
  for (int k = 0; k < 10; k++) { delay(50); if (estopHit) return; if (amps12() > 8 || amps7() > 8) { fault("high current while homing: horn clocking or CAL is wrong"); return; } }
  if (!atPark()) { fault("park switches opened when the servos engaged: check CAL"); return; }
  state = READY; Serial.println("HOMED");
}

// ---------------- commands ----------------
void status() {
  Pt e, w, t; fk(q, e, w, t); float c = cosf(radians(q[J1])), s = sinf(radians(q[J1])), t2, t3, t4; gravity(q, payloadKg, t2, t3, t4);
  Serial.printf("%s J %.1f %.1f %.1f %.1f %.1f G %.1f | XYZ %.0f %.0f %.0f pitch %.0f\n", SN[state], q[0], q[1], q[2], q[3], q[4], q[GR], t.r * c, t.r * s, t.z, q[J2] + q[J3] + q[J4]);
  Serial.printf("rail %.1f V  I12 %.1f A  I7 %.1f A  payload %.2f kg  torque J2 %.1f J3 %.1f J4 %.1f Nm  load time %.0f/%.0f s  park %d\n", rail12(), amps12(), amps7(), payloadKg, t2, t3, t4, loadS, LOAD_LIMIT_S, atPark());
}
void help() { Serial.println("J a1 a2 a3 a4 a5 | XYZ x y z pitch roll | GRIP mm | PARK | SAFE | HOME | STOP | PAYLOAD kg | STATUS | CAL ch LO|HI us | SAVE | RESET"); }
void command(char *c) {
  for (char *p = c; *p; p++) *p = toupper(*p);
  float a[NJ]; memcpy(a, q, sizeof a); float v[5]; int ch; char side[4];
  if (sscanf(c, "XYZ %f %f %f %f %f", v, v + 1, v + 2, v + 3, v + 4) == 5) { if (ik(v[0], v[1], v[2], v[3], v[4], a)) startMove(a); else Serial.println("ERR out of reach"); }
  else if (sscanf(c, "J %f %f %f %f %f", v, v + 1, v + 2, v + 3, v + 4) == 5) { for (int i = 0; i < 5; i++) a[i] = v[i]; startMove(a); }
  else if (sscanf(c, "GRIP %f", v) == 1) { a[GR] = v[0]; startMove(a); }
  else if (sscanf(c, "PAYLOAD %f", v) == 1) {
    if (!(v[0] >= 0 && v[0] <= 3.0f)) { Serial.println("ERR payload 0..3 kg"); return; }
    if (state == MOVING) { Serial.println("ERR busy: declare the payload before moving"); return; }   // the path was only checked for the old payload
    float old = payloadKg; payloadKg = v[0]; const char *b = state == READY ? poseBad(q) : nullptr;
    if (b) { payloadKg = old; Serial.print("ERR here: "); Serial.println(b); } else Serial.println("OK"); }
  else if (sscanf(c, "CAL %d %3s %f", &ch, side, v) == 3) {
    if (ch < 0 || ch >= NCH || v[0] < US_MIN || v[0] > US_MAX || (strcmp(side, "LO") && strcmp(side, "HI"))) { Serial.println("ERR CAL ch(0-6) LO|HI us(500-2500)"); return; }
    float &tgt = strcmp(side, "LO") ? CH[ch].usHi : CH[ch].usLo;
    if (fabsf(v[0] - tgt) > 60) { Serial.println("ERR change by 60 us or less at a time"); return; }
    if (state == MOVING) { Serial.println("ERR busy"); return; }
    tgt = v[0]; if (state == READY) writeAll(); Serial.println("OK (SAVE to keep)"); }
  else if (!strcmp(c, "SAVE")) { prefs.begin("arm", false); prefs.putBytes("cal", CH, sizeof CH); prefs.end(); Serial.println("OK"); }
  else if (!strcmp(c, "PARK")) { parkPose(a); startMove(a); }
  else if (!strcmp(c, "SAFE")) { a[J1] = q[J1]; a[J2] = 90; a[J3] = -95; a[J4] = -70; a[J5] = 0; startMove(a); }   // compact, low torque
  else if (!strcmp(c, "HOME")) home();
  else if (!strcmp(c, "STOP")) { if (state == MOVING) { memcpy(qt, q, sizeof q); state = READY; } Serial.println("OK holding"); }
  else if (!strcmp(c, "RESET")) { if (state == FAULT || state == ESTOPPED) arm(); else Serial.println("ERR nothing to reset"); }
  else if (!strcmp(c, "STATUS")) status();
  else if (*c) help();
}

// ---------------- main loop ----------------
void setup() {
  pinMode(PIN_OE, OUTPUT); digitalWrite(PIN_OE, HIGH); pinMode(PIN_PERMIT, OUTPUT); digitalWrite(PIN_PERMIT, LOW);
  pinMode(PIN_ESTOP, INPUT_PULLUP); pinMode(PIN_SW_J2, INPUT_PULLUP); pinMode(PIN_SW_J3, INPUT_PULLUP); pinMode(PIN_LED, OUTPUT);
  Serial.begin(115200); Wire.begin(PIN_SDA, PIN_SCL); Wire.setClock(400000);
  for (int i = 0; i < NJ; i++) q[i] = qs[i] = qt[i] = JT[i].park;
  Chan t[NCH]; prefs.begin("arm", true);
  if (prefs.getBytesLength("cal") == sizeof CH) { prefs.getBytes("cal", t, sizeof t); memcpy(CH, t, sizeof CH); }
  prefs.end();
  attachInterrupt(digitalPinToInterrupt(PIN_ESTOP), onEstop, RISING);
  arm(); lastTick = millis();
}
void tick(float dt) {
  if (estopHit && state != ESTOPPED) { cutPower(); state = ESTOPPED; Serial.println("E-STOP latched. Servo rails off. Release the button, support the arm at park, send RESET, press the RESET button."); }
  if (state == ESTOPPED || state == FAULT) { digitalWrite(PIN_LED, (millis() / 100) % 2); return; }
  bool rail = rail12() > 9.0f;
  if (state == WAIT_RESET && rail) { state = WAIT_HOME; Serial.println("Servo rail is live. Check J1, J4, J5 by eye, then send HOME."); }
  if (state != WAIT_RESET && !rail) { fault("servo rail lost"); return; }
  if (state == READY || state == MOVING) {
    bool over = fabsf(amps12()) > I12_TRIP || fabsf(amps7()) > I7_TRIP;
    if (!over) overSince = 0; else if (!overSince) overSince = millis() | 1;
    else { if (state == MOVING) { memcpy(qt, q, sizeof q); state = READY; Serial.println("WARN overcurrent, stopped"); } if (millis() - overSince > STALL_MS) { fault("stall / overcurrent"); return; } }
    bool parked = state == READY; for (int i = J1; i <= J5; i++) parked &= fabsf(q[i] - JT[i].park) < 0.5f;
    float old = loadS; loadS = parked ? max(0.0f, loadS - dt * REST_PER_S) : loadS + dt;
    if (old < LOAD_LIMIT_S && loadS >= LOAD_LIMIT_S) Serial.println("WARN 60 s load limit reached: send PARK");
  }
  if (state == MOVING) {
    moveT += dt; float u = min(1.0f, moveT / moveDur), s = u * u * u * (10 + u * (-15 + 6 * u));   // quintic: zero speed and acceleration at both ends
    for (int i = 0; i < NJ; i++) q[i] = qs[i] + (qt[i] - qs[i]) * s;
    if (!writeAll()) { fault("I2C"); return; }
    if (u >= 1) { state = READY; Serial.println("DONE"); }
  }
  digitalWrite(PIN_LED, state >= READY);
}
void loop() {
  while (Serial.available()) { char ch = Serial.read(); if (ch == '\n' || ch == '\r') { line[ln] = 0; ln = 0; command(line); } else if (ln < sizeof line - 1) line[ln++] = ch; }
  if (millis() - lastTick >= TICK_MS || estopHit) { uint32_t n = millis(); tick((n - lastTick) / 1000.0f); lastTick = n; }
}

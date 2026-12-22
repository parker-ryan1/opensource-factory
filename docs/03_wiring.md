# Wiring

![Wiring diagram](../images/wiring.png)

`wiring.svg` is the scalable version. **Disconnect the supply before any wiring work.**

## Wiring table

| # | From | To | AWG | Colour | Connector | Note |
|---|---|---|---|---|---|---|
| 1 | PSU V+ | J0 pin + | 12 | Red | XT60 | |
| 2 | PSU V- | J0 pin -, then GND* | 12 | Black | XT60 | Main return |
| 3 | J0 + | SW1, then F1 | 12 | Red | M6 ring | F1 30 A within 150 mm of J0 |
| 4 | F1 | K1 terminal 30 | 12 | Red | 9.5 mm blade | |
| 5 | F1 | F2 3 A, then D1 anode | 18 | Red | Fuse block | D1 SB560, blocks reversed supply |
| 6 | D1 cathode | S1 terminal 11 | 20 | Red/white | Screw | Control feed |
| 7 | D1 cathode | U2 VIN | 20 | Red/white | Screw | Logic stays on after E-stop |
| 8 | S1 terminal 12 | S2, K2a and K2b common | 20 | Yellow | Socket | |
| 9 | S2 and K2a (in parallel) | K2 coil + | 20 | Yellow | Socket | Self-latching |
| 10 | K2 coil - | Q1 drain | 20 | Yellow/black | Screw | D2 across coil, cathode to + |
| 11 | K2b NO | K1 terminal 86 | 20 | Yellow | 6.3 mm blade | D3 across coil, cathode to 86 |
| 12 | K1 terminal 85 | GND* | 20 | Black | 6.3 mm blade | |
| 13 | K1 terminal 87 | U4 in, then 12V_SW block | 12 | Red | 9.5 mm blade | TVS1, C1, R3 from block to GND* |
| 14 | F3, F4, F5 (10 A) | J2-R, J2-L, J3 pin 1 | 16 | Red | Mini-Fit Jr 4 | 12 V |
| 15 | F6 (15 A) | U3 VIN | 14 | Red | Screw | |
| 16 | U3 VOUT | U5 in, then 7V4_SW block | 14 | Orange | Screw | TVS2, C2 from block to GND* |
| 17 | F7, F8 (7.5 A) | J1, J4 pin 1 | 18 | Orange | Mini-Fit Jr 6 | 7.4 V |
| 18 | F9, F10 (3 A) | J5, GRIP pin 1 | 20 | Orange | JST-XH 3 | 7.4 V |
| 19 | J2-R, J2-L, J3 pin 2 | GND* | 16 | Black | - | One wire each |
| 20 | J1, J4 pin 2 | GND* | 18 | Black | - | One wire each |
| 21 | J5, GRIP pin 2 | GND* | 20 | Black | - | One wire each |
| 22 | U3 GND | GND* | 14 | Black | Ring | |
| 23 | U2 VOUT 5 V | ESP32 VIN, U4 and U5 VCC | 20 | Green | JST-XH 3 | |
| 24 | U2, ESP32, U6, sensor grounds | GND* | 20 | Grey | Ring | Logic return, never joined to a servo return |
| 25 | U6 CH0 to CH6 | Servo pin 3 | 24 | Blue | 2.54 mm header | Twist with a grey wire grounded at GND* only |

## ESP32 pins

| GPIO | Function | Connects to |
|---|---|---|
| 21, 22 | SDA, SCL | PCA9685 |
| 25 | /OE | PCA9685 OE, 10k to 3V3 |
| 26 | PERMIT | Q1 gate through 100R, 10k gate to source |
| 27 | E-stop sense | S1 terminal 21; terminal 22 to GND* |
| 32, 33 | J2, J3 park switch | NC contact to GND* |
| 34 | 12 V current | ACS758 output through 10k/10k |
| 35 | 7.4 V current | ACS712 output through 10k/10k |
| 36 | 12V_SW sense | 47k from 12V_SW, 10k to GND* |
| 3V3 | - | PCA9685 VCC. **Leave the PCA9685 V+ terminal empty** |

GPIO27, 32 and 33 leave the box: add 100 nF to GND* at each ESP32 pin.

## Connector pinouts

| Connector | 1 | 2 | 3 | 4 to 6 |
|---|---|---|---|---|
| J2-R, J2-L, J3: Mini-Fit Jr **4-way** | +12 V | GND | PWM | empty |
| J1, J4: Mini-Fit Jr **6-way** | +7.4 V | GND | PWM | empty |
| J5, GRIP: JST-XH 3 | +7.4 V | GND | PWM | - |
| SW2, SW3: JST-XH 3 | NC | COM | empty | - |
| I2C: JST-XH 4 | 3V3 | GND | SDA | SCL (pin 4) |

The two Mini-Fit sizes differ on purpose: a 7.4 V servo cannot be plugged into 12 V. Cut off the big servos' original JR plugs; a 2.54 mm contact is not rated for 8 A. JST-XH is rated about 3 A, so it is used only for J5, the gripper and signals. Label both halves of every pair.

## Cable routing

| Joint | Route | Service loop | Service access |
|---|---|---|---|
| J1 | Rear window in P02, up through P07 and the P08 slot, centre hole in P09 | 300 mm flat coil under P07 | Four M5 bolts free the deck |
| J2 | Between the two servos, then on P31 saddles along P13 | 150 mm at the shoulder axis | Open |
| J3 | Through P13 channel, along the inside of P15 | 130 mm at the elbow axis | Lightening holes |
| J4 | Through P19 channel | 110 mm at the wrist axis | P18 comes off with 4 bolts |
| J5 | Outside of P21, tied to P24 | 200 mm loose loop | Open |

No wire may cross a stop pin or the gap between moving plates. Cycle each joint by hand before powering up.

# Bill of materials

Masses come from the CAD volume and an assumed print fill **[EST]**. Same data in `bom.csv`.

## Made parts

| P/N | Description | Qty | Material | Make by | Print orientation | Mass each |
|---|---|---|---|---|---|---|
| P01 | Base plate, 226 x 8, 6x M6 on 200 mm circle | 1 | 6061-T6 | CNC / waterjet | - | 792 g |
| P02 | Base housing, roller ring | 1 | PA6-CF, 6 walls, 35 % | FDM | Foot down; support under 8 roller bosses | 470 g |
| P03 | J1 servo shelf, 6 mm | 1 | 6061-T6 | CNC / waterjet, tap M4 | - | 118 g |
| P04 | Bearing cap (J1, J3, J4) | 3 | PA6-CF, 6 walls, 60 % | FDM | Bearing lip down, no support | 62 g |
| P05 | Output coupler, 15 mm journal | 6 | 7075-T6 | CNC lathe + mill | - | 13 g |
| P06 | Roller pin 8 x 23, M4 tapped both ends | 8 | Steel, 8 mm h6 shaft | Cut and tap | - | 9 g |
| P07 | Track disc 150 x 8 | 1 | 6061-T6 | CNC | - | 375 g |
| P08 | Turret hub with cable slot | 1 | PA6-CF, 6 walls, 50 % | FDM | Flat | 108 g |
| P09 | Turret deck 176 x 8 | 1 | 6061-T6 | CNC / waterjet | - | 514 g |
| P10R/L | Shoulder housing, right and left (mirrored) | 2 | PA6-CF, 6 walls, 60 % | FDM | Foot down; support in servo opening | 152 g |
| P11 | Shoulder yoke plate, 6 mm (same part both sides) | 2 | 6061-T6 | CNC / waterjet | - | 131 g |
| P12 | Upper-arm spacer (same part both sides) | 2 | PA6-CF, 5 walls, 25 % | FDM | Channel vertical | 34 g |
| P13 | Upper-arm web | 1 | PA6-CF, 5 walls, 25 % | FDM | Channel vertical | 79 g |
| P14 | Elbow plate, drive side, 6 mm | 1 | 6061-T6 | CNC / waterjet | - | 120 g |
| P15 | Elbow plate, idler side, 6 mm | 1 | 6061-T6 | CNC / waterjet, tap M3 | - | 119 g |
| P16 | Idler stub, 8 mm spigot (J3, J4) | 2 | Steel | CNC lathe | - | 15 g |
| P17 | Forearm plate, drive side, 6 mm | 1 | 6061-T6 | CNC / waterjet, tap M4 | - | 131 g |
| P18 | Forearm plate, idler side, 9.5 mm | 1 | PA6-CF, 100 % | FDM | Flat, outer face down | 106 g |
| P19 | Forearm spacer with cable channel | 1 | PA6-CF, 5 walls, 25 % | FDM | Channel vertical | 33 g |
| P20 | Wrist yoke | 1 | PA6-CF, 6 walls, 60 % | FDM | Front wall down, arms up | 62 g |
| P21 | Roll bearing cap with J5 stop groove | 1 | PA6-CF, 6 walls, 60 % | FDM | Front face down; bridge over groove | 44 g |
| P22 | J1 stop post, 10 x 28, M5 tapped | 2 | Steel | Lathe | - | 17 g |
| P23 | Tool flange, 4x M4 on 30 mm circle | 1 | 6061-T6 | CNC, tap M4 | - | 23 g |
| P24 | Gripper body | 1 | PETG-CF or PA6-CF | FDM | Flange face down; support under block | 39 g |
| P25 | Gripper cover | 1 | PETG-CF or PA6-CF | FDM | Top down, no support | 22 g |
| P26 | Pinion, module 1, 24 T, 8 mm stub | 1 | SLS PA12 (or CNC POM) | Print service | Gear face down | 4 g |
| P27 | Jaw + rack, right | 1 | PETG-CF or PA6-CF | FDM | Top face down, no support | 17 g |
| P28 | Jaw + rack, left | 1 | PETG-CF or PA6-CF | FDM | Top face down, no support | 16 g |
| P29 | Electronics box | 1 | PETG / ASA | FDM | Floor down | 257 g |
| P30 | Electronics lid | 1 | PETG / ASA | FDM | Flat | 104 g |
| P31 | Clip-on cable saddle | 10 | PETG | FDM | Base down | 2 g |

## Bought parts

| P/N | Description | Qty | Spec | Source |
|---|---|---|---|---|
| H01 | Servo DSSERVO DS51150-12V, 180 deg version | 3 | J2-R, J2-L, J3. 142 kg.cm and 8.0 A stall at 12 V (datasheet) | Robotics / DSSERVO reseller |
| H02 | Servo DSSERVO DS5160, 270 deg version | 2 | J1, J4. 65 kg.cm, 5 A stall at 7.4 V (reseller data) | Robotics / DSSERVO reseller |
| H03 | Servo DSSERVO DS3235-270 | 2 | J5, gripper. 35 kg.cm, 2.3 A stall at 7.4 V (datasheet) | Robotics / DSSERVO reseller |
| H04 | 25T aluminium disc horn, 25 mm | 7 | Drill 4x 3.2 mm on 16 mm circle to match P05 [EST pattern] | Robotics / RC |
| H05 | Bearing 6802-2RS, 15x24x5 | 12 | 2 per output coupler | Bearing supplier |
| H06 | Bearing 608ZZ, 8x22x7 | 11 | 8 track rollers, J3 and J4 idlers, gripper | Bearing supplier |
| H07 | Dowel pin 6 mm h6, hardened | 5 | 4x 15 mm + 1x 21 mm: J3 (one 15, one 21), J4 (two), J1 (one 22 mm, cut from 24) | Industrial hardware |
| H08 | Dowel pin 8 mm h6 | 4 | 2x 21 mm J2 stops, 2x 33 mm spring anchors | Industrial hardware |
| H09 | Dowel pin 4 x 10 mm | 1 | J5 stop | Industrial hardware |
| H10 | Extension spring, music wire | 2 | OD 11, wire 1.4, free length 50 over hooks, about 2.0 N/mm, 95 mm max | Spring supplier |
| H11 | Threaded rod M5 x 180 + 2 nyloc nuts, washers | 4 | Upper-arm tie rods | Hardware |
| H12 | M5 F-F hex standoff, 35 mm | 4 | J1 shelf | Hardware |
| H13 | M6 x 25 screw + washer | 6 | Bench mounting (length to suit bench) | Hardware |
| H14 | M5 screws | 28 | 8x M5x10 shelf standoffs, 2x M5x12 stop posts, 8x M5x16 shoulder feet, 4x M5x50 turret stack, 2x M5x25 spring posts, 4 spare | Hardware |
| H15 | M4 screws | 60 | 20x M4x10 big servo ears, 12x M4x45 bearing caps, 4x M4x60 forearm spacer, 4x M4x10 gripper to flange, 16x M4x8 roller pins, 4 spare | Hardware |
| H16 | M3 screws, class 12.9 | 72 | 24x M3x8 horn to coupler, 4x M3x16 J1 drive, 16x M3x14 J2/J3/J4 drive, 4x M3x10 J5 drive, 6x M3x8 stubs, 4x M3x10 J5 servo ears, 4x M3x12 gripper servo ears, 4x M3x14 roll cap, 4x M3x25 gripper cover, 2 spare | Hardware |
| H17 | M3 screws, class 8.8 | 26 | 4x M3x10 pinion to horn, 4x M3x16 park switches, 4x M3x10 lid, 10x M3x8 saddles, 4 spare | Hardware |
| H18 | Heat-set inserts | 1 | Kit: M3 x24, M4 x8 (J2 servo ears), M5 x8 (shoulder feet) | Hardware |
| H19 | M4 nyloc nut | 16 | Bearing caps, forearm spacer | Hardware |
| H20 | M5 nyloc nut | 8 | Turret stack, spring posts, spare (rod nuts are in H11) | Hardware |
| E01 | Power supply, Mean Well LRS-350-12 | 1 | 12 V, 29 A | Electronics distributor |
| E02 | ESP32 DevKit V1 (ESP32-WROOM-32) | 1 | 38 or 30 pin | Electronics distributor |
| E03 | PCA9685 16-channel PWM board | 1 | I2C 0x40, signals only | Electronics distributor |
| E04 | Buck converter, adjustable, 20 A | 1 | 12 V in, set to 7.4 V, at least 15 A continuous | Electronics distributor |
| E05 | Buck converter Pololu D24V50F5 | 1 | 5 V, 5 A | Pololu |
| E06 | K1 relay, 12 V coil, SPST-NO, 40 A DC or more, with socket | 1 | ISO mini automotive, e.g. TE V23134 (F7) family [verify exact suffix] | Automotive / distributor |
| E07 | K2 relay Omron MY2N 12 VDC + socket | 1 | DPDT, latch | Electronics distributor |
| E08 | E-stop, 22 mm mushroom, twist release, 2 NC contacts | 1 | e.g. Schneider XB4BS8444 [verify contacts] | Industrial electrical |
| E09 | RESET push button, 16 mm, momentary NO | 1 | 12 V, 1 A | Electronics distributor |
| E10 | Main switch, 30 A DC or more | 1 | e.g. Blue Sea 6005 | Marine / automotive |
| E11 | Fuse holders and ATO fuses | 1 | F1 30 A inline; 9-way or larger block: 2x 3 A spare, F2 3, F3-F5 10, F6 15, F7-F8 7.5, F9-F10 3 | Automotive |
| E12 | Current sensor ACS758LCB-050B | 1 | 40 mV/A | Electronics distributor |
| E13 | Current sensor ACS712ELCTR-20A | 1 | 100 mV/A | Electronics distributor |
| E14 | TVS diodes | 2 | 5KP15A on 12V_SW, 5KP8.5A on 7V4_SW | Electronics distributor |
| E15 | Capacitors | 1 | 2200 uF 25 V, 1000 uF 16 V low-ESR, 10x 100 nF | Electronics distributor |
| E16 | Semiconductors and resistors | 1 | IRLZ44N, SB560, 2x 1N4007, 220R 2 W, 7x 10k, 47k | Electronics distributor |
| E17 | Snap switch Omron V-15 series, roller lever | 2 | Park switches, 22.2 mm hole spacing | Electronics distributor |
| E18 | Connectors | 1 | XT60 pair, Molex Mini-Fit Jr 4-way x3 and 6-way x2 pairs, JST-XH 3-way x4 and 4-way x1 | Electronics distributor |
| E19 | Silicone wire, spiral wrap, heat-shrink | 1 | 12/14/16/18/20/24 AWG, colours in 03_wiring.md | Electronics distributor |

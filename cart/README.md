# Shelf robot

A low, flat robot for moving stock around a small shop. It drives under a shelf, lifts it 8 mm off the floor, carries it to another spot and sets it down. It finds its way on a grid of dark tape, and you control it from a phone.

The layout follows the well-known warehouse robots that carry whole shelves. The parts, code and shape here are original.

![Robot under its shelf](images/robot_and_shelf.png)

**Status: tested in simulation only.** Nothing has been printed, wired or driven.

## Try it now

Open [drive.html](drive.html) in a browser. It runs the robot's real control code in a pretend workshop: fetch shelves, put people in the way, press the E-stop.

## What it can do

| | |
|---|---|
| Size | 548 x 370 x 167 mm, about 9.5 kg (estimate) |
| Shelf | 480 mm square, 2 levels, 9 or more sorting-cell bins a level |
| Load | up to 10 kg of goods, plus a 5 kg shelf |
| Speed | 0.4 m/s empty, 0.3 m/s loaded, 0.15 m/s going under a shelf |
| Floor | grid of 19 mm dark matt tape, lines 700 mm apart, up to 8 x 8 crossings |
| Battery | 12.8 V 6 Ah, about 6 hours at half duty (estimate) |

## Results (simulated)

Each test robot had slightly different wheels, motors, drag, sensor noise and battery level, and its shelves were set down slightly crooked.

| Test | Result |
|---|---|
| 1,280 shelf moves by 160 robots | all finished, nothing touched |
| Placing accuracy | within 4.4 mm of the crossing |
| Closest it came to a shelf leg | 11.6 mm |
| Average time to fetch and place a shelf | about 34 seconds |
| Person in the way | stops without touching, carries on when clear |
| E-stop, bumper, lost phone, blocked wheel, dead or miswired wheel sensor, missing tape or crossing, silent distance sensors, low battery, stuck or slipping lift | stops every time and says why |
| CAD | 105 parts, no clashes with the lift down |

## Before you build

- **Not a certified safety system.** It weighs up to 25 kg loaded. Keep children and pets away, and have someone qualified check it before people work near it.
- **Shelf legs stick out past the bumper** by 55 mm a side. The distance sensors look there, but a leg can still catch a foot. The sensors also miss things much lower or higher than about 125 mm; the bumper is meant to catch the low ones.
- **It can't feel whether a shelf is seated.** Set shelves down by hand within 8 mm and 2 degrees of the crossing. The cones correct up to 15 mm in total.
- **The E-stop is low, at the back.** When the robot is under a shelf, the Stop button on the phone is easier to reach. The E-stop doesn't lower the shelf.
- **Lift screws only just hold by friction** when the power is off. If they slip, the shelf settles 8 mm onto its own feet.
- **Flat floor only.** There is no brake, so it can roll on a slope when stopped.
- **The arm can't reach it.** Someone moves the bins between bench and shelf.

## Build

1. Print everything in `stl/`; quantities are in `bom.csv`. The files already lie on their print side. The lift deck, lift plate and shelf pad need a 256 mm printer. Use supports for the lift deck and drive pods.
2. **Drive pods:** press two 608 bearings into each. Bolt the motor to the inside plate, slide the coupling and 8 mm axle in, then fit the hub and wheel.
3. **Frame:** join the 480 mm rails and 214 mm cross bars with corner brackets. Bolt the pods under the rails at the middle, and the casters on their spacers under the cross bars. **The casters must hang 2 mm off the floor.** Measure yours and change `CASTER_H` if needed.
4. **Lift:** drop four 608 bearings into the deck from above. Fit the screws, clamp a pulley on each so it rests on the inner ring, and run the belt round all five pulleys. Slide the motor back until the belt is snug.
5. Screw the four nuts into the lift plate from below, bolt on the guide tube and cones, and stick on the rubber pads. Turn all four screws by hand until the plate is level, then tighten the pulleys.
6. **Lift switch:** screw it to its mount (C19) at the right-hand edge of the deck. Slide it up or down in its slots until the plate opens it in the last 0.5 mm of travel down.
7. Fit the trays, battery strap, electronics plate, end plates, distance sensors and bumpers. Add the shell last.
8. Lay the tape. Lines must run 150 mm past the outer crossings.

## Wiring

Disconnect the battery first.

| From | To | Note |
|---|---|---|
| Battery + | 15 A fuse, then power switch | Fuse within 100 mm of the battery |
| Power switch | 5 V regulator, then ESP32 VIN | Stays on after an E-stop |
| Power switch | E-stop (normally closed), then relay coil | Diode across the coil |
| Power switch | Relay contact, then MOTOR+ | 30 A automotive relay |
| MOTOR+ | MDD10A supply; TMC2209 VM | 470 uF at the MDD10A, 100 uF at the TMC2209 |
| MOTOR+ | 56k, then GPIO36, then 10k to ground | Shows battery level and E-stop |
| GPIO25 / 26 | MDD10A PWM1 / DIR1 (left) | 10k from each PWM to ground |
| GPIO27 / 14 | MDD10A PWM2 / DIR2 (right) | |
| GPIO32, 33 / 34, 35 | Left / right encoder A, B | Encoders on 3.3 V; 10k to 3.3 V on 34 and 35 |
| GPIO4 / 13 / 15 | TMC2209 STEP / DIR / EN | MS1 and MS2 to ground (8 microsteps); 10k from EN to 3.3 V |
| GPIO18 / 19 / 23 / 5 | MCP3008 CLK / DOUT / DIN / CS | Its 8 inputs go to the line sensor, left to right |
| GPIO21 / 22 | I2C to the three VL53L1X and the PCF8574 | PCF8574 P0, P1, P2 to XSHUT left, centre, right |
| GPIO39 | Front bumper switches in series, then ground | Normally closed; 10k to 3.3 V |
| GPIO17 | Rear bumper switches in series, then ground | Normally closed |
| GPIO16 | Lift switch, then ground | Normally closed |

## First start

1. Install the Arduino ESP32 core 3.x and the Pololu `VL53L1X` library, then upload `firmware/cart_controller`.
2. **Put the robot on blocks with its wheels in the air.** Open the serial monitor at 115200. It prints the Wi-Fi password, made at random on first start.
3. Restart it and type `C` to teach the line sensor your floor and tape.
4. Join the `shelf-robot` Wi-Fi and open `http://192.168.4.1`. Press **Lift down**, then drive gently by hand. If it reports a wheel turning the wrong way, swap that encoder's A and B wires.
5. On the floor, place it on a crossing, pick that cell, set its facing and press **Robot is here**. Mark where the shelves are with **Shelf on/off**.
6. Pick a shelf and press **Fetch shelf**. Pick an empty cell and press **Put shelf here**.

After any stop or fault, press **Reset**, then tell it where it is again.

The same commands work over USB: `HOME x y h`, `GRID w h`, `SHELF x y 0/1 [facing]`, `GO x y`, `FETCH x y`, `PUT x y [facing]`, `LIFT UP/DOWN`, `DRIVE m/s rad/s`, `STOP`, `RESET`, `STATUS`, `MAP`.

## Test it yourself

    python cart/calc/sizing.py           # motors, lift, battery, tipping
    sh cart/sim/build.sh                 # control code in the pretend workshop
    python cart/sim/build_page.py        # rebuild the phone page and drive.html
    sh cart/cad/build.sh                 # rebuild CAD, check clashes, export print files

Sizes are in `cart_layout.py`. If you change one that the control code also uses (wheel, track, grid), change it at the top of `firmware/cart_controller/cart_core.h` too.

The ESP32 program has been compiled against stand-in headers only, not with the real ESP32 tools.

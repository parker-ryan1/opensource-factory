# Shared by all the shop machines

- `axis_core.h`: the motion controller. Every machine's ESP32 and every simulation runs this same file. Test it: `sh common/test/build.sh`.
- `firmware/machine/machine.ino`: one ESP32 program for every machine. Copy `common/axis_core.h` and the machine's `firmware/machine.h` next to it, then upload with the Arduino IDE (ESP32 core 3.x).
- `sim/shop.py`: talks to a real machine over USB, or to its control code in a pretend world.
- `cad/build.sh NAME`: rebuilds a machine's CAD, print files and picture. `cad/clash.py NAME`: checks every pair of parts for overlap, including at the ends of travel.
- `firmware/check.sh`: compiles the program for every machine against stand-in headers. It does not replace a compile with the real ESP32 tools.

- `cad/touch.py NAME`: finds parts that touch nothing. `cad/swing.py`: turns parts through an angle and looks for hits. `cad/cutlist.py NAME`: lists profile and rail lengths.

## Extras a machine can switch on in its `machine.h`
- `HAS_SERVO` with `SERVOS[]`: a servo that follows one or two outputs. `rest` is where it goes when they are off.
- `PROBE_LATCH`: catches pulses too short for the main loop. `STATUS` ends with `N` and the count.
- `PIN_HX_DATA`, `PIN_HX_CLOCK`: adds the `WEIGH` command for an HX711 load cell.
- An axis with home direction 0 has no switch: `HOME` calls the present spot 0.
- Any fault switches every output off, so nothing jumps when the E-stop is released.

## Wiring rules for every machine
- The E-stop button drops a relay that cuts motor power. It must work with the ESP32 unplugged. `PIN_POWER` reads that supply through a divider (3.3 V at most).
- Home, touch and guard switches are normally closed to ground, so a broken wire stops the machine.
- Servos and heaters take their power from the same relay as the motors.
- One fuse per supply. Earth the frame.
- Pins are in each machine's `firmware/machine.h`. Pins 34 to 39 have no pull-ups.

Nothing here is a certified safety system.

## Compiling for the real chip

`sh common/firmware/compile_esp32.sh` compiles the arm, belt, shelf robot and all seven machines with the real ESP32 tools (arduino-cli, `esp32:esp32` core 4.0.0; the shelf robot also needs Pololu's `VL53L1X` library). All ten compile. None has been loaded onto a board yet.

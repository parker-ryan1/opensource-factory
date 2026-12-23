# Shared by all the shop machines

- `axis_core.h`: the motion controller. Every machine's ESP32 and every simulation runs this same file. Test it: `sh common/test/build.sh`.
- `firmware/machine/machine.ino`: one ESP32 program for every machine. Copy `common/axis_core.h` and the machine's `firmware/machine.h` next to it, then upload with the Arduino IDE (ESP32 core 3.x).
- `sim/shop.py`: talks to a real machine over USB, or to its control code in a pretend world.
- `cad/build.sh NAME`: rebuilds a machine's CAD, print files and picture. `cad/clash.py NAME`: checks every pair of parts for overlap, including at the ends of travel.
- `firmware/check.sh`: compiles the program for every machine against stand-in headers. It does not replace a compile with the real ESP32 tools.

## Wiring rules for every machine
- The E-stop button drops a relay that cuts motor power. It must work with the ESP32 unplugged. `PIN_POWER` reads that supply through a divider (3.3 V at most).
- Home, touch and guard switches are normally closed to ground, so a broken wire stops the machine.
- One fuse per supply. Earth the frame.
- Pins are in each machine's `firmware/machine.h`. Pins 34 to 39 have no pull-ups.

Nothing here is a certified safety system.

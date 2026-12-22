# Firmware

`arm_controller/arm_controller.ino`: ESP32 Arduino core (2.x or 3.x), board "ESP32 Dev Module", no extra libraries. Serial 115200, newline-terminated.

**Tested on a PC only.** `host_test/` runs the real `.ino` against simulated hardware (48 checks). It has not been compiled with the ESP32 toolchain or run on a board. Rerun with:

    cd host_test
    g++ -std=c++17 -I. test.cpp -o test && ./test

## Start-up

1. Self-test runs with servo power off.
2. Put the arm at PARK, press the hardware RESET button.
3. Check J1, J4 and J5 by eye, send `HOME`.

## Commands

| Command | Action |
|---|---|
| `J a1 a2 a3 a4 a5` | Move joints, degrees |
| `XYZ x y z pitch roll` | Move the grip point, mm from the base centre, z from the bench. Pitch -90 is straight down |
| `GRIP mm` | Travel per jaw, 0 closed to 30 open |
| `PAYLOAD kg` | Declare the load, **before** lifting it. Refused while the arm is moving |
| `SAFE`, `PARK` | Compact pose; rest pose on the switches |
| `STOP` | Stop and hold |
| `STATUS` | Pose, currents, torque, load time |
| `CAL ch LO/HI us`, `SAVE` | Pulse width at a joint's lower or upper soft limit; store it |
| `RESET` | After a fault or E-stop: self-test, then wait for the RESET button |

Example: `PAYLOAD 0.5`, `XYZ 300 0 150 -90 0`, `GRIP 20`, `PARK`.

## Limits

- Inverse kinematics is a stub: elbow-up only, and moves are joint-space curves, not straight lines.
- The torque guard trusts the payload you declare. It cannot weigh the load.
- After 60 s under load only `PARK` is accepted; 60 s of use needs 140 s at PARK.
- `STOP` halts abruptly. Prefer it for low speeds; use the E-stop in an emergency.
- `PWM_HZ` is 50 as specified. 200 gives four times finer steps.

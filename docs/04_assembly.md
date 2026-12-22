# Assembly and commissioning checklist

![Exploded view](../images/exploded.png)

Use thread locker on every metal-to-metal screw. An editable exploded model is in `cad/arm_exploded.sc` and `step/ARM_exploded.step`.

## Before cutting metal

- [ ] Buy one DS51150, one DS5160, one DS3235 and their disc horns first. Measure horn height, shaft offset and ear holes against `01_spec.md`.
- [ ] Print one P04 and check the 6802 fit (24.1 mm bore) and the 608 fit in P18 (22.05 mm).

## Mechanical

- [ ] Fit heat-set inserts in P10, P20, P21, P24, P25 mating holes and P29. Tap M4 in P03, P17, P23; M3 in P05, P15.
- [ ] Centre every servo at 1500 µs **on the bench, with no load**, before fitting its horn.
- [ ] Clock each horn to the joint's mid-range: J1 0°, J2 47.5°, J3 -22.5°, J4 0°, J5 0°. A 25T spline with four horn holes gives 3.6° steps, so the leftover error is under 1.8°; CAL removes it.
- [ ] Bolt horns to couplers P05, press two 6802 bearings into each cap or housing, insert coupler, then slide the servo in.
- [ ] Base: P01, standoffs, P03 with J1 servo and cap, then P02 with the four lower rollers.
- [ ] Lower P07 onto the rollers, bolt it to the J1 coupler, then fit the four upper rollers. The disc must turn freely without rocking.
- [ ] Bolt both P10 housings (servos fitted) to P09 **from below**, then fit P08 and the deck with 4x M5x50.
- [ ] Upper arm: stack P11, P12, P14/P15, P13 on the four M5 rods. Tighten on a flat surface.
- [ ] Forearm: both servos and caps on P17, then P19 and P18. Fit into the elbow plates; add stub P16 last.
- [ ] Fit wrist, roll cap, tool flange and gripper. Run a cable through each joint as you go.
- [ ] Fit stop pins. **By hand, unpowered, check that every joint reaches its hard stop without a wire going tight.**
- [ ] Adjust the park switches: each opens at the park angle, and closes again within 10° of leaving it.
- [ ] Fit the springs **last, with the arm raised to 60° or more**, where they are slack.

## Electrical, servos unplugged

- [ ] Continuity: no short from 12V_SW, 7V4_SW or 5 V to GND*.
- [ ] Bench supply at 12 V, 1 A limit: set U3 to 7.4 V and U2 reads 5.0 V.
- [ ] RESET closes K1. E-stop opens it. Releasing the E-stop does **not** close it again.
- [ ] Reverse the bench supply at 1 A: K1 stays open and nothing heats up.
- [ ] Unplug one E-stop wire: K1 opens. Repeat for the sense wire: firmware reports E-STOP.

## Commissioning

- [ ] Plug in one servo at a time and check direction with small moves. Do not connect J2-L yet.
- [ ] Calibrate each joint with a digital angle gauge: `CAL ch LO us`, `CAL ch HI us`, `SAVE`.
- [ ] Shoulder pair: calibrate J2-R alone, then adjust J2-L until the 12 V current at `SAFE` is lowest. Two servos fighting each other overheat quickly.
- [ ] Set the arm at PARK, press RESET, send `HOME`. Then `SAFE`, then `PARK`.
- [ ] Press the E-stop during a slow, empty move **with a soft block under the arm**.
- [ ] Load test 0.5, 1.0, 1.5 kg at full reach, 10 s each. Then 60 s at 1.5 kg: servo cases must stay under 65 °C.
- [ ] Measure repeatability with a dial gauge, 10 returns. Record the real figure.

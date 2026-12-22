# Known risks

| Risk | Severity | Mitigation |
|---|---|---|
| **Arm sinks when the E-stop is pressed.** Hobby servos have no brake | High | Springs carry about 90 % of the empty arm when level, but none of the payload and little above 45°. Keep hands out from under it. For people working nearby, add a 24 Nm or larger power-off brake at J2 |
| **Servos jump at power-up.** They cannot report where they are | High | Home only from PARK. Switches prove J2 and J3; J1, J4 and J5 rely on the operator looking |
| J2 and J3 torque factor is only 2.03, against stall | High | Weigh the links, use the firmware payload guard, keep to 60 s. Cheapest extra margin: lighter forearm plate or 1.25 kg payload |
| Shoulder servos fight each other | High | CAL procedure, separate 10 A fuses, current trip |
| Pinch points: yoke plates past P10, tail lever at the stop pin, elbow and wrist plates, gripper rack, springs | High | Mark in yellow, keep fingers out while powered, cover the springs |
| Hot surfaces: J2 and J3 servo cases, U3 heatsink, K1 | Medium | Can pass 60 °C. Label them, leave the box vents clear, let it cool before touching |
| ±1 mm repeatability is not reached | Medium | See `01_spec.md`. Use fixtures, a compliant tool or camera feedback for assembly |
| Relay K1 welds closed | Medium | Self-test refuses to start if the rail is live. SW1 is the second way to cut power |
| Single-channel E-stop, not a certified safety function | High near people | Do a risk assessment. Collaborative or guarded industrial use needs a certified safety relay |
| Printed stop P18 is marginal in a full-stall impact (about 50 MPa local [EST]) | Medium | Hard stops are for faults, not routine use. Inspect after any hit |
| PA6-CF absorbs water and creeps | Medium | Dry before printing, retighten bolts after 24 h and then monthly |
| Servo horn and DS5160 dimensions are assumed | Medium | Measure real parts before cutting P05, P03 and P17 |
| Supply is 29 A but all servos stalled would draw about 34 A | Low | Firmware trips at 20 A on the 12 V rail; F1 is 30 A |
| Field use: no sealing against rain or dust | Medium | Indoor design. Outdoors it needs covers, and spray-proof connectors |

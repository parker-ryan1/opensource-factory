# Design spec sheet

![Arm in a working pose](../images/pose_work.png)

| Item | Requested | Designed |
|---|---|---|
| Joints | 5 + gripper | 5 + gripper |
| Reach, shoulder axis to grip point | 550 mm | 550 mm (215 + 175 + 160) |
| Payload at full reach | 1.5 kg | 1.5 kg, lowest torque margin 2.03 |
| Payload at 275 mm | 3 kg | 3 kg **only** with the tool pointing down and the elbow at least 100 mm forward |
| Repeatability | ±1 mm | **Not met.** About ±4 to 6 mm at 50 Hz [EST] |
| Mass | - | About 6.2 kg with electronics box and cables, 2.2 kg moving past the shoulder [EST, from CAD volumes] |
| Shoulder height | - | 194 mm above the bench |
| Gripper opening | - | 1 to 61 mm |
| Duty | 30 %, 60 s max | Enforced in firmware |
| Supply | 12 V DC | 12 V, 29 A supply, 30 A main fuse |

## Joint limits

| Joint | Soft limit | Hard stop | Stop hardware |
|---|---|---|---|
| J1 yaw | ±125° | ±130° | 6 mm pin on P07 against posts P22 |
| J2 shoulder | -20° to 115° | -25° to 120° | 8 mm pins in P10 against yoke plates P11 |
| J3 elbow | -110° to 65° | -115° to 70° | 6 mm pins in P18 against plate P15 |
| J4 wrist pitch | ±90° | ±95° | 6 mm pins in P18 against yoke P20 |
| J5 roll | ±120° | ±125° | 4 mm pin in P23 inside the groove in P21 |

## Torque, using CAD masses

| Joint | Servo | Required at 1.5 kg, 550 mm | Stall torque | Safety factor |
|---|---|---|---|---|
| J1 | DS5160, 7.4 V | 1.60 Nm (2 rad/s² + 0.3 Nm friction) | 6.37 Nm | 3.99 |
| J2 | 2 x DS51150, 12 V | 13.70 Nm | 27.85 Nm | 2.03 (about 3.2 with the springs) |
| J3 | DS51150, 12 V | 6.85 Nm | 13.93 Nm | 2.03 |
| J4 | DS5160, 7.4 V | 2.75 Nm | 6.37 Nm | 2.32 |
| J5 | DS3235, 7.4 V | 0.49 Nm (load 30 mm off axis) | 3.43 Nm | 6.98 |

Method: `calc/torque.py`. J2 = Σ(m·g·x) + 1.5·9.81·0.550 = 5.61 + 8.09 = 13.70 Nm.

- J2 and J3 have almost no spare margin. **Weigh the finished links.** About 35 g extra at the gripper takes J2 or J3 below 2.0.
- These factors compare against *stall* torque, which a servo can hold only briefly. DSSERVO publishes no continuous rating.
- The J2 factor assumes both shoulder servos share the load equally. That depends on the CAL step in commissioning.

### 3 kg at 275 mm, tool pointing down

| Elbow forward of shoulder | J3 factor | J2 factor |
|---|---|---|
| 75 mm | **1.83, below 2** | 2.50 |
| 100 mm | 2.09 | 2.46 |
| 115 mm | 2.28 | 2.43 |
| 130 mm | 2.52 | 2.40 |

With 3 kg and a level forearm J3 falls below 2, so the firmware refuses SAFE and PARK until the load is set down.

## Where the math changed the brief

1. **12 V servo rail for J2 and J3.** The strongest 7.4 V servo here gives 6.4 Nm; J2 needs 27.4 Nm of stall torque for a factor of 2. Both rails are fused and both are cut by the E-stop.
2. **No GT2 belts.** At the shoulder a 60-tooth pulley would pull about 717 N; a 6 mm GT2 belt works at roughly 100 to 150 N [EST].
3. **Counterbalance springs.** Two springs carry 5.0 of the 5.6 Nm unladen moment with the arm level. They go slack above about 45°.
4. **Repeatability.** One PCA9685 count at 50 Hz is 4.9 µs: 0.44° on a 180° servo (4.2 mm at the tip) and 0.66° on a 270° servo (6.3 mm). The DS51150 deadband adds 2.6 mm. Cheapest improvement: set `PWM_HZ` to 200 (these servos accept 50 to 330 Hz), giving about ±2 to 3 mm [EST]. Reaching ±1 mm needs joint encoders or geared bus servos, a different drive design.

## Structure

- Each joint: servo, 25T disc horn, coupler P05, two 6802 bearings, link. The spline carries torque only.
- Base yaw runs on eight 608ZZ rollers (four below and four above track disc P07), so tilt load never reaches the J1 servo.
- Tool flange P23: 4x M4 on a 30 mm circle. **Changing the gripper means removing its servo first (4 screws)** to reach two of the flange bolts.

## Mounting variants

- **Mobile base:** use the same 6x M6 on 200 mm. The arm and load apply 13.7 Nm of tipping moment, so check the vehicle's stability with the arm out to the side.
- **Drone frame:** not recommended as is. The arm weighs about 5.8 kg without its electronics box, and swinging 1.5 kg at 550 mm shifts the balance by 0.83 kg·m. If you need it: bolt deck P09 directly to a 4x M5 plate on vibration dampers, drop the yaw base (saves about 2.4 kg [EST]), limit payload to 0.5 kg, stow at PARK for flight, and have the flight controller's margins checked.

## Assumptions

- Payload centre of mass is at the grip point, 550 mm from the shoulder axis.
- DS51150 and DS3235 figures and mounting dimensions are from DSSERVO datasheets. Output-shaft offset (13 mm) and ear thickness (4 mm) on the big servos are scaled from the drawing **[EST]**.
- DS5160 has the same case as the DS51150 (65 x 30 x 48 mm agrees; its hole pattern is **[EST]**).
- All servos use a 25T spline and a 25 mm disc horn whose top sits 56.8 mm (big) or 48.0 mm (small) above the case bottom **[EST]**. **Measure this before cutting P05.**
- Printed density 1.18 g/cm³ with the fill listed in the BOM **[EST]**. Indoor use, 0 to 40 °C.

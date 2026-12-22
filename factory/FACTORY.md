# Small drone factory

[Watch the 3D replay](replay.html) | [Parts list and shops](parts_list.md) | [Spreadsheet](parts_list.csv) | [Hands](../hands/HANDS.md)

## Flow
Printers -> **R1** motors into pods -> person: inserts, wires, soldering -> belt: **R2** shell, flight stack, arms -> person: connectors, GPS, radio, camera -> **R3** upper shell, 12 screws, photos -> person: setup, spin test without props -> person: props, flight test, packing.

People do the soldering, wiring, calibration and flight tests. A low-cost arm is not good at these, and they decide whether the drone is safe.

## Simulated output (8-hour shift, printers run overnight)
| Printers | People | Drones a day, 3 arms | Drones a day, all by hand | People busy (arms) |
|---|---|---|---|---|
| 4 | 1 | 5.6 | 5.4 | 75% |
| 6 | 1 | 7.3 | not run | 97% |
| 6 | 2 | 8.4 | 8.4 | 55% |
| 8 | 2 | 11.2 | not run | 73% |
| 8 | 3 | 11.2 | 11.4 | 49% |
| 12 | 4 | 16.8 | not run | 55% |

- Each drone needs about 8.4 printer-hours and 65 minutes of people time (87 without robots).
- **Arms save about 22 minutes of work per drone, but add almost no output while printers are the limit.** Printers sit idle about half the time, mostly waiting overnight for a plate swap.
- Arm cycles: R1 7.4 min, R2 4.2 min, R3 4.8 min, plus 15% allowance.

## Best order to buy
1. **4 printers, benches, test stands.** Build the first 5-10 drones by hand and fix the design.
2. **One AR4 as cell R1** with motor, soft and screwdriver hands. It is the most repetitive job.
3. **More printers**, once people have spare time.
4. **Belts, R2 and R3** last, above about 8 drones a day.

## Robot software
- `ar4_cell.py` plays a cell's joint path through [Annin's Python API](https://github.com/Annin-Robotics/ar4-hmi/blob/main/Python_API_User_Guide.md). It only prints unless you add `--live`, and has not run on a robot.
- Try each path in the AR4 software's virtual robot first. I did not install or run that software.
- **Licence:** the AR4 software and designs are non-commercial. Building them into a commercial service or automated system needs a commercial licence: info@anninrobotics.com. Get this in writing before selling drones made here.

## Assumptions to check
Print flow 7 mm3/s, 5% failed prints, 15% spread in people's times, 20 min prep, 9 min wiring, 14 min bench test, 14 min flight test, 6% bench failures. All are estimates at the top of [sim.py](sim.py); replace them with your own timings and rerun `python factory/sim.py`.

Arm geometry and limits are from the open ROS driver, which covers up to MK3; check against MK5. The reach test covered 348 poses with the hand pointing straight down. 

**Path collision check:** `python factory/collide.py` steps through every planned path 1 degree at a time and checks the arm and hand against the table, belt, work and base. Results: all three cells clear. The smallest hand-to-belt gap while travelling is 29 mm in R1, 39 mm in R2 and 21 mm in R3. This check found that R2 used to swing the lower shell about 9 mm into the belt zone; the planner now lifts over the belt first. Arm thickness, belt extent and carried-part depth are estimates, and guards, cables, feeders, hand racks and neighbouring arms are **not** checked.

## Safety
- AR4 arms have no safety-rated stop. Guard each cell with an interlocked door that cuts motor power.
- Li-ion packs: charge attended, in a fire-safe area. Reject any dropped or dented pack.
- No props until flight test. Fly behind a net or outside.
- PA6-CF and PETG-CF printing and carbon cutting need extraction and a mask.

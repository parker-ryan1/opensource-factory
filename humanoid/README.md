# Humanoid helper

A walking shop helper with two arms and two hands. It walks to a bench, lifts a tote, carries it to another bench and sets it down. It has no weapons and no mounts for any.

![The robot](freecad/pictures/robot.png)

**Status: designed and simulated only.** Nothing has been bought, printed, machined, wired or run.

## What it is

| | |
|---|---|
| Size | 1.5 m tall, about 38.7 kg from the design |
| Motors | 40 in the physics model: 12 in the legs, 12 in the arms, 12 in the hands, 3 for the waist turn and head, 1 for the waist bend |
| Joint motors | 27 RobStride: 8 RS03, 11 RS02, 2 RS00, 6 RS05 |
| Waist bend | two linear actuators working together, so the real robot has 41 drives |
| Power | 48 V 15 Ah battery in the chest, contactor, 60 A fuse, E-stop on the back |
| Computer | NVIDIA Jetson Orin Nano Super in the chest, a small controller in each upper arm for the hand |
| Sensors | depth camera, balance sensor, four load cells in each foot, encoders in the motors |

## Folders

| Folder | What's in it |
|---|---|
| [model/](model) | The physics model. `read_cad.py` turns the 3D design into `links.json` and `mesh/`. `build_model.py` turns `links.json` into the robot and work cell files |
| [sim/](sim) | The control program and simulator (C++), and the tests |
| [freecad/](freecad) | The jointed robot in FreeCAD, with scripts that check fit, movement and strength. See its [guide and results](freecad/README.md) |
| [viewer/](viewer) | A 3D page that plays back recorded runs |
| `out/` | Made by the build. Not kept in git |

## How the control works

- **Balance:** 500 times a second, a solver picks joint movements and foot forces that best follow the wanted motion. It keeps each main joint motor inside its limits and the feet from slipping.
- **Walking:** it tracks the "capture point", the spot the robot would tip towards. It steers that point by shifting pressure under the feet, and by changing where the next foot lands.
- **Catching step:** if a shove pushes the capture point outside the feet, it steps to catch itself.
- **Weighing:** the foot load cells show how heavy the load is and whether the robot still has it.

## Build and run

You need Python 3 with numpy, zig or g++, and **MuJoCo 4.2.0**. MuJoCo is Apache-2.0 and is not included: download it and set `MUJOCO` to its folder. The processor must support AVX2 and FMA. Run everything from the top folder of the repo, in a Unix-style shell (Git Bash on Windows).

```
python humanoid/model/build_model.py              # rebuild the physics model
MUJOCO=/path/to/mujoco-4.2.0 sh humanoid/sim/build.sh
humanoid/out/sim.exe stand 60 0                   # shove it sideways, 60 N for 0.1 s
humanoid/out/sim.exe walk 0 -1.2                  # walk 1.2 m forward
humanoid/out/sim.exe walk 1 -1 90                 # walk and turn 90 degrees
humanoid/out/sim.exe fetch                        # carry the tote between benches
python humanoid/sim/test.py                       # all 35 tests
python humanoid/sim/test.py push                  # one group: fetch, fetchodd, push or walk
```

The program is called `sim.exe` on Linux too. Distances are in metres. The robot faces -y and its left is +x.

If the 3D design changes, run `python humanoid/model/read_cad.py EXPORT_FOLDER` first. [export.sh](freecad/export.sh) makes that folder from the design's own files, which are not in this repo.

To watch a run:

```
VIEW=humanoid/out/fetch.view humanoid/out/sim.exe fetch > humanoid/out/fetch.txt
python humanoid/sim/make_view.py humanoid/viewer "fetch|Fetch a tote|humanoid/out/fetch.view|cell.xml|humanoid/out/fetch.txt"
python -m http.server -d humanoid/viewer
```

Then open `http://localhost:8000`. The page loads its 3D library from the internet.

## Results (simulated)

33 of 35 passed.

| Test | Passed | Notes |
|---|---|---|
| Fetch a 3 kg tote, with sensor noise | 10 of 10 | 28 to 57 mm from the mark, about 76 s each |
| Fetch with a slippery floor (friction 0.5), a 2 kg tote, a 5 kg tote, or the robot 2 kg heavier than it thinks | 3 of 4 | **The 5 kg tote failed:** it tips in the hands and slips. The arms are designed for 2 kg a hand |
| Shoved while standing: 60, 100 and 140 N for 0.1 s, from four directions | 11 of 12 | **It falls at 140 N backwards** |
| Walk forward, back, sideways and turning; on slippery floors; heavier than it thinks | 9 of 9 | Friction down to 0.25, and up to 5 kg heavier |

**Motor heat:** averaged over one fetch, three kinds of motor ran above their continuous rating: arm turn (7.6 of 5 Nm), wrist twist (3.5 of 1.6 Nm) and hip pitch (20.3 of 20 Nm). They need rests or more cooling for back-to-back jobs. All stayed under their peaks.

A fetch passes if the tote ends upright on the second bench, within 80 mm of its mark. The other tests pass if the robot is still standing at the end.

## Limits

- **It knows its own position too well.** The controller reads the true position of the robot's body from the simulator. A real robot must estimate it from its sensors, and that part isn't written.
- **It is told where the tote is**, with a few mm of noise. No camera finds it. The second bench's place is fixed in the code.
- **The control program runs only in the simulator.** There is no code for the real motors, wiring, camera or E-stop yet.
- **Motor friction and rotor inertia are estimates.** Motor limits are the maker's figures, set in [build_model.py](model/build_model.py) and listed below.
- **The waist bend stays straight in the simulated jobs.** The model also leaves out the actuators' slow speed, 4.8 mm/s, so a full bend takes about 8 seconds.
- **Cables aren't drawn.** Leave slack at every joint and check the full travel by hand.
- **The FreeCAD checks found faults.** They cover this version (270 bodies, 38.7 kg). The pelvis cuts up to 0.9 mm into its printed guard, and the hip bracket relies on its back plate and rear pin. See the [results](freecad/README.md).

| Motor in the simulator | Peak | Continuous | No-load speed |
|---|---|---|---|
| RS03: hip pitch, hip swing, knee, shoulder pitch | 60 Nm | 20 Nm | 20.4 rad/s |
| RS02: hip turn, calf (two an ankle), waist turn, shoulder lift, elbow | 17 Nm | 6 Nm | 42.9 rad/s |
| RS00: arm turn | 14 Nm | 5 Nm | 33 rad/s |
| RS05: neck, head, wrist | 5.5 Nm | 1.6 Nm | 50.3 rad/s |
| Finger motors | 0.33 Nm | 0.11 Nm | 11.5 rad/s |
| Waist bend, both actuators | 42 Nm | not set | not set |

Peak torque is available up to half the no-load speed, then falls to nothing at full no-load speed. The continuous rating is reported, not enforced.

## Before you build

- **Have someone qualified check the whole design** before you order metal, and again before you power it.
- **Confirm the rear motor fixings with RobStride before ordering metal.** The drawings don't dimension the RS02's rear holes. They also show no mounting for the rear pins at the hip swing, knee, shoulder and elbow.
- **It goes limp when power is cut or the E-stop is pressed, and will fall.** Do every early test with it hanging from a hoist strap through its two lifting eyes. Use a hoist rated for 150 kg or more, and keep people 2 m away.
- **The knees are too weak for a one-leg squat.** At 90 degrees that needs 75 Nm. The motor's peak is 60 Nm.
- **The waist is too weak for a full bend with a load.** With arms out and 2 kg in each hand it needs 50 Nm. The actuators give about 42 Nm.
- **Known faults in the design as drawn. Fix these before ordering metal or connecting a battery:**
  - *Stop button:* the only one is on the robot's back, out of reach if it falls or you're standing clear. Add a second latching stop on a cable of 3 m or more, and a separate start button.
  - *Ankle rods:* nothing locks the rod ends on, and a bought rod end won't fit over the crank's ball. If one slips off, the robot falls. Use bolted M6 joints.
  - *Battery:* it has no cradle or straps, so a fall could crush it and start a fire. Add a metal cradle, two straps and a metal plate in front. Charge it out of the robot.
  - *Wiring:* there's one 60 A fuse for everything, no wire sizes and no pre-charge circuit. A thin wire could burn before the fuse blows, or the contactor could weld shut so the stop button does nothing.
  - *Hoist:* the chest cover won't close over the lifting eyes, and a single strap would press on the head. Use a spreader bar 180 mm or wider, and do the walking tests before fitting the top chest cover.
- **Joints can crush fingers.** Keep hands away from the hips, knees, ankles, waist, elbows and fingers whenever the battery is in.
- **The hands can hit the thighs** when the arm hangs: with the leg swung out past about 20 degrees, or the wrist bent past about 25. The code has no check for this.
- **Strength margins are computer estimates.** They leave out screws, repeated loads and impacts. In the [strength results](freecad/results/strength.txt), the hip bracket on its own only just reaches its yield limit if all three hip motors hit peak together in a hard one-leg landing. With its back plate and the motor's rear pin working, it has a margin of about 5, but that pin and the plate's screws haven't been checked. Never load a leg without the back plate.
- **The pelvis guard needs a small fix before printing.** The pelvis cuts up to 0.93 mm into both halves. A 121 mm round relief inside the guard clears it.

## Making the parts

The full list is in [bom.csv](bom.csv). "Check" means the design doesn't say, so find out before you order.

- **Buy:** motors, actuators, battery, electronics, sensors, screws, pins and rod ends.
- **Print yourself:** covers, tray and finger links in PETG; soles, toes and fingertips in TPU 95A. You need a 256 mm printer: the longest part is 248 mm.
- **Print service:** palms, wrist yokes, neck and head frame in PA12, laser-sintered.
- **Machine shop:** 49 aluminium parts in 7075-T6 and 2 steel ankle blocks. The four calf push rods are cut from 7 mm stainless rod and threaded M6.
- **Form:** the visor, from 3 mm smoked polycarbonate heated over a printed mould.

There are no ready-made print or STEP files here yet. The files in `model/mesh/` are simplified for display, so don't print them.

Notes for the shop:
- Tapped holes are drawn at drill size. List them on the order: M3, M4, M5, M6 and M8.
- Ream the 3 mm and 4 mm dowel holes to suit the pins.
- Tap the shin spacer ends M5, about 14 mm deep, and the ankle block holes M8, 13 mm deep.
- The motor rings and spacers can be turned.

Make one ankle and one hand first, and test them before you order the rest.

## Licence

Code is [MIT](../LICENSE). Hardware is [CERN-OHL-P-2.0](../LICENSE-HARDWARE.txt), as in the [main page](../README.md). MuJoCo and the bought parts have their own terms.

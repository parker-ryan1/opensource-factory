# Print farm unloader

A tray rides up and down in front of two stacked 3D printers. A jaw grips the front tab of a flexible print sheet and pulls it onto the tray. The rack below holds four clean sheets and two finished ones.

![Print farm unloader](images/machine.png)

**CAD model only.** No control code, wiring, parts list or strength sums, and nothing has been printed or built.

Drawn for 257 mm sheets and printers with an open front. The printers in the model are plain boxes, so measure yours first.

## Files
- Print files: `stl/` (17 files, each already laid on its best face). STEP files, with the whole machine in one: `step/`.
- Model: `cad/model.sc` (SolidCraft), made by `cad/build.py`. Rebuild and check: `sh common/cad/build.sh unloader`

## Checked
- 75 parts in 4 positions: 0 clashes.
- Every part reaches the frame, so nothing hangs in mid-air (except the idlers below).
- Every print file is a closed shape that fits a 256 mm printer. Some need supports.

## Before you build
- Pulling a sheet off a magnetic bed takes real force, and I have not worked it out. Try it by hand with a spring scale before you buy motors.
- It cannot open a printer door.
- The worm gear is meant to hold the tray up with the power off. Test that before you reach under it.
- The bolts that hold the belt idlers are not drawn.
- Have someone qualified check it before people work near it.

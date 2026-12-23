# Screwdriving robot

A three-axis bench machine. The table moves front to back; the head moves sideways and up and down, and drives M3 screws. The driver floats on two pins so it can press evenly.

![Screwdriving robot](images/machine.png)

**CAD model only.** No control code, wiring, parts list or strength sums, and nothing has been printed or built.

The table is a drilled plate, so you can bolt on a holder for your own part. The tray lets screws hang by their heads.

## Files
- Print files: `stl/` (15 files, each already laid on its best face). STEP files, with the whole machine in one: `step/`.
- Model: `cad/model.sc` (SolidCraft), made by `cad/build.py`. Rebuild and check: `sh common/cad/build.sh driver`

## Checked
- 61 parts in 6 positions: 0 clashes.
- Every part reaches the frame, so nothing hangs in mid-air (except the idlers below).
- Every print file is a closed shape that fits a 256 mm printer. Some need supports.

## Before you build
- The nozzle holds a screw with suction. The pump and hose are not drawn.
- It needs a driver with a torque limit, or it will strip printed parts.
- Keep fingers out: add a guard and an E-stop.
- The bolts that hold the belt idlers are not drawn.
- Have someone qualified check it before people work near it.

# Counting and bagging machine

A slotted disc carries small parts from a hopper, one per slot, past a light gate and down a funnel into a bag. A heated bar closes across the bag to seal it.

![Counting and bagging machine](images/machine.png)

**CAD model only.** No control code, wiring, parts list or strength sums, and nothing has been printed or built.

The slots are 15 mm across. For other parts, change the slot size in `cad/build.py`.

## Files
- Print files: `stl/` (14 files, each already laid on its best face). STEP files, with the whole machine in one: `step/`.
- Model: `cad/model.sc` (SolidCraft), made by `cad/build.py`. Rebuild and check: `sh common/cad/build.sh bagger`

## Checked
- 40 parts in 2 positions: 0 clashes.
- Every part reaches the frame, so nothing hangs in mid-air.
- Every print file is a closed shape that fits a 256 mm printer. Some need supports.

## Before you build
- **The sealing bar gets hot.** Printed parts near it (G08, G09) need a heat-proof layer behind the bar, which is not drawn.
- The arm that joins the sealing servo to the bar is not drawn.
- You hang and remove bags by hand. The label printer is not included.
- Parts could jam or double up in a slot. Only a real trial will show that.
- Have someone qualified check it before people work near it.

# Box packing cell

A plunger pushes a flat, creased cardboard blank through a frame so its walls fold up. A slide moves the box under the filling point, a curved plough folds the lid over, and a roller presses the tape or label down.

![Box packing cell](images/machine.png)

**CAD model only.** No control code, wiring, parts list or strength sums, and nothing has been printed or built.

Drawn for one box size: 160 x 120 x 60 mm.

## Files
- Print files: `stl/` (15 files, each already laid on its best face). STEP files, with the whole machine in one: `step/`.
- Model: `cad/model.sc` (SolidCraft), made by `cad/build.py`. Rebuild and check: `sh common/cad/build.sh packer`

## Checked
- 92 parts in 4 positions: 0 clashes.
- Every part reaches the frame, so nothing hangs in mid-air.
- Every print file is a closed shape that fits a 256 mm printer. Some need supports.

## Before you build
- **This is the least finished design here.** Folding cardboard is hard to predict, so make one forming frame and try it by hand first.
- The tape and label dispenser, slide motor and belt are not drawn.
- Someone has to load blanks one at a time.
- Have someone qualified check it before people work near it.

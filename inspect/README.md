# Inspection station

Weighs a part on a load cell, photographs it from above and from the side over a glowing plate, then a servo arm sweeps it into the good or reject bin.

![Inspection station](images/machine.png)

**CAD model only.** No control code, wiring, parts list or strength sums, and nothing has been printed or built.

The cameras and load cell are drawn at common hobby sizes. Check yours against the model.

## Files
- Print files: `stl/` (16 files, each already laid on its best face). STEP files, with the whole machine in one: `step/`.
- Model: `cad/model.sc` (SolidCraft), made by `cad/build.py`. Rebuild and check: `sh common/cad/build.sh inspect`

## Checked
- 34 parts in 1 position: 0 clashes.
- Every part reaches the frame, so nothing hangs in mid-air.
- Every print file is a closed shape that fits a 256 mm printer. Some need supports.

## Before you build
- There is no inspection software yet. The [sorting cell](../sorter/README.md) camera AI is a starting point.
- The sweeper's full swing was not collision-checked, only its parked position.
- Have someone qualified check it before people work near it.

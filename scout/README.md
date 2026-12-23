# Stock-counting robot

A camera mast that the [shelf robot](../cart/README.md) picks up and carries like a shelf. Eight cameras look out to both sides at four heights, with light bars between them, to read bin labels.

![Stock-counting robot](images/machine.png)

**CAD model only.** No control code, wiring, parts list or strength sums, and nothing has been printed or built.

C15 (lifting pad) and C16 (feet) are the shelf robot's own parts, in `cart/stl`.

## Files
- Print files: `stl/` (8 files, each already laid on its best face). STEP files, with the whole machine in one: `step/`.
- Model: `cad/model.sc` (SolidCraft), made by `cad/build.py`. Rebuild and check: `sh common/cad/build.sh scout`

## Checked
- 64 parts in 1 position: 0 clashes.
- Every part reaches the frame, so nothing hangs in mid-air.
- Every print file is a closed shape that fits a 256 mm printer. Some need supports.

## Before you build
- It is 1.5 m tall on a 48 cm base. Tipping has not been worked out: drive slowly and test it with a hand on the mast.
- There is no label-reading software yet.
- Have someone qualified check it before people work near it.

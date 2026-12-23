# Mini storage tower

Holds 30 bins (120 x 104 x 50 mm) in 6 levels of 5. It is the [bin lift](../binlift/README.md) made 244 mm wider, with a rack in place of the parked shelf. The hook pulls a bin onto the tray, then the tray carries it to another place.

![Mini storage tower](images/machine.png)

**CAD model only.** No control code, wiring, parts list or strength sums, and nothing has been printed or built.

All the bin lift's printed parts (L01 to L13, in `binlift/stl`) are used unchanged. The number after `x` in a file name is how many to print.

## Files
- Print files: `stl/` (3 files, each already laid on its best face). STEP files, with the whole machine in one: `step/`.
- Model: `cad/model.sc` (SolidCraft), made by `cad/build.py`. Rebuild and check: `sh common/cad/build.sh tower`

## Checked
- 132 parts in 6 positions: 0 clashes.
- Every part reaches the frame, so nothing hangs in mid-air (except the idlers below).
- Every print file is a closed shape that fits a 256 mm printer. Some need supports.

## Before you build
- The bin lift's control code has not been adapted to this rack, and it has not been simulated.
- Bolt it to the floor. A full rack is heavy and tall.
- The rack's front uprights and the lift frame share the floor bars, so square them together.
- The bolts that hold the belt idlers are not drawn.
- Have someone qualified check it before people work near it.

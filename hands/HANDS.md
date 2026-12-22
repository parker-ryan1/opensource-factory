# Robot hands

One quick-change coupling and nine hand types. Model: [hands.sc](cad/hands.sc); prints in `stl/`, CAD in `step/`.

| Hand | For | Built from |
|---|---|---|
| 1 Motor | motor, 33.5 mm hollow jaws | jaw module + H11 |
| 2 Tube | 16 mm carbon arms, V jaws | jaw module + H12 |
| 3 Battery | 66 mm pack, wide padded jaws | jaw module + H13 |
| 4 Soft | printed shells and pods, flexible TPU fins | jaw module + H14 |
| 5 Electronics | flight stack, GPS, receiver; slim tips, add ESD tape | jaw module + H15 |
| 6 Connector | squeezes two connector halves together, so the arm carries no push force | jaw module + H16 |
| 7 Vacuum | upper shell and flat parts, two 20 mm cups | H20 |
| 8 Screwdriver | M3 screws, 37 mm gearmotor and sprung bit | H30 |
| 9 Camera | photos and barcodes | H40, H41 |

**Jaw module** (H01-H05): one 20 kg servo turns a 20-tooth pinion between two racks, each on its own MGN9 rail. Opening 0-50 mm (48-98 mm with the battery fingers). Both fingers and both racks are the same part printed twice.

The three simulated cells need 11 hands: R1 motor, soft, screwdriver; R2 soft, electronics, screwdriver, tube; R3 vacuum, screwdriver, camera; plus one shared module for the battery and connector fingers.

**Coupling:** H00 stays on the robot, H01 is on every hand. Two 6 mm dowels locate it, four 10 mm magnets hold it, and it slides into a docking fork (H50) to swap. Electrical contacts and one air line pass through.

## Before use
- **The AR4 flange pattern is not confirmed.** H00 is drawn with 4 x M4 on a 30 mm circle. I could not find the AR4's pattern, so measure it and change H00 or make a small adapter plate.
- Pull each hand off with a scale: it should take at least 80 N. If not, use stronger magnets. Never carry a battery on a hand that fails this.
- Limit servo travel and current so the jaws grip at about 15-20 N. The servo can crush a battery cell at full torque.
- Start the screwdriver at 0.5 Nm and set it on scrap prints.
- Overlap check: every finger set was clear at closed and fully open. No physical hand has been made.

# 7-inch camera quad frame in FreeCAD

A plain four-motor frame for filming and inspection. It carries its own FPV camera, and a small computer and camera for the [AI pilot](../pilot/README.md). Every part is rebuilt from one table of sizes, so you can change a size and run it again. It has only been checked on a computer: nothing has been printed or flown.

![The quad](pictures/quad.png)
![Parts apart](pictures/parts_apart.png)
![Printed parts, as they sit on the printer](pictures/printed_parts.png)

## Run it
Use the Python that comes with FreeCAD (on Windows, in the `bin` folder of the FreeCAD install):

```
python.exe quad/freecad/build_quad.py          rebuilds quad.FCStd, step/ and stl/
python.exe quad/freecad/test_quad.py           all checks, 5 to 15 minutes
python.exe quad/freecad/test_quad.py --quick   without the strength sums
python.exe quad/freecad/pictures.py            the pictures
```

Sizes are in the table `S` at the top of `build_quad.py`. The `Sizes` sheet inside `quad.FCStd` is a copy to read; changing it there does nothing.

## Results
Last run: 17 checks, 0 failed. Full text in `results/checks.json`.

| Check | Result |
|---|---|
| Printed parts | 7 designs, 10 pieces, each one closed solid |
| Overlaps | none in 406 pairs of parts |
| Screws | all 50 screw lines clear; a driver reaches every motor screw |
| Propellers | nearest part is 13.9 mm away (the AI camera's holder) |
| Plastic round the insert holes | 2.0 mm at the thinnest (aim 1.6) |
| Arm tube grip | 32 mm in the body, 31 mm in the pod, plus a screw at each end |
| Battery and strap | both fit; 9.5 mm to the nearest other part |
| Take-off weight | 1236 g, worked out with a 450 g battery |
| Balance | within 0.8 mm of the middle, 20 mm above the arms |
| Lift | 2.5 times the weight (calculated, not measured) |
| Motor pod at full motor thrust | 3.4 of about 40 MPa, 11.7 times margin |
| Motor pod, hard landing on one leg (60 N up, 20 N sideways) | 11.9 of about 40 MPa, 3.4 times margin |
| Arm root at full motor thrust | 4.4 of about 25 MPa, 5.6 times margin |

Stress limits are estimates for printed plastic pulled apart between layers, not test results. The sums treat plastic as solid (your print has infill), the tube as firmly gripped, and the two shells as one piece. Peaks right on the held or pushed surfaces are left out. A crash is not covered.

Hand sums agree with the size of the answers. Pod plate: 23 N x 17 mm on a 35 x 5 mm plate gives 2.7 MPa (computer: 3.4 at the worst spot). Leg: 20 N x 35 mm on the 7 mm thick leg at the nut slot gives about 5 MPa before the corner effect (computer: 11.9). Arm root: about 110 N pull on each of the two outer shell screws at full motor thrust, a load that M3 inserts in PETG normally hold; test one.

## Simulated flight
An older flight simulation was run again before the AI pilot's computer and camera were added, at 1200 g. Each case flies 64 slightly different copies. It is **not in this folder**, it is a simplified model, and it does not include vibration, frame bending or the balance point being 22 mm above the arms.

| Case (simulated) | Crashes | Result |
|---|---|---|
| Hover, 6 m/s wind and gusts | 0 of 64 | within 1.4 m 95% of the time, 1.9 m at worst |
| Hover, 10 m/s wind, 8 m/s gust | 0 of 64 | within 1.4 m 95% of the time, 2.0 m at worst |
| Square route, then land | 0 of 64 | landed within 1.7 m of the start |
| Radio lost: come back and land | 0 of 64 | landed within 2.0 m of the start |
| GPS lost: come down level, 3 m/s wind | 0 of 64 | touched down at 0.5 m/s or less, but drifted up to 22 m |

## What changed from the first design (`quad/step`, `quad/stl`)
- **Lower shell, camera screw bosses.** In the old file these two were loose pieces, 0.5 mm away from the front wall. They now run into the wall and stand on the floor, so they also print without support.
- **Motor pod, arm lock screw.** The old pod had a hole for a heat-set insert at the bottom of the tube socket, where a soldering iron cannot reach, with 1.5 mm of plastic beside it. It now has a slot through the leg for a normal M3 nut.
- **Upper shell and GPS mast:** same shape as before.
- **Computer tray and AI camera holder:** new. The lower shell has 4 holes for the tray, and the camera mount has 2 for the holder.

## Printing
All parts fit a 256 mm printer; the largest is 130 x 117 x 20 mm. The STL files are already turned the right way up.

| Part | How many | Plastic | Support |
|---|---|---|---|
| Lower shell | 1 | PETG-CF, 4 walls, 25% infill | none |
| Upper shell | 1 | PETG-CF, same | none; prints deck down. The screw holes have a small step 7 mm up that may need cleaning with a drill |
| Motor pod | 4 | dried nylon-CF, 5 walls, 50% infill (not PETG, motors get hot) | **yes**: inside the tube socket and under its sides |
| Computer tray | 1 | **plain PETG** (carbon-filled plastic blocks Wi-Fi) | under the four screw ears |
| AI camera holder | 1 | PETG | under the camera plate, which leans forward |
| Camera mount | 1 | PETG-CF | none; the top is a 23 mm bridge |
| GPS mast | 1 | PETG-CF | **yes**: under the top plate |

## Putting it together
- Heat-set M3 inserts (4.0 mm holes): 18 in the lower shell (8 beside the arms, 4 under them, 4 for the boards, 2 for the camera mount) and 2 in the upper shell. The pods use 4 plain M3 nuts.
- Motor screws: the plate is 5 mm thick, so an M3x8 goes 3 mm into the motor. **A screw that is too long touches the windings and ruins the motor.** Measure the thread depth first; do not use M3x10 unless the motor has more than 5 mm.
- Other screws: 8 M3x16 beside the arms, 4 M3x25 through the arms, 4 M3x25 with nuts in the pods, 2 M3x8 camera mount, 2 M3x10 GPS mast.
- Thread the battery strap (20 mm wide) through the deck before closing the shells.
- Screw the AI camera's holder to the shelf (2 M2x6 countersunk, from below) before you fit the FPV camera under it.
- Computer tray: 4 M3x10 down through the floor into nuts under its ears. Fit these before the speed controller goes in. It hangs 10 mm above the ground, so land on flat, short grass or a mat.
- The FPV camera has a clear view about 70 degrees wide. A wider lens will see the propellers.

## What only a real build can settle
1. **Measure these before printing a batch:** motor hole spacing (drawn 19 x 19 mm), motor diameter (33.5 mm), battery (75 x 66 x 45 mm) and both cameras. They are assumed sizes. Print one pod and try a motor in it.
2. Real weight and balance. The balance point should be within 5 mm of the middle.
3. How well your printer bonds layers, and whether tube and insert holes come out the right size.
4. Vibration, motor heat and real flight time.
5. **First power with the propellers off**, through a current limiter. Check motor order and direction before fitting them.
6. Check the rules where you live before flying: registration, Remote ID and local flying limits. In the US a drone of this weight normally needs both.

# Stock-counting robot

A camera mast that the [shelf robot](../cart/README.md) picks up and carries like a shelf. It reads the label on each bin and reports what does not match the [factory controller](../control/README.md)'s list.

C15 (lifting pad) and C16 (feet) are the shelf robot's own parts, in `cart/stl`.

![Stock-counting robot](images/machine.png)

**Designed and simulated only.** Nothing has been printed, wired or run on real hardware.

## Before you build
- **It tips easily.** About 24 N sideways at the top tips it while driving, and about 20 N when parked. That is a light push. Keep people away and never run it without the ballast.
- It needs free floor beside a shelf. In the tests one side in eight could not be reached, and it said so.
- It reads labels, not quantities. It cannot see how full a bin is.
- The pictures were drawn, not photographed. Test with your own cameras and lighting.
- Have someone qualified check it before people work near it.

## Results
- Simulation, on drawn pictures and the shelf robot's real drive code: [simulation.txt](results/simulation.txt)
  - labels, normal: 288 of 288 read, 0 read wrongly
  - labels, 2 times the blur and noise: 288 of 288 read, 0 read wrongly
  - labels, 3 times the blur and noise: 287 of 288 read, 0 read wrongly
  - 8 counts: 56 shelf sides photographed, 282 of 282 bins found in the right place, 0 wrong, 25 of 25 planted mistakes reported, robot touched something 0 times
- Strength, motor and tipping sums all pass: [sizing.txt](results/sizing.txt). Lines marked ASSUMED need measuring.
- CAD: 66 parts, no clashes: [clash.txt](results/clash.txt). Print files are closed shapes that fit a 256 mm printer; some need supports.

## Build
Parts: [bom.csv](bom.csv), with cut lengths taken from the model. Belts are estimates, so measure first.
1. Build the base like a shelf: feet, legs, lifting pad (C15), deck.
2. Bolt both ballast plates to the deck, then fit the mast (S01) and corner brackets (S02).
3. Fit battery, electronics box, light bars and the lowest pair of cameras.
4. Print labels at 300 dpi, 100 percent size. Stick each in the middle of its bin's front.

## Wiring
The mast has its own battery: battery, fuse, switch, then the light bars and the 5 V converter for the Pi. Cameras plug into the Pi by USB: first camera left, second right. The Pi talks to the shelf robot by USB.

## First start
1. Take one photo by hand from the next square and run `labels.py read` on it.
2. Put the mast on the robot with `FETCH`, then drive it slowly in an empty aisle.

## Run
```
python scout/labels.py make 1 30
python scout/labels.py read photo.jpg
python scout/scan.py folder_of_pictures
python scout/scan.py drive COM5
```

Test again: `python scout/sim.py`, `python scout/calc/sizing.py`, `sh common/cad/build.sh scout`. Hardware licence CERN-OHL-P, code MIT, as in the [main page](../README.md).

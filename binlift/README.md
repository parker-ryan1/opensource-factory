# Bin lift station

Slides 120 x 104 x 50 mm bins off a parked shelf, lifts them to bench height for the robot arm, and puts them back. Fits the [shelf robot](../cart/README.md) and the arm's bench.

![Bin lift](images/machine.png)

**Tested in simulation only. Nothing has been printed, wired or run.**

## How it works
1. The shelf robot parks a shelf with its middle 16 mm further from the station than the zero mark (`PARK` in `layout.py`). The lift touches its front edge at two points to measure how it stands.
2. The tray goes to the bin's height. A touch head finds the bin, so small parking errors don't matter.
3. A hook drops over the bin's wall and pulls it onto the tray.
4. The tray rises to the bench and pushes the bin off. The hook then lifts clear.

It reaches the row of three bins nearest to it on each level. Turn the shelf round for the other row.

## Results
40 shelves parked up to 3.2 degrees and 4.5 mm out, 240 bin moves: no collisions, no dropped bins, 46 s each. Bins land within 4.5 mm. The CAD has no clashes at rest or at the ends of travel. Full output: [results](results/simulation.txt).

| Fault tried | What happened |
|---|---|
| E-stop, guard opened, screw jammed | stopped at once and stayed still |
| No shelf, bin slipped off, told to hold two bins | refused or stopped, with the reason |
| Empty place | reported as empty |

## Before you build
- **Bolt the feet down.** The sums show it tips if someone pulls hard near the top.
- **Guard it.** The screws, belts and tray can crush fingers. The door switch stops motion but isn't a certified safety part.
- **Lead screws must be 2 mm lead**, so the load stays up with the power off.
- **Load limit:** 2 kg a bin, from sums, not a test. Load-test the printed tray and hook before use.
- **Leave 18 mm between bins**: put them at 122 mm spacing on the shelf and bench.
- Have someone qualified check it before people work near it.

## Build
1. Bolt the uprights, crossbars and feet together; check it's square. Fit the lift rails.
2. Fit side plates (L01) to the rail blocks, then the beam between them.
3. Fit bearings, brackets (L02, L03), screws and nuts. Turn both screws by hand until the beam is level, then fit the belt.
4. Fit the sideways rail, carriage tray (L05), belt brackets (L11, L12) and belt grip (L13).
5. Fit the reach block to the tray, slide the rail in, screw on the racks (L06), then the motor plate (L08) and gear (L07).
6. Fit the touch head (L09) and hook (L10). The hook must turn freely by hand, but not flop.
7. Wire it by the [shared rules](../common/README.md). Pins are in [machine.h](firmware/machine.h).

## First start
1. Motors off: press each switch by hand and watch `STATUS` change.
2. Press the E-stop: motor power must go off with the ESP32 unplugged.
3. `HOME` with a hand on the E-stop. Reach homes first, so the hook is out of the shelf.
4. Try one empty bin, then a full one.

## Run and test
```
python binlift/lift.py COM6 home
python binlift/lift.py COM6 take 1 0
python binlift/lift.py COM6 put bench 1
python binlift/sim.py 40
python binlift/calc/sizing.py
python common/cad/clash.py binlift
```
Parts list: [bom.csv](bom.csv). Hardware licence CERN-OHL-P, code MIT, as in the [main page](../README.md).

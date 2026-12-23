# Print farm unloader

A tray rides up and down in front of two stacked 3D printers. A jaw grips the front tab of a flexible print sheet and pulls it onto the tray. The rack below holds four clean sheets and two finished ones.

Drawn for 257 mm sheets and printers with an open front. The printers in the model are plain boxes, so measure yours first.

![Print farm unloader](images/machine.png)

**Designed and simulated only.** Nothing has been printed, wired or run on real hardware.

## Before you build
- The printer must signal finished **and cooled down**, with its bed forward and head clear. That wiring depends on your printer.
- It cannot open a printer door, and it does not start the next print.
- Prints up to about 160 mm tall fit the lower finished slot and 130 mm the upper.
- Have someone qualified check it before people work near it.

## Results
- Simulation, running the real control code against a pretend machine: [simulation.txt](results/simulation.txt)
  - 96 sheets swapped, 4.2 minutes each, slowest 5.9
  - 12 fault and safety checks pass
- Strength, motor and tipping sums all pass: [sizing.txt](results/sizing.txt). Lines marked ASSUMED need measuring.
- CAD: 77 parts in 6 positions, no clashes: [clash.txt](results/clash.txt). Print files are closed shapes that fit a 256 mm printer; some need supports.

## Build
Parts: [bom.csv](bom.csv), with cut lengths taken from the model. Belts are estimates, so measure first.
1. Bolt the printer stand and posts together, join them, and **bolt both to the floor**.
2. Fit the lift rails, worm box, shaft, pulleys, idlers and belts. Tighten both belts evenly with U03 until the tray is level.
3. Fit the tray frame, jaw rails, bridge, jaws (U08, U09), servo and link rod. The jaw must open and close by hand first.
4. Fit the rack combs (U12) and slide in the sheets.

## Wiring
| Signal | ESP32 pin |
|---|---|
| X motor step, direction | 25, 26 |
| Z motor step, direction | 4, 13 |
| X home switch | 32 |
| Z home switch | 15 |
| motor power present (through a divider to 3.3 V) | 36 |
| guard door switch | 16 |
| sheet on the tray | 18 |
| printer 0 finished and cool | 19 |
| printer 1 finished and cool | 23 |
| busy light | 5 |
| jaw servo | 33 |

Motor and servo power goes through the E-stop relay. Shared wiring rules are in [common](../common/README.md).

## First start
1. Motors off: press each switch by hand and watch `STATUS` change.
2. Press the E-stop: motor power must go off with the ESP32 unplugged.
3. Home it with a hand on the E-stop.
4. With the power off, hang 5 kg on the tray. The worm must hold it for an hour.
5. **Pull a sheet off your printer with a spring scale.** The limit is 90 N; I assumed 40 N.
6. Run `swap 0` with no print on the sheet, one hand on the E-stop.

## Run
```
python unloader/unloader.py COM6 home
python unloader/unloader.py COM6 swap 0
python unloader/unloader.py COM6 refill
python unloader/unloader.py COM6 run
```

Test again: `python unloader/sim.py`, `python unloader/calc/sizing.py`, `sh common/cad/build.sh unloader`. Hardware licence CERN-OHL-P, code MIT, as in the [main page](../README.md).

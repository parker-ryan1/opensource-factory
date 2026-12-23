# Mini storage tower

Holds 30 bins (120 x 104 x 50 mm) in 6 levels of 5. It is the [bin lift](../binlift/README.md) made 244 mm wider, with a rack in place of the parked shelf. The hook pulls a bin onto the tray, then the tray carries it to another place.

![Mini storage tower](images/machine.png)

**Designed and simulated only.** Nothing has been printed, wired or run on real hardware.

## Before you build
- **Bolt it down.** Empty and unbolted, a 100 N pull at 800 mm tips it.
- It keeps its own list in `stock.json`. The factory controller does not use it yet.
- Load every level with real weights and check the sag before use.
- Have someone qualified check it before people work near it.

## Results
- Simulation, running the real control code against a pretend machine: [simulation.txt](results/simulation.txt)
  - 320 bins stored or fetched, 21 s each, slowest 37 s, worst placing error 1.5 mm, tightest gap: rack 22.0 mm, other bins 12.6 mm
  - 12 fault and safety checks pass
- Strength, motor and tipping sums all pass: [sizing.txt](results/sizing.txt). Lines marked ASSUMED need measuring.
- CAD: 132 parts in 6 positions, no clashes: [clash.txt](results/clash.txt). Print files are closed shapes that fit a 256 mm printer; some need supports.

## Build
Parts: [bom.csv](bom.csv), with cut lengths taken from the model. Belts are estimates, so measure first.
1. Build the bin lift frame from its [guide](../binlift/README.md#build), with the longer crossbars and beam in the parts list.
2. Bolt the rack uprights, crossbars and floor bars on, square them with the lift frame, then fit brackets (T02), boards and dividers (T01).
3. Fit floor plates (T03) and **bolt the machine to the floor before loading any bins.**

## Wiring
| Signal | ESP32 pin |
|---|---|
| X motor step, direction | 25, 26 |
| Y motor step, direction | 27, 14 |
| Z motor step, direction | 4, 13 |
| X home switch | 32 |
| Y home switch | 33 |
| Z home switch | 15 |
| motor power present (through a divider to 3.3 V) | 36 |
| guard door switch | 16 |
| touch switch on the head | 17 |
| bin on the tray | 18 |
| busy light | 5 |

Motor power goes through the E-stop relay. Shared wiring rules are in [common](../common/README.md).

## First start
1. Motors off: press each switch by hand and watch `STATUS` change.
2. Press the E-stop: motor power must go off with the ESP32 unplugged.
3. Home it with a hand on the E-stop.
4. `home`, then store one empty bin at the hatch (level 1, middle column) and fetch it back.
5. Check the hook against all six levels with empty bins before using full ones.

## Run
```
python tower/tower.py COM6 home
python tower/tower.py COM6 store "M3 screws"
python tower/tower.py COM6 fetch "M3 screws"
python tower/tower.py COM6 done
python tower/tower.py COM6 list
```

Test again: `python tower/sim.py`, `python tower/calc/sizing.py`, `sh common/cad/build.sh tower`. Hardware licence CERN-OHL-P, code MIT, as in the [main page](../README.md).

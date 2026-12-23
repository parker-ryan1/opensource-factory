# Counting and bagging machine

A slotted disc carries small parts from a hopper, one per slot, past a light gate and down a funnel into a bag. A heated bar closes across the bag to seal it.

The slots are 15 mm across. For other parts, change the slot size in `cad/build.py`.

![Counting and bagging machine](images/machine.png)

**Designed and simulated only.** Nothing has been printed, wired or run on real hardware.

## Before you build
- **The bar is hot enough to burn, and stays hot after the E-stop.** Fit a warning label.
- Real parts may jam or double up in a slot. Only a trial with your parts will show that.
- If two parts fall together it counts both and says the bag has one too many.
- You hang and take away bags by hand. There is no label printer.
- Have someone qualified check it before people work near it.

## Results
- Simulation, running the real control code against a pretend machine: [simulation.txt](results/simulation.txt)
  - 96 bags, every count right, 1 had one part too many and said so, about 51 parts a minute with sealing
  - 9 fault and safety checks pass
- Strength, motor and tipping sums all pass: [sizing.txt](results/sizing.txt). Lines marked ASSUMED need measuring.
- CAD: 47 parts in 2 positions, no clashes: [clash.txt](results/clash.txt). Print files are closed shapes that fit a 256 mm printer; some need supports.

## Build
Parts: [bom.csv](bom.csv), with cut lengths taken from the model. Belts are estimates, so measure first.
1. Bolt the frame together. Fit the disc plate (G01), motor, disc (G02) and guard ring.
2. Print G08, G09 and G10 in **ABS or ASA**, not PLA or PETG.
3. Fit the sealing bar on its ceramic spacers, with the thermal fuse in series with the heater.
4. Fit servo, crank and link (G15). Turn it through its whole stroke by hand.

## Wiring
| Signal | ESP32 pin |
|---|---|
| A motor step, direction | 25, 26 |
| motor power present (through a divider to 3.3 V) | 36 |
| guard door switch | 16 |
| light gate that counts parts | 17 |
| slot eye sees a notch | 18 |
| bag is hung | 19 |
| thermostat says hot | 33 |
| light | 5 |
| seal servo | 27 |

Motor and servo power goes through the E-stop relay. Shared wiring rules are in [common](../common/README.md).

Heater circuit: 24 V from the E-stop relay, thermal fuse, thermostat relay, heater. **The heater does not go through the ESP32**, so a program fault cannot overheat it.

## First start
1. Motors off: press each switch by hand and watch `STATUS` change.
2. Press the E-stop: motor power must go off with the ESP32 unplugged.
3. Home it with a hand on the E-stop.
4. Heat the bar with the guard on. It should settle near 130 C in about a minute. Switch off, let it cool fully, then check G09 has not softened or bent.
5. Count 20 parts into a bag ten times and check each by hand.
6. Then seal. Too hot melts through the bag; too cold peels open.

## Run
```
python bagger/bagger.py COM6 20 5
```

Test again: `python bagger/sim.py`, `python bagger/calc/sizing.py`, `sh common/cad/build.sh bagger`. Hardware licence CERN-OHL-P, code MIT, as in the [main page](../README.md).

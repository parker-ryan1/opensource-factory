# Factory controller

Keeps the stock list and runs the [shelf robot](../cart/README.md) and [bin lift station](../binlift/README.md) together. When a bin on the bench runs low, it brings a full one and puts the old one away.

**Tested in simulation only, never with real machines.**

## Try it now
```
python control/run.py --demo
```
Open http://127.0.0.1:8300 and press **Start**. This drives a pretend workshop at 20 times normal speed. It needs [zig](https://ziglang.org) or g++ to compile the machines' code.

## What it does
1. Picks the bench bin that most needs a refill, and the oldest full bin in stock.
2. The robot fetches the shelf and parks it at the lift, turned so the right side faces it.
3. The lift feels how the shelf stands, takes the old bin off the bench, and puts the full one on.
4. The robot takes the shelf home.

## Results
`python control/sim.py` runs the robot's and lift's real control code in eight pretend workshops, two hours each. Afterwards it checks that every bin really is where the list says. The latest run is in [results/simulation.txt](results/simulation.txt).

Fifteen fault checks also pass: E-stops, a machine that stops answering, Stop and Pause, a person in the way, a bin someone took, a wrong stock list, and a power cut in the middle of a job.

Testing found and fixed four faults: the robot didn't track which way shelves face, shelves were parked up to 3.9 degrees twisted, bins drifted out of place, and old messages were mistaken for new ones.

## Set up for real
1. Get the robot and the lift working by themselves first.
2. `pip install pyserial`, then `python control/run.py --robot COM5 --lift COM6`.
3. Tell it what you have. Use the page for counts; the first list is easiest from Python (see `Shop.__init__` in [sim.py](sim.py)).
4. Shelf places are written `S2/A/1/0`: shelf 2, side A, level 1, column 0. Side A faces +x when the shelf is first set down. Columns count from the left as the lift sees them.
5. The robot's `SHELF` list must match. The controller won't start if they disagree.

## Good to know
- **The Stop button is not an emergency stop.** Use the red buttons on the machines.
- After any fault it stops and waits. Put things right, correct the list, then press Start. It never guesses.
- The page answers only on this computer and has no password. Don't expose it to a network.
- Keep one free place on each side of every shelf, for the old bin.
- **Keep one of the three bench places free if you can** (on the page, give that place no item). The full bin then arrives before the old one leaves, so the bench is never without. It also learns how fast each part is used and refills early. In 8 simulated hours nothing ran out.
- With all three places in use, the old bin has to leave first, so that part is away for a minute or two in each swap. In 8 simulated hours someone reached for a missing bin 20 times.
- A swap takes about four minutes. The refill level you set is the lowest it will ever use.
- It handles one robot, one lift and three bench places.

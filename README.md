# Open source factory

Designs, code and simulations for small-shop automation: a robot arm, a sorting cell with a camera AI, a robot that carries shelves, swappable robot hands and a small-factory simulation.

![Sorting cell with the robot arm](sorter/images/cell.png)

**Status: simulation or CAD only.** Nothing here has been built or run on real hardware. Have someone qualified check the arm before you use it.

## What's inside

| Project | What it is | Start here |
|---|---|---|
| Robot arm | 5-DOF arm: CAD, print files, wiring, parts list, firmware | [Spec](docs/01_spec.md), [assembly](docs/04_assembly.md), [risks](docs/05_risks.md) |
| Sorting cell | Conveyor, camera AI and control program that work with the arm | [Guide](sorter/README.md) |
| Shelf robot | Low mobile robot that lifts a shelf and carries it around a floor grid, controlled from a phone. Has a [browser simulator](cart/drive.html) | [Guide](cart/README.md) |
| Bin lift station | Takes bins off a parked shelf and lifts them to the arm's bench | [Guide](binlift/README.md) |
| Factory controller | Keeps the stock list and runs the shelf robot and bin lift | [Guide](control/README.md) |
| Mini storage tower | Stores and fetches 30 bins. Code, simulation, wiring and parts list | [Guide](tower/README.md) |
| Print farm unloader | Swaps finished print sheets for clean ones in two stacked printers. Code, simulation, wiring and parts list | [Guide](unloader/README.md) |
| Stock-counting robot | A camera mast for the [shelf robot](cart/README.md) that reads bin labels and reports what is missing or misplaced. Code, simulation, wiring and parts list | [Guide](scout/README.md) |
| Screwdriving robot | Drives M3 screws into parts on a moving table, and reports crossed or stripped threads. Code, simulation, wiring and parts list | [Guide](driver/README.md) |
| Inspection station | Weighs and photographs a part, then sweeps it into the good or reject bin. Code, simulation, wiring and parts list | [Guide](inspect/README.md) |
| Counting and bagging machine | Counts small parts into a bag and seals it. Code, simulation, wiring and parts list | [Guide](bagger/README.md) |
| Box packing cell | Folds a small box, moves it to be filled, closes the lid and sticks a label on. Code, simulation, wiring and parts list | [Guide](packer/README.md) |
| Robot hands | Quick-change coupling and nine hand types | [Guide](hands/HANDS.md) |
| Factory simulation | Printers, belts, people and three robot cells building a camera quad | [Overview](factory/FACTORY.md) |
| Humanoid helper | A 1.5 m walking robot that lifts and carries totes. 3D design, physics simulation with its control program, and parts list | [Guide](humanoid/README.md) |
| Camera quad | Printed parts used as the factory's example product, with a FreeCAD model you can resize | [FreeCAD guide](quad/freecad/README.md) |
| AI pilot for the camera quad | An AI on a ground computer looks through the camera and picks the moves. ArduPilot flies, and the pilot's radio always wins. Tested in simulation only | [Guide](quad/pilot/README.md) |

CAD is in `cad/` (SolidCraft), `step/` and `stl/`.

## Rerun the tests

Needs Python 3 with numpy, plus g++ or zig. The sorting cell also needs PyTorch and Pillow.

    python calc/check_prints.py       # print files
    python calc/torque.py             # arm torque budget
    python factory/collide.py         # robot paths against table, belt, work
    python factory/sim.py             # factory output
    cd firmware/host_test && g++ -std=c++17 -I. test.cpp -o test && ./test

Other tests: [sorting cell](sorter/README.md#test-it-yourself), [shelf robot](cart/README.md#test-it-yourself).

## Known limits

- The arm's expected accuracy is about ±4 to 6 mm.
- The arm sinks when you press the E-stop. Keep clear underneath.
- The arm may work for 60 seconds, then must rest for 140.

## Licence

Code is [MIT](LICENSE). Hardware (CAD, print files, wiring, parts lists) is [CERN-OHL-P-2.0](LICENSE-HARDWARE.txt).

The factory simulation uses the AR4 arm by Annin Robotics, which is not part of this project and has its own terms: its software and designs are non-commercial. Only its joint sizes and limits are used here. Product names belong to their owners.

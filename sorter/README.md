# Sorting cell

A conveyor, a camera and the 5-DOF arm. The camera AI recognises parts on the belt, and the arm picks each good part and puts it in its own bin. Anything it isn't sure about rides on to the end bin.

![The cell](images/cell.png)

**Status: tested in simulation only.** No part has been printed, no board flashed and no camera connected.

## Results (simulated)

The simulation runs the real arm and belt firmware, compiled for a PC. The camera AI looks at drawn pictures, and separate geometry judges every pick.

| Test | Result |
|---|---|
| 12 shifts of 10 minutes | 196 parts sorted into the right bin, 0 into a wrong bin, 0 dropped, 0 bad parts in a good bin |
| Good parts passed over | 6, mostly because a neighbour left no room for the fingers |
| Finger touched a neighbouring part | once, on a very crowded belt |
| Speed | about 100 parts an hour |
| Camera AI, normal pictures | 99.2% of good parts right, 0 wrong kinds, 0 bad parts accepted |
| Camera AI, poor light | 92.7% right, 6.7% sent to the end bin, 3 of 971 bad parts accepted |
| Camera AI, bad shapes it never trained on | 0 of 921 accepted |
| Breakdowns: E-stop, jam, encoder, camera, arm or PC lost | cell stops in every case |
| Belt firmware | 16 of 16 checks pass |
| CAD | 35 bodies, no clashes, none with the arm in its modelled pose |

The arm sets the speed: its firmware allows 60 seconds of work, then rests it for over two minutes. Stronger or cooler joints would raise the rate; a faster belt would not.

## Before you build

- **Real pictures:** the AI has only seen drawings. Collect a few hundred photos from your own camera and test it on them before trusting it.
- **Moving parts:** guard the rollers. Fingers, hair and sleeves can be pulled in where the belt meets them.
- **E-stop:** it cuts the belt motor and the arm together. The arm sinks when you press it, so keep clear underneath.
- **Crash check:** the simulation checks fingers against parts, belt and camera arm. It doesn't cover cables, guards or people.
- **Belt pull:** the motor size is a judgement, not a measured load.
- **Belt length:** measure the built frame before ordering the belt.

## Build

1. Print everything in `stl/`. The files already lie on their print side, and quantities are in `bom.csv`. The slider bed halves need a 220 mm printer.
2. Tap the roller holes M4. Press the bearings into the end plates and fit the rollers on their shafts: the 203 mm shaft at the motor end, the 196 mm at the encoder end.
3. Bolt the end plates to the 400 mm rails through the slots, with the belt around both rollers. Slide the plates out until the belt is snug, then tighten.
4. Fit the slider bed, feet, motor box, encoder box and camera mast. Glue the magnet to the end of the idler shaft, 1 to 2 mm from the AS5600 chip.
5. Place the belt centre 280 mm in front of the arm's centre, with the pick point 45 mm along the belt from the arm's centre line. Bolt both to the same board.
6. Bins stand 290 mm from the arm's centre at 68°, 94° and 120° (gear, bracket, bushing). The end bin goes under the belt's far end.

All positions are in `cell_layout.py`. If you change one there, the CAD, AI, control code and simulation follow after you rebuild and retrain.

## Wiring

Disconnect the supply first.

| From | To | Note |
|---|---|---|
| Arm's 12V_SW block | 2 A fuse, then TMC2209 VM | This is the E-stop rail |
| TMC2209 GND | Arm's GND* point | 100 uF across VM and GND, close to the driver |
| ESP32 GPIO18 / 19 / 23 | STEP / DIR / EN | 10k from EN to 3.3 V |
| ESP32 3.3 V and GND | TMC2209 VIO and GND; AS5600 VCC and GND | |
| ESP32 GPIO21 / 22 | AS5600 SDA / SCL | |
| TMC2209 MS1, MS2 | 3.3 V | 16 microsteps |
| TMC2209 motor outputs | NEMA17 | Set the current to about 1 A RMS |
| ESP32, arm ESP32, camera | PC by USB | |

## Run

1. Flash `firmware/belt_controller/belt_controller.ino`. If `MOVE 50` runs the wrong way, swap one motor coil. If it then faults, reverse the encoder's DIR pin.
2. Mark four dots on the belt, 60 mm out from the point under the lens in both directions. Put their pixel positions in `camera.json`, in the order given in `cell.py`.
3. `pip install torch pyserial opencv-python`, then `python sorter/cell.py --arm COM4 --belt COM5 --camera 0`.
4. Do the first runs with the bins empty, one part at a time and a hand on the E-stop.

## Test it yourself

    sh sorter/build_sims.sh            # both firmwares as PC programs
    python sorter/test_belt.py         # belt firmware
    python sorter/sim.py faults        # breakdowns
    python sorter/sim.py all           # 12 shifts, about 5 minutes
    python sorter/vision.py train      # retrain the AI; use "test" to only examine it

To sort your own parts, change the outlines and class names in `cell_layout.py` and `vision.py`, then retrain.

Code: [MIT](../LICENSE). Hardware: [CERN-OHL-P-2.0](../LICENSE-HARDWARE.txt).

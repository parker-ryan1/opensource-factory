# AI pilot for the camera quad

An AI on an **AMD Ryzen AI Halo** on the ground looks through the quad's camera and tells it where to go. ArduPilot, on the drone, does the flying. This is for filming and inspecting. The quad is unarmed, and nothing here can carry, release or aim anything. The program has no way to follow or chase people or vehicles.

**Status: tested only in simulation.** It has flown ArduPilot's real Copter code with a pretend AI. No real drone, Halo, camera or vision model has been used yet.

![Wiring](wiring.svg)

## Who does what

| Part | Job |
|---|---|
| Your radio | Always wins. One switch chooses Loiter, AI or Come home. Another turns the motors off |
| Flight controller (ArduPilot) | Balance, GPS, its own fence, coming home, landing |
| Raspberry Pi on the drone | Passes messages and pictures over Wi-Fi. Makes no decisions |
| Halo | Runs the vision model, checks each answer against the rules, sends the move |

Each turn: take a picture, ask the AI, check the answer, fly it, stop, repeat. The AI can only choose **go, turn, photo, wait, home** or **land**.

## What keeps it in check

- **Your switch.** The program can steer only while the switch is on AI. It can't arm the motors, and ArduPilot blocks it from choosing AI mode itself.
- **Rules** (`rules.py`): by default at most 40 m from home, 3 to 20 m high, 15 m a move, 8 minutes, home at 30% battery. The camera must face the way before it moves. Add circles to stay out of in `config.json`.
- **A second fence in the drone:** 60 m out and 30 m up. It works even if the program is wrong.
- **Watchdog:** if the Halo, the Wi-Fi or the program stops for 5 seconds, the drone comes home and lands by itself. The same happens if your radio is lost.
- **Bad answers:** three in a row and it comes home.
- **Secret key:** with a key stored, the drone ignores commands from anyone else on the Wi-Fi. The camera picture isn't encrypted beyond the Wi-Fi's own password.

**It has no obstacle sensor.** The AI can miss wires, branches and glass, and coming home is a straight line at 15 m. Fly only in a wide open field with nothing taller than 10 m, and nobody inside the fence.

## Test results (simulated)

`test_sitl.py` flies this program against ArduPilot Copter 4.7.4-beta1. All 13 cases pass. On the last full run, one (low battery) didn't get to take off, because the simulated GPS was slow to start. It then passed 3 times out of 3 with a longer wait.

| Case | Result |
|---|---|
| A tour with 3 moves, 2 turns and a photo | Landed 0.1 m from its start |
| The same in 9 m/s wind | Landed 0.1 m from its start |
| AI asks for 500 m, for following a car, and for nonsense | All refused, came home |
| AI freezes | Hovered, then came home |
| Pilot flips the switch mid-move | Pilot had control at once. The program couldn't take it back |
| Program killed, and program frozen, mid-move | Drone came home and landed alone, both times |
| Pilot's radio lost | Came home and landed |
| Rules bypassed, 200 m command | The drone's own fence turned it down |
| Battery reading drops under 30% (faked in the program) | Came home |
| Come home and Hold still buttons | Worked mid-move |
| Commands without the secret key | Ignored |

`test_rules.py` also tries 200,000 random commands. None got past a limit.

The simulator's drone isn't tuned to this frame, and its GPS and sensors are well behaved. How well a real vision model judges a scene hasn't been tested at all.

## Set it up

You need the parts in [bom.csv](bom.csv) and the printed parts in [quad/freecad/stl](../freecad/stl). Print `computer_tray` in plain PETG, because carbon-filled plastic blocks Wi-Fi.

1. **Flight controller.** Install ArduPilot Copter 4.7 or newer with Mission Planner. Older versions use different setting names. Do the normal setup and calibration, **propellers off**. Load `copter.param`, then `board-matek-h743.param` if you have that board. Set the current scale for your speed controller. Check each motor's position and direction with the motor test.
2. **Wi-Fi.** Join the access point to the Halo by cable. Give the Halo the address 10.42.0.1 and the Raspberry Pi 10.42.0.2. Use a long password.
3. **Raspberry Pi.** Put Raspberry Pi OS Lite (64-bit) on the card, copy the `onboard` folder over, and run `sudo sh setup.sh 10.42.0.1`, then restart.
4. **Secret key.** Run `pip install pymavlink`, then `python quad/pilot/make_key.py COM5` with the flight controller on USB. Set `"key_file": "quad/pilot/drone.key"` in `config.json`.
5. **AI.** On the Halo, start a server that has the OpenAI chat format, such as Lemonade, llama.cpp or LM Studio, with a model that **accepts pictures**. Put its address and model name in `config.json`. Try it with a photo: `python quad/pilot/brain.py photo.jpg "find the red barn"`. Pick a model that answers in under 5 seconds.
6. **Panel.** Run `python quad/pilot/app.py` from the repo's top folder and open http://127.0.0.1:8090. It answers only that computer.

## First flights, in this order

1. **Propellers off:** check every switch, then pull the Pi's plug and turn the radio off. Mission Planner should show the failsafe each time.
2. **By hand:** fly it yourself in Loiter until it hovers well. Test Come home with your switch.
3. **Wi-Fi range:** fly it by hand out to 40 m and watch that the panel keeps its link. If it doesn't, lower `radius`.
4. **AI, small limits:** set `radius` to 10 and `high` to 6. Arm in Loiter, flip to AI, press Start. Keep your thumb on the switch and practise taking over.
5. Raise the limits a little at a time.

**The law:** keep the drone in sight, with a pilot ready to take over. Check registration, Remote ID, and whether your country allows AI-controlled flight without a permit.

## Test it yourself

```
python quad/pilot/test_rules.py
python quad/pilot/test_sitl.py PATH/TO/ArduCopter      # all 13, or add names such as takeover
```

ArduPilot's simulator is free but isn't included here (GPL-3.0). Windows builds are on its [firmware site](https://firmware.ardupilot.org/Tools/MissionPlanner/sitl/).

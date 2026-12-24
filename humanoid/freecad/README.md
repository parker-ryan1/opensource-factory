# The helper robot in FreeCAD

A 1.5 m, 38.7 kg unarmed workshop robot as a jointed FreeCAD assembly, with scripts that rebuild it and test it.

**Tested design: the machine-shop version, 270 bodies, 38.7 kg.** Its key part and assembly files matched the design's save `1798086429-4ea6`
when the tests ran. An earlier version (save `1798069096-08b5`, 255 bodies, 37.4 kg) was tested first. Where its result differs, the old figure is given.
If the design changes again, export it and run everything again.

**Nothing here has been built, and none of this shows that the robot is safe.** A qualified engineer must check the design
before metal is ordered or the robot is powered.

The solids are the design's own exact solids, imported as STEP. They are not redrawn as FreeCAD sketches, so change the
shape of a part in the source design and rebuild.

## Open it

Open `humanoid.FCStd` (12 MB) in FreeCAD 26.3 or later.

- `Robot` holds 81 rigid links with 270 bodies. `Joints` holds 80 revolute joints, 4 ball joints and 2 cylindrical joints. The pelvis is grounded.
- `Parts (one of each)` holds each shape once, with its material, density, stated mass and colour. There are 194: the 117 different parts, plus mirror images for the right side.
- Bodies that are bolted together are one rigid link. With every body jointed separately (255 at the time), a recompute took 6 minutes; now a solve takes about 10 seconds.
- 38 joints "follow" another one in the design (cranks, rods, actuators, finger joints). The calf and waist loops are closed by real ball and cylindrical joints. The finger joints are free in FreeCAD, which has no tendon joint; each says what it follows in its `Follows` property.
- Joint limits are stored on the joints, but FreeCAD's solver did not enforce them on a scripted pose: a knee put at 120 degrees stayed there (limit 100).

## Rebuild and test

You need Python with NumPy, FreeCAD 26.3, and the 3D Builds command line tool for the export.

    sh export.sh EXPORT 'node path/to/cli.mjs'          # EXPORT/project holds the saved design's files
    sh run_all.sh EXPORT 'path/to/FreeCAD 26.3/bin/python.exe'

| Script | What it does |
|---|---|
| `list_bodies.py`, `export.sh` | list the design's bodies and joints, and export each part |
| `common.py` | reads the export and works out where each body sits |
| `build.py`, `colour.py` | make `humanoid.FCStd`; the second adds colours and joint symbols |
| `test_solids.py` | solids, weight, positions |
| `clash.py`, `test_overlap.py`, `test_motion.py` | overlaps at rest, over each joint's range, and in 12 poses |
| `test_linkage.py` | calf rods and waist actuators |
| `fem.py`, `test_fem_check.py`, `test_strength.py`, `summary.py` | stress, with the Gmsh and CalculiX that come with FreeCAD |
| `pictures.py` | pictures |

FreeCAD's `freecadcmd` also works: `freecadcmd build.py --pass EXPORT`. All numbers are in `results/`.

## Results

| Test | Result | |
|---|---|---|
| 117 different solids valid, closed, one piece | all | PASS |
| Volume against the STL meshes | within 0.57 % (limit 1 %), STL corners within 0.01 mm of the solids | PASS |
| Weight | 38.69 kg against 38.7 kg. 17.8 kg of it is masses stated in the design | PASS |
| Balance point, default pose | x -0.5, y -2.4, z 801.5 mm (x to its left, -y forward, z up from the floor) | |
| Positions of 270 bodies against the source CAD | within 0.00001 mm | PASS |
| Bent arm and leg against the source CAD's own posed export (one-off check on the earlier version, not in the scripts) | within 0.08 mm, the accuracy of its meshes | PASS |
| Assembly solves | yes, and it moves no body | PASS |
| Overlaps at rest | **2 pairs overlap**: the pelvis and each half of its printed guard. Of 765 pairs whose boxes meet, 228 touch | FAIL |
| 42 driven joints, each alone, at 826 positions | 38 clear, **4 overlap** | FAIL |
| 12 whole-body poses (deep squat at 100 degrees, step, reaches, arms up, carry, twist) | no new overlaps, soles flat | PASS |
| Calf rods and waist actuators | FreeCAD closes every loop in all 13 poses | PASS |
| Method check: 5 hand sums against finite elements | within 3.2 % (limit 5 %) | PASS |
| Strength, normal cases | all at 2.3 or more on yield (target 2) | PASS |
| Strength, thigh with knee, roll and yaw motors at peak at once | 2.39 (was 1.88) | PASS |
| Strength, hip bracket alone with all three hip motors at peak at once | **1.02** at its screws, **1.46** elsewhere (was 0.86 and 1.24) | FAIL |
| The same, with its back plate helping | 5.3 or more | PASS |

Screws are drawn at their thread's core size and pins with clearance, so intended fits touch without overlapping. No allowance had to be made for them.

### Overlap at rest

The pelvis has a 120 mm rim round each hip motor. It cuts into the inside of the printed pelvis guard, front and back halves, left and right:
up to 0.93 mm deep at the bottom of the rim (z 740 to 741, x ±55.3 to ±56) and 0.17 mm at its front and back (z 801 to 809). That is 3.85 mm3 for each half.
The earlier version, with a smaller rim, had no overlap.
Smallest fix: cut a 121 mm round relief into the inside of the guard, on the hip axis, from x 46.5 mm outwards on each side. Tried on a copy in FreeCAD: no overlap, 0.5 mm clear. The metal stays as it is.

### Overlaps when moving

All 100 pairs are the hand or arm against the thigh on the same side.

| Joint | Range | Clear | First contact |
|---|---|---|---|
| hip roll, left and right, arm hanging | -40 to 4 | -22 to 4 | fingers on the thigh covers. At -40 the hand is deep inside the thigh frame |
| wrist bend, left and right, arm hanging | -50 to 50 | -50 to 28 | fingertips on the thigh covers |

The design's own check put these at about -23 and 34 degrees. The wrist limit is tighter here.
Smallest fix: no new parts, only a rule in the controller. Hold hip roll above -20 and wrist bend below 25 degrees unless the arm is
lifted away from the leg. In the tested poses with hip roll at -12 and the arms out at 45 degrees, nothing touches.

### Linkages

| | Worst gap if the fixed ratios were exact | FreeCAD solver |
|---|---|---|
| Calf rods, pitch ±28 and roll ±12 | 0.601 mm | closes to 0; a crank turns up to 0.16 degrees off its ratio |
| Waist actuators, -5 to 30 degrees | 0.478 mm | closes to 0; 38.8 of 50 mm stroke used |

This agrees with the earlier sums (0.60 and 0.48 mm). The gap is in the ratio, not the metal: motors working through the real
linkage take it up. A controller that uses the ratio alone puts a crank up to 0.16 degrees out.

### Strength

7075-T6, yield 503 MPa. Loads: body weight 38.7 kg x 9.81 = 380 N, doubled on one leg (759 N); motors at peak
(RS03 60, RS02 17, RS00 14, RS05 5.5 Nm). With 2 kg in the hand, at twice their weight: arm 5.89 kg, from the elbow 3.55 kg, from the wrist 2.71 kg. Above the waist 22.6 kg with 4 kg in the hands.
Except where it says otherwise, each part is alone, held or loaded only where its screws or bearings touch, which is harsher than the real joint.
"Away" leaves out everything within 2 mm of those areas. Factors are from the fine mesh.

| Part | Load | Peak, coarse to fine mesh, MPa | Factor | Away, MPa | Factor away |
|---|---|---|---|---|---|
| Hip bracket alone, held at its screws | one leg, 2 x weight, roll motor at peak | 225 to 203 | 2.48 | 203 | 2.48 |
| Hip bracket alone, held at its screws | one leg, 2 x weight, all three hip motors at peak | 664 to 491 | **1.02** | 345 | **1.46** |
| Hip bracket alone, held over its faces | one leg, 2 x weight, roll motor at peak | 176 to 176 | 2.86 | 176 | 2.86 |
| Hip bracket alone, held over its faces | one leg, 2 x weight, all three hip motors at peak | 278 to 314 | **1.60** | 314 | **1.60** |
| Hip bracket and back plate, rear pin not touching | one leg, 2 x weight, roll motor at peak | 169 to 171 | 2.94 | 171 | 2.94 |
| Hip bracket and back plate, rear pin not touching | one leg, 2 x weight, all three hip motors at peak | 277 to 307 | **1.64** | 307 | **1.64** |
| Hip bracket and back plate, rear pin tight | one leg, 2 x weight, roll motor at peak | 78 to 77 | 6.53 | 77 | 6.53 |
| Hip bracket and back plate, rear pin tight | one leg, 2 x weight, all three hip motors at peak | 70 to 80 | 6.26 | 80 | 6.26 |
| Thigh, held at its screws | one leg, 2 x weight, knee motor at peak | 73 to 88 | 5.72 | 68 | 7.41 |
| Thigh, held at its screws | one leg, 2 x weight, knee, roll and yaw motors at peak | 123 to 210 | 2.39 | 132 | 3.82 |
| Thigh, held over its face | one leg, 2 x weight, knee motor at peak | 89 to 96 | 5.22 | 68 | 7.38 |
| Thigh, held over its face | one leg, 2 x weight, knee, roll and yaw motors at peak | 136 to 146 | 3.44 | 133 | 3.77 |
| Knee: outer shin plate alone | one leg, 2 x weight, knee motor at peak, one plate alone | 105 to 84 | 6.01 | 22 | 22.51 |
| Foot | landing flat, 2 x weight | 13 to 21 | 24.51 | 21 | 24.51 |
| Foot | on the toes, both calf motors at peak | 46 to 55 | 9.13 | 34 | 14.90 |
| Waist yoke | upper body 2 x weight, 0.5 g sideways, actuators and waist motor at peak | 163 to 219 | 2.30 | 121 | 4.17 |
| Shoulder yoke | arm + 2 kg at 2 x weight, pitch and roll motors at peak | 104 to 79 | 6.37 | 24 | 21.10 |
| Upper arm | arm straight out, forearm + 2 kg at 2 x weight | 60 to 53 | 9.41 | 37 | 13.44 |
| Upper arm | elbow and yaw motors at peak, 2 x weight | 102 to 93 | 5.44 | 70 | 7.21 |
| Forearm | forearm straight out, hand + 2 kg at 2 x weight, twist motor at peak | 48 to 57 | 8.78 | 25 | 19.93 |
| Neck mount on a hoist | hanging from both eyes, 2 x weight | 7 to 5 | 105.40 | 4 | 138.89 |
| Neck mount on a hoist | one strap slack: one eye takes 2 x weight | 13 to 10 | 52.39 | 7 | 76.33 |

**Hip bracket.** Alone, with all three hip motors at peak, it is still under the target of 2. The highest stress is at the roll motor screws (x 119, y -27.5, z 781), and away from them it is in the
corner where the front plate meets the bridge (x 89, y -28, z 741), at the new 2.5 mm fillet, with a similar figure at a yaw screw hole (x 157, y -6, z 740).
In the robot it is not alone: the back plate is bolted to the bridge and runs on the motor's rear pin, with 0.15 mm of play. Without the pin its bore would move 2.2 mm, so the pin touches at about
7 % of the load and carries the rest. Adding the two stages gives at most 96 MPa, a factor of 5.3. **So the hip depends on the back plate, its four M4 screws and the rear pin, and none of those joints has been checked.**
The model treats the back plate and bracket as one piece. The motor maker's drawings also show no mounting for that rear pin.
Smallest changes: get the rear pin fixing confirmed, close the 0.15 mm play with a bush, never load the leg with the back plate off, and limit in the controller how much hip pitch, roll and yaw torque can be used together.
If the pin can't be relied on, the front plate and its corner fillet need to be thicker and larger until the bracket passes alone. That size has not been worked out.

**Not settled.** Stress right at the edge of a clamped area keeps changing with the mesh, so read those figures as rough:
the hip bracket at its screws went from 664 to 491 MPa, the thigh at its screws from 123 to 210, and the waist yoke from 163 to 219 as the mesh got finer. The "away" figures are steadier.

**The new fillets worked.** The sharp corner where the thigh's spine meets the knee cup, 268 MPa before, is now 132 MPa.

## Not tested

- Balance, walking, falls and impacts (a separate physics simulation covers balance and walking).
- The hip's rear pin and back plate screws, which carry most of the hip load.
- Strength of the inner shin plate, chest base and sides, pelvis, hip yoke, shoulder bracket, wrist, hand, covers, screws, threads, bearings, rods and eye bolts; fatigue, buckling, vibration and heat.
- Two joints moving together, apart from the 12 poses. Single joints were tried every 5 degrees or less, so a brief graze between steps could be missed.
- Cables, screws that are not drawn, tolerances and bending of parts under load. Overlaps under 0.05 mm3 count as touching.
- Whether rod-end balls reach their tilt limit.
- How the file looks and drags in FreeCAD's window: it was opened, solved and saved without a display. The pictures are drawn from the same solids and poses, not by FreeCAD's window.

FreeCAD's own `Volume` figure is up to 8 % out on ten curved covers. The weights use fine meshes instead.

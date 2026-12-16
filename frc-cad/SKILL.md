---
name: frc-cad
description: Design FRC robot parts (plates, box tube, spacers, shafts, belt/gear/chain spacing) in build123d with the frccad helper library, exported to STEP/DXF for Onshape.
---

# FRC CAD with frccad

Build FRC parts by composing `frccad` helpers in one short Python script. Never write raw
geometry (sketch math, manual extrudes, hand-placed hexagons) when a helper below does it.
All dimensions are **inches**.

## Setup (once per machine)

```bash
pip install build123d
pip install -e path/to/webb-2027-planner/frc-cad   # or: pip install "git+https://github.com/grumpybud/webb-2027-planner.git#subdirectory=frc-cad"
python -c "import frccad"                           # should print nothing
```

## Token rules

1. Don't read the frccad source. The API card below is the reference. Open a source file only after a helper raises an error you can't explain.
2. Write one script per part or mechanism, starting `from frccad import *`. Copy `examples/intake_side_plate.py` or `examples/frame_rail.py` as a template.
3. When fixing, edit the lines that changed. Don't rewrite the whole script.
4. Check parts with `report(part)`, a one-line size, weight and face count. Don't render images or read STEP/SVG files back unless the user asks to see it. If they do, use `export_svg` (top view of a plate).
5. Don't print geometry objects, vertex lists or full tracebacks. Print only `report` lines and key numbers such as center distances.
6. Get spacing from the math helpers (`belt_options`, `gear_cd`, `chain_cd`). Don't derive formulas yourself.
7. Leave COTS parts (gears, pulleys, motors, bearings, wheels) out of the model. Cut their bores and mounting holes, and tell the user to insert vendor CAD in Onshape (MKCad / vendor STEP).

## API card

```python
from frccad import *        # also re-exports build123d: Pos, Rot, Plane, Axis, fillet, chamfer...

# parts
plate(w, h, t=0.125, r=0.25, outline=None)   # XY plate, (0,0)->(w,h), top at z=t; outline=[(x,y),...] polygon
box_tube(length, size="2x1", wall=1/16, holes_on=True, hole="#10", pitch=0.5, end=0.25)
                                             # along +X from 0, centered y=0, bottom z=0; "2x1" = 2" tall (Z) x 1" wide (Y)
spacer(length, od=0.375, bore="#10")         # +Z from origin; hex spacer: spacer(0.25, od=0.75, bore="rhex1/2")
hex_shaft(length, size="1/2", rounded=True)  # +Z from origin

# operations (return a new Part)
holes(part, pts, kind="#10", plane=Plane.XY, angle=0)   # through-all at 2D pts on plane
                                             # tube 2" face: plane=Plane.XZ, pts=(x, z); tube top/plate: Plane.XY, (x, y)
motor_mount(part, center, angles=(0, 180), plane=Plane.XY, pilot=True)  # 0.76 pilot + #10s on 2.000" BC
pocket(part, rim=0.25, boss=0.1875, web=0.125, radius=0.125, pattern="tri"|"rect"|"none",
       cell=2.0, rib_angle=0, depth=None, region=None)  # flat XY plates only; call LAST, after all holes

# point patterns
grid(x0, y0, nx, ny=1, pitch=0.5)            # 1/2" grid points
bolt_circle(center, dia, angles)
along(length, pitch=0.5, end=0.25)           # centered positions along a length

# motion math (inches)
gear_cd(t1, t2, dp=20, extra=0.003)
belt_options(t1, t2, approx_cd, pitch_mm=5, n=2, step=5) -> [(belt_teeth, cd), ...]   # HTD=5, GT2=3
belt_cd(t1, t2, belt_teeth, pitch_mm=5, extra=0)
chain_cd(t1, t2, links, pitch=0.25)          # #25=0.25, #35=0.375
pulley_pd / gear_pd / sprocket_pd / belt_length

# output
report(part, material="6061", name="part")   # prints one line; materials: 6061 5052 7075 steel polycarb hdpe delrin pla nylon carbon
export(part_or_dict, "out/name")             # STEP in mm; dict {"name": part} -> named parts in one file
export_dxf(plate, "out/name")                # inch DXF of the plate's top face, for the router
export_svg(plate, "out/name")
```

Hole kinds (`HOLES`): `#10` 0.196 · `#10-free` 0.201 · `#10-tap` 0.159 · `#8` · `1/4` 0.257 · `1/4-tap` ·
`rivet-3/16` · `FR8` 1.125 (1/2" hex or round flanged bearing) · `FR6` 0.875 (3/8") · `R4` 0.5 ·
`hex1/2` `hex3/8` (sharp, +0.003) · `rhex1/2` `rhex3/8` (rounded hex) · `round1/2` `round3/8` · `motor-pilot` 0.76.
A number works too: `holes(p, pts, 0.25)`.

Placing parts: `Pos(x, y, z) * part`, `Rot(0, 0, 90) * part`. Put several parts in one `export({...})` call.

## FRC design conventions (follow unless the user says otherwise)

- **Grid:** put #10 holes on the 1/2" pitch, 1/4" from edges, so plates bolt to punched tube. Line plate holes up with the tube's hole rows.
- **Hardware:** #10-32 everywhere. Use `#10` (0.196) for bolts and punched tube, `#10-tap` where a bolt threads into the part, and `rivet-3/16` for rivets.
- **Stock:** 1/8" 6061 for side plates and gussets, 3/16"–1/4" where bearings carry high loads. 1/4" polycarb for intake and bumper-zone plates. 2x1x1/16 tube for most structure, 1x1x1/16 for light frames, 1/8" wall where bearings press into the tube or it takes impacts.
- **Shafts:** 1/2" hex on `FR8` bearings is the default; use 3/8" hex on `FR6` for light rollers. Leave at least 0.25" of material around bearing bores.
- **Spacing:** gears are `gear_cd(...)` with 20DP and +0.003. Belts use `belt_options(...)`, then pick a stocked belt. Subtract 0.015–0.020" for intakes and conveyors, 0–0.003" for gearbox stages. Chain is `chain_cd(...)` with an even link count.
- **Motors:** use `motor_mount` with the 2-hole CIM pattern (0/180), which fits Kraken, Falcon, NEO and Vortex. Kraken also takes any 30° multiple.
- **Pocketing:** use `pocket()` last, with rim 0.25, webs 0.125 for 1/8" aluminium (0.1875 for polycarb), and inside radius 0.125 for a 1/4" end mill (0.0625 for 1/8"). Don't pocket within 0.5" of a bolted edge that needs stiffness. Pass `region=` to keep pockets away from it.
- **Corners:** use 0.25" outer radius on plates. Avoid sharp outside corners, which snag wires and cut hands.
- **Weight:** always `report()` each part and give the user the weight.

## Deliverable

Save `out/<name>.step` (plus `.dxf` for router plates) and tell the user to import the STEP in Onshape
(Create → Import, or drag it into a document). Reply with the `report` lines, key spacings, and anything
you assumed. Keep the reply short.

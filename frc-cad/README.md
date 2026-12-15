# frc-cad

A small [build123d](https://github.com/gumyr/build123d) helper library for FRC parts, plus a
`SKILL.md` that teaches Claude (or another coding model) to build parts from it. The model doesn't
have to write raw geometry, so it uses fewer tokens and the parts follow FRC conventions: #10 holes
on the 1/2" grid, FR8 bearing bores, 1/2" hex, punched box tube, router-style triangle pocketing.
Parts export to **STEP** (import into Onshape) and **DXF** (send plates to the router).

All dimensions are in inches. Sources for every COTS number are listed at the top of `frccad/std.py`.

## Setup

```bash
cd frc-cad
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e ".[test]"                               # installs build123d too
pytest -q                                              # 5 tests, about 10 s
python examples/intake_side_plate.py                   # writes out/intake_side_plate.step/.dxf/.svg
python examples/frame_rail.py                          # writes out/frame_rail.step
```

To use it with Claude:

- **Claude Code:** copy `SKILL.md` to `~/.claude/skills/frc-cad/SKILL.md` (or `.claude/skills/frc-cad/SKILL.md`
  inside a repo). Then ask for a part, for example: "make a 1/8 aluminum shooter side plate with two FR8
  bearings for 18T and 36T HTD pulleys about 5 inches apart, pocketed".
- **claude.ai:** in Settings, under Skills, upload a zip of a folder named `frc-cad` that contains
  `SKILL.md`. The model needs a code environment where it can `pip install` this folder.

## Getting parts into Onshape

In a document, click **+ → Import** (or drag the file in) and pick the `.step`. Onshape reads the units from
the file (it's written in mm, so measurements show correctly in inches). Each named part in an `export({...})`
call comes in as its own part. Import the STEP into a Part Studio, then add vendor COTS (MKCad) in an Assembly.

## Example

```python
from frccad import *

teeth, cd = belt_options(18, 36, 6.0)[2]       # nearest stocked HTD belt
p = plate(9, 5)                                 # 1/8" plate, 1/4" corners
p = motor_mount(p, (1.75, 2.75), angles=(90, 270))
p = holes(p, [(1.75 + cd - 0.015, 2.75)], "FR8")
p = holes(p, grid(0.5, 0.5, 17), "#10")
p = pocket(p)
report(p)                                       # 9.000 x 5.000 x 0.125 in, 0.279 lb (6061), ...
export(p, "out/side_plate"); export_dxf(p, "out/side_plate")
```

## What has and hasn't been tested

Tested here: every helper builds valid single solids, the 5 unit tests pass (hole areas, tube weight vs.
hand calculation, belt/gear/chain math round-trips, STEP export and re-import), and both examples run.
Pocketing was checked visually on the example plates.

Not tested yet:
- **Importing into Onshape.** The STEP files re-import cleanly in OpenCascade, but nobody has dropped one into
  Onshape yet. Quick test: run `python examples/frame_rail.py`, import `out/frame_rail.step` into a new Onshape
  document, and measure one bearing bore. It should read 1.125 in, and the rail should be 26 in long.
- **Fits on real stock.** Bores are nominal (FR8 = 1.125"). Your router or printer may need a few thousandths
  added. Change the value in `frccad/std.py` once and every part picks it up.
- **Punched tube row layout.** This library uses one row of holes per 1" of face, centered, at 1/2" pitch. WCP's
  docs confirm the 0.196" holes and 0.5" pitch but don't give the row layout in text. Compare one tube with a real
  WCP/Thrifty tube before relying on it.
- **Motor patterns other than CIM 0/180.** The 2.000" bolt circle and 0.75" pilot boss come from WCP's Kraken X60
  page. Check the motor's drawing before using other angles.
- **Not included:** REV MAXSpline bores (REV doesn't publish the profile in text, so use their CAD), and gear,
  pulley and sprocket tooth geometry (use vendor CAD).

"""Intake side plate: motor (18T HTD pulley) belted to a 36T pulley on a 1/2" hex
roller shaft in an FR8 bearing, with a #10 row on the 1/2" grid to bolt to tube.

Run from frc-cad/:  python examples/intake_side_plate.py
Writes out/intake_side_plate.step and .dxf
"""
from frccad import *

# center distance from real belt math: nearest stocked HTD belt to ~6"
options = belt_options(18, 36, 6.0)          # [(teeth, cd), ...] closest is in the middle
teeth, cd = options[len(options) // 2]
cd -= 0.015                                   # WCP: intakes run a slightly loose belt
print(f"HTD belt {teeth}T, center distance {cd:.4f} in")

motor = (1.75, 2.75)
roller = (motor[0] + cd, 2.75)
w = round(roller[0] + 1.5)

p = plate(w, 5)                               # 1/8" 6061, 1/4" corner radius
p = motor_mount(p, motor, angles=(90, 270))   # CIM pattern, vertical
p = holes(p, [roller], "FR8")
p = holes(p, grid(0.5, 0.5, int((w - 1) / 0.5) + 1), "#10")
p = pocket(p)

report(p, name="intake_side_plate")
export(p, "out/intake_side_plate")
export_dxf(p, "out/intake_side_plate")
export_svg(p, "out/intake_side_plate")        # quick look without opening CAD

"""Drivetrain-style rail: 2x1x1/16 punched tube with two FR8 bearing bores
through the 2" faces (wheel axles 10" apart) and a matching pair of
1/2" hex spacers. Writes out/frame_rail.step with all parts named.
"""
from frccad import *

L = 26
rail = box_tube(L, "2x1", 1 / 16)
axles = [(L / 2 - 5, 1.0), (L / 2 + 5, 1.0)]     # (x, z) on the 2" face
rail = holes(rail, axles, "FR8", Plane.XZ)

spacer_a = spacer(0.25, od=0.75, bore="rhex1/2")
report(rail, name="rail")
report(spacer_a, name="hex spacer")
export({"rail": rail, "hex_spacer": spacer_a}, "out/frame_rail")

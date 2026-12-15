"""FRC part builders on top of build123d. All inputs are INCHES.

Conventions (keep these in mind when composing):
- Plates lie in XY, from z=0 up to z=t. Rectangular plates start at the origin
  and run to (w, h), so hole coordinates are positive, like a drawing.
- Tubes run along +X from x=0 to x=length, centered on y=0, bottom at z=0.
  size "2x1" means 2" tall (Z) by 1" wide (Y).
- Holes cut straight through everything along the sketch plane's normal.
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

from build123d import (
    Align, Axis, Circle, Face, Kind, Part, Plane, Polygon, Pos,
    Rectangle, RectangleRounded, RegularPolygon, Rot, Sketch, extrude, fillet,
    offset,
)

from .std import HEX_CLEARANCE, HOLE_PITCH, HOLES, MIN_INSIDE_RADIUS, TUBE_SIZES

THRU = 100.0  # "through all" distance, inches each way

Pt = tuple[float, float]


# ---------------------------------------------------------------- profiles
def profile(kind: str | float, angle: float = 0.0) -> Sketch:
    """2D cross-section of a hole/bore centered at the origin.

    kind: a key of std.HOLES (e.g. "#10", "FR8", "rhex1/2") or a diameter in inches.
    angle: rotation in degrees (only matters for hex).
    """
    if isinstance(kind, (int, float)):
        return Circle(kind / 2)
    spec = HOLES[kind]
    if spec[0] == "circle":
        return Circle(spec[1] / 2)
    _, flats, corner_d = spec
    flats += HEX_CLEARANCE
    hexagon = RegularPolygon(flats / 2, 6, major_radius=False, rotation=angle)
    if corner_d:
        hexagon = hexagon & Circle((corner_d + HEX_CLEARANCE) / 2)
    return hexagon


def _tool(pts: Iterable[Pt], kind, plane: Plane, angle: float = 0.0) -> Part:
    sk = Sketch() + [Pos(x, y) * profile(kind, angle) for x, y in pts]
    return extrude(plane * sk, amount=THRU, both=True)


# ---------------------------------------------------------------- patterns
def grid(x0: float, y0: float, nx: int, ny: int = 1, pitch: float = HOLE_PITCH,
         pitch_y: float | None = None) -> list[Pt]:
    """nx by ny points starting at (x0, y0) on a 1/2" grid by default."""
    py = pitch if pitch_y is None else pitch_y
    return [(x0 + i * pitch, y0 + j * py) for i in range(nx) for j in range(ny)]


def bolt_circle(center: Pt, dia: float, angles: Sequence[float]) -> list[Pt]:
    """Points on a circle of diameter `dia` at the given angles (degrees)."""
    cx, cy = center
    return [(cx + dia / 2 * math.cos(math.radians(a)),
             cy + dia / 2 * math.sin(math.radians(a))) for a in angles]


def along(length: float, pitch: float = HOLE_PITCH, end: float = 0.25) -> list[float]:
    """Positions on `pitch`, centered on `length`, at least `end` from each end."""
    n = int((length - 2 * end) // pitch) + 1
    if n < 1:
        return []
    start = (length - (n - 1) * pitch) / 2
    return [start + i * pitch for i in range(n)]


def _round_corners(sk: Sketch, r: float) -> list[Face]:
    """Morphological opening: shrink every face by r, grow back by r. Rounds all
    convex corners to r and drops slivers narrower than 2r (an end mill can't
    reach them anyway)."""
    out: list[Face] = []
    for f in sk.faces():
        try:
            small = offset(f, -r, kind=Kind.ARC)
        except Exception:  # face vanished
            continue
        for g in small.faces():
            try:
                out += offset(g, r, kind=Kind.ARC).faces()
            except Exception:
                continue
    return out


# ---------------------------------------------------------------- operations
def holes(part: Part, pts: Iterable[Pt], kind="#10", plane: Plane = Plane.XY,
          angle: float = 0.0) -> Part:
    """Cut through-holes of `kind` at 2D points on `plane` (default XY, cuts along Z)."""
    pts = list(pts)
    return part - _tool(pts, kind, plane, angle) if pts else part


def motor_mount(part: Part, center: Pt, angles: Sequence[float] = (0, 180),
                plane: Plane = Plane.XY, pilot: bool = True, bolt="#10") -> Part:
    """Pilot hole + #10 clearance holes on the 2.000" motor bolt circle.

    Default (0, 180) is the 2-hole CIM pattern every current FRC motor accepts.
    Kraken X60 accepts any multiple of 30 deg; check other motors' drawings
    before using other angles.
    """
    part = holes(part, bolt_circle(center, 2.0, angles), bolt, plane)
    return holes(part, [center], "motor-pilot", plane) if pilot else part


def pocket(part: Part, rim: float = 0.25, boss: float = 0.1875, web: float = 0.125,
           radius: float = MIN_INSIDE_RADIUS, pattern: str = "tri", cell: float = 2.0,
           rib_angle: float = 0.0, depth: float | None = None, region: Sketch | None = None,
           min_area: float = 0.1) -> Part:
    """Lighten a flat plate (lying in XY) the way FRC teams do on a router.

    Leaves a `rim` around the outline and a `boss` ring around every hole (at
    least 0.2 x the hole size, so bearings keep meat), adds
    ribs of width `web` in a triangle ("tri"), square ("rect") or no ("none")
    lattice with cells of size `cell`, then rounds every pocket corner to
    `radius`. One lattice node sits on the biggest hole. `depth=None` cuts through; a number leaves a floor.
    `region` (a Sketch in XY) limits where pockets may go.
    """
    top = part.faces().sort_by(Axis.Z)[-1]
    z = top.center().Z
    keep = offset(Face(top.outer_wire()), -rim, kind=Kind.ARC)
    inner = sorted(top.inner_wires(), key=lambda w: -w.bounding_box().size.X)
    for w in inner:  # bigger rings around bigger holes (bearings need meat)
        keep -= offset(Face(w), max(boss, 0.2 * w.bounding_box().size.X), kind=Kind.ARC)
    keep = Pos(0, 0, -z) * keep  # work at z=0
    if region is not None:
        keep &= region
    bb = keep.bounding_box()
    big = 4 * (bb.size.X + bb.size.Y) + 2 * cell
    # lattice node on the biggest hole (usually a bearing) so ribs run into it
    anchor = inner[0].bounding_box().center() if inner else bb.center()
    cx, cy = anchor.X, anchor.Y
    angles = {"tri": (0, 60, 120), "rect": (0, 90), "none": ()}[pattern]
    spacing = cell * math.sqrt(3) / 2 if pattern == "tri" else cell
    ribs = [Rot(0, 0, rib_angle + a) * Pos(0, k * spacing) * Rectangle(big, web)
            for a in angles for k in range(-int(big / spacing), int(big / spacing) + 1)]
    if ribs:
        keep -= Pos(cx, cy) * (Sketch() + ribs)
    # round all pocket corners: shrink then grow by the tool radius
    faces = [f for f in _round_corners(keep, radius) if f.area >= min_area]
    if not faces:
        return part
    cut_depth = z + 0.01 if depth is None else depth
    tool = extrude(Pos(0, 0, z + 0.005) * Sketch(faces), amount=cut_depth + 0.005,
                   dir=(0, 0, -1))
    return part - tool


# ---------------------------------------------------------------- parts
def plate(w: float = 0, h: float = 0, t: float = 0.125, r: float = 0.25,
          outline: Sequence[Pt] | None = None) -> Part:
    """Flat plate. Rectangle from (0,0) to (w,h), or a polygon `outline`.
    Outer corners are rounded to `r` (0 for sharp)."""
    sk = Polygon(*outline, align=None) if outline else Rectangle(w, h, align=Align.MIN)
    if r > 0:
        sk = fillet(sk.vertices(), r)
    return extrude(sk, t)


def box_tube(length: float, size: str | tuple[float, float] = "2x1", wall: float = 1 / 16,
             holes_on: bool = True, hole="#10", pitch: float = HOLE_PITCH,
             end: float = 0.25) -> Part:
    """Aluminum box tube along +X. size "2x1" = 2" tall (Z) x 1" wide (Y).

    With holes_on, punches the standard #10 holes on a 1/2" pitch through
    both axes (one row per 1" of face, centered), like WCP/Thrifty/AM tube.
    """
    hz, wy = TUBE_SIZES[size] if isinstance(size, str) else size
    sec = Pos(0, hz / 2) * (RectangleRounded(wy, hz, min(wall, wy / 4))
                            - Rectangle(wy - 2 * wall, hz - 2 * wall))
    tube = extrude(Plane.YZ * sec, length)
    if not holes_on:
        return tube
    xs = along(length, pitch, end)

    def rows(d):  # hole rows across a face of width d, on the 1/2" grid
        n = max(1, int(round(d)))
        return [(i - (n - 1) / 2) * 1.0 for i in range(n)]

    side = [(x, hz / 2 + v) for x in xs for v in rows(hz)]   # through Y
    top = [(x, v) for x in xs for v in rows(wy)]              # through Z
    tube = holes(tube, side, hole, Plane.XZ)
    return holes(tube, top, hole, Plane.XY)


def spacer(length: float, od: float = 0.375, bore="#10") -> Part:
    """Round spacer standing on z=0 at the origin (e.g. #10 x 3/8" OD,
    or bore="hex1/2", od=0.75 for a hex shaft spacer)."""
    return extrude(Circle(od / 2) - profile(bore), length)


def hex_shaft(length: float, size: str = "1/2", rounded: bool = True) -> Part:
    """Hex shaft along +Z from the origin (no clearance added)."""
    flats = 0.5 if size == "1/2" else 0.375
    sk = RegularPolygon(flats / 2, 6, major_radius=False)
    if rounded:
        sk = sk & Circle(HOLES[f"rhex{size}"][2] / 2)
    return extrude(sk, length)




__all__ = [
    "THRU", "profile", "grid", "bolt_circle", "along", "holes", "motor_mount",
    "pocket", "plate", "box_tube", "spacer", "hex_shaft"
]

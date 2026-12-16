"""Export and quick numeric checks (cheaper than rendering images)."""
from __future__ import annotations

from pathlib import Path

from build123d import Axis, Compound, ExportDXF, ExportSVG, Part, Pos, Unit, export_step, scale

from .std import DENSITY


def report(part: Part, material: str = "6061", name: str = "part") -> str:
    """One-line summary: size, weight, hole/face counts. Print this instead of
    rendering to check a part."""
    bb = part.bounding_box()
    lb = part.volume * DENSITY[material]
    line = (f"{name}: {bb.size.X:.3f} x {bb.size.Y:.3f} x {bb.size.Z:.3f} in, "
            f"{lb:.3f} lb ({material}), {len(part.solids())} solid(s), "
            f"{len(part.faces())} faces")
    print(line)
    return line


def export(parts: Part | dict[str, Part], path: str | Path) -> Path:
    """Write a STEP file (millimetres) Onshape/SolidWorks/Fusion import cleanly.
    Pass a dict {"name": part} to export several named parts in one file."""
    path = Path(path).with_suffix(".step")
    path.parent.mkdir(parents=True, exist_ok=True)
    items = parts if isinstance(parts, dict) else {path.stem: parts}
    children = []
    for name, p in items.items():
        s = scale(p, 25.4)
        s.label = name
        children.append(s)
    export_step(Compound(children=children), path, unit=Unit.MM)
    return path


def export_dxf(part: Part, path: str | Path) -> Path:
    """Top-face outline of a flat plate as an inch DXF for the router/laser."""
    path = Path(path).with_suffix(".dxf")
    path.parent.mkdir(parents=True, exist_ok=True)
    dxf = ExportDXF(unit=Unit.IN)
    dxf.add_shape(_top_flat(part).wires())
    dxf.write(path)
    return path


def export_svg(part: Part, path: str | Path) -> Path:
    """Top view outline as SVG, for a quick visual check of a plate."""
    path = Path(path).with_suffix(".svg")
    path.parent.mkdir(parents=True, exist_ok=True)
    svg = ExportSVG(unit=Unit.IN)
    svg.add_layer("cut", line_weight=0.5)
    svg.add_shape(_top_flat(part).wires(), layer="cut")
    svg.write(path)
    return path


def _top_flat(part: Part):
    top = part.faces().sort_by(Axis.Z)[-1]
    return Pos(0, 0, -top.center().Z) * top

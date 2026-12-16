import math

import pytest

from frccad import *


def area(sk):
    return sum(f.area for f in sk.faces())


def test_profiles():
    assert area(profile("#10")) == pytest.approx(math.pi * 0.098**2, rel=1e-3)
    assert area(profile("FR8")) == pytest.approx(math.pi * 0.5625**2, rel=1e-3)
    hex_flats = 0.5 + 0.003
    assert area(profile("hex1/2")) == pytest.approx(math.sqrt(3) / 2 * hex_flats**2, rel=1e-3)
    assert area(profile("rhex1/2")) < area(profile("hex1/2"))


def test_plate_holes_and_pocket():
    p = plate(6, 4)
    assert p.volume == pytest.approx(6 * 4 * 0.125 - (4 - math.pi) * 0.25**2 * 0.125, rel=1e-4)
    p = holes(p, [(2, 2)], "FR8")
    p = holes(p, grid(0.5, 0.5, 11), "#10")
    assert len(p.faces()) == 6 + 4 + 1 + 11  # box+fillets, bearing, #10s
    q = pocket(p)
    assert len(q.solids()) == 1
    assert q.volume < 0.75 * p.volume


def test_box_tube_mass():
    t = box_tube(12, "2x1", 1 / 16, holes_on=False)
    lb = t.volume * DENSITY["6061"]
    assert lb == pytest.approx(12 * (2 * 1 - 1.875 * 0.875) * 0.0975, rel=0.01)
    th = box_tube(12, "2x1", 1 / 16)
    assert th.volume < t.volume
    assert along(12) == pytest.approx([0.25 + 0.5 * i for i in range(24)])


def test_motion():
    assert gear_cd(14, 50) == pytest.approx(64 / 40 + 0.003)
    cd = belt_cd(18, 36, 90)
    assert belt_length(18, 36, cd) == pytest.approx(90 * 5 / 25.4, rel=1e-9)
    assert belt_cd(24, 24, 100) == pytest.approx((100 - 24) / 2 * 5 / 25.4)
    # equal sprockets: CD = (links - teeth) / 2 * pitch
    assert chain_cd(16, 16, 60) == pytest.approx((60 - 16) / 2 * 0.25)


def test_export(tmp_path):
    out = export({"a": spacer(0.5), "b": hex_shaft(2)}, tmp_path / "x")
    back = import_step(out)
    assert len(back.solids()) == 2
    assert back.bounding_box().size.Z == pytest.approx(2 * 25.4, rel=1e-3)

"""Center-distance math for gears, belts and chain. INCHES unless noted."""
from __future__ import annotations

import math

MM = 1 / 25.4


def gear_pd(teeth: int, dp: float = 20) -> float:
    return teeth / dp


def gear_cd(t1: int, t2: int, dp: float = 20, extra: float = 0.003) -> float:
    """Center distance for two spur gears. WCP: add 0.0015-0.003" (default 0.003)."""
    return (t1 + t2) / (2 * dp) + extra


def pulley_pd(teeth: int, pitch_mm: float = 5) -> float:
    """Pitch diameter. HTD = 5 mm pitch, GT2 = 3 mm pitch."""
    return teeth * pitch_mm * MM / math.pi


def belt_length(t1: int, t2: int, cd: float, pitch_mm: float = 5) -> float:
    """Exact open-belt pitch length (inches) for two pulleys at center distance cd."""
    d1, d2 = sorted((pulley_pd(t1, pitch_mm), pulley_pd(t2, pitch_mm)))
    phi = math.asin((d2 - d1) / (2 * cd))
    return 2 * cd * math.cos(phi) + math.pi * (d1 + d2) / 2 + phi * (d2 - d1)


def belt_cd(t1: int, t2: int, belt_teeth: int, pitch_mm: float = 5, extra: float = 0.0) -> float:
    """Center distance for a belt with `belt_teeth` teeth (solved exactly).

    WCP: subtract 0.000-0.003" for a first-stage reduction, 0.015-0.020" for
    intakes and conveyors (pass a negative `extra`)."""
    target = belt_teeth * pitch_mm * MM
    d1, d2 = pulley_pd(t1, pitch_mm), pulley_pd(t2, pitch_mm)
    lo = abs(d2 - d1) / 2 + 1e-9
    hi = target
    if belt_length(t1, t2, lo, pitch_mm) > target:
        raise ValueError("belt too short for these pulleys")
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if belt_length(t1, t2, mid, pitch_mm) < target else (lo, mid)
    return (lo + hi) / 2 + extra


def belt_options(t1: int, t2: int, approx_cd: float, pitch_mm: float = 5, n: int = 2,
                 step: int = 5) -> list[tuple[int, float]]:
    """Belt sizes (teeth, center distance) closest to `approx_cd`.
    `step`: belts are usually stocked in 5-tooth steps; use 1 for any size."""
    ideal = belt_length(t1, t2, approx_cd, pitch_mm) / (pitch_mm * MM)
    base = int(round(ideal / step)) * step
    out = []
    for k in range(-n, n + 1):
        teeth = base + k * step
        try:
            out.append((teeth, round(belt_cd(t1, t2, teeth, pitch_mm), 4)))
        except ValueError:
            pass
    return out


def sprocket_pd(teeth: int, pitch: float = 0.25) -> float:
    """#25 chain pitch = 0.25", #35 = 0.375"."""
    return pitch / math.sin(math.pi / teeth)


def chain_cd(t1: int, t2: int, links: int, pitch: float = 0.25) -> float:
    """Center distance for a chain of `links` pitches (standard ANSI formula)."""
    a = links - (t1 + t2) / 2
    return pitch / 4 * (a + math.sqrt(a * a - 8 * ((t2 - t1) / (2 * math.pi)) ** 2))

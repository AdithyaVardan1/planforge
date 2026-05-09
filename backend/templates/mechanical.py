"""Mechanical engineering drawing primitives — mathematically exact geometry."""
import math


def bolt_hole_pattern(
    cx: float, cy: float, pcd: float, num_holes: int, hole_diameter: float, layer: str = "OUTLINE"
) -> list[dict]:
    """Evenly spaced bolt holes on a pitch circle diameter."""
    holes = []
    radius = pcd / 2
    for i in range(num_holes):
        angle = math.radians(i * 360 / num_holes)
        hx = cx + radius * math.cos(angle)
        hy = cy + radius * math.sin(angle)
        holes.append({"type": "CIRCLE", "layer": layer, "center": [hx, hy], "radius": hole_diameter / 2})
    return holes


def center_mark(cx: float, cy: float, size: float = 5, layer: str = "CENTERLINES") -> list[dict]:
    return [
        {"type": "LINE", "layer": layer, "start": [cx - size, cy], "end": [cx + size, cy]},
        {"type": "LINE", "layer": layer, "start": [cx, cy - size], "end": [cx, cy + size]},
    ]


def hatch_section(boundary: list[list[float]], pattern: str = "ANSI31", angle: float = 45) -> dict:
    return {
        "type": "HATCH", "layer": "HATCHING", "pattern": pattern,
        "boundary": boundary, "angle": angle, "scale": 1.0,
    }


def stepped_shaft_outline(origin_x: float, origin_y: float, steps: list[dict]) -> list[dict]:
    """Outline lines for a stepped shaft in elevation view.
    steps: [{"length": float, "diameter": float}, ...]
    """
    entities = []
    x = origin_x
    for step in steps:
        length = step["length"]
        r = step["diameter"] / 2
        entities.append({"type": "LINE", "layer": "OUTLINE", "start": [x, origin_y + r], "end": [x + length, origin_y + r]})
        entities.append({"type": "LINE", "layer": "OUTLINE", "start": [x, origin_y - r], "end": [x + length, origin_y - r]})
        x += length
    return entities


def involute_spur_gear(
    cx: float, cy: float,
    module: float, num_teeth: int,
    pressure_angle_deg: float = 20.0,
    layer: str = "OUTLINE",
) -> list[dict]:
    """
    Mathematically exact involute spur gear tooth profile.

    Key formulas:
      pitch_r    = m * N / 2
      base_r     = pitch_r * cos(α)
      inv(α)     = tan(α) - α          (involute function)
      half_tooth = π/(2N) + inv(α)     (half tooth angle at base circle)

    For a tooth centered at theta_c:
      Left  flank at param t: angle = (theta_c - half_tooth) + φ(t)
      Right flank at param t: angle = (theta_c + half_tooth) - φ(t)
      where φ(t) = t - atan(t) (increases as r increases → teeth narrow toward tip)

    Assembly order (CCW around each tooth):
      left flank root→tip | tip arc | reversed right flank tip→root | root gap arc
    """
    pa       = math.radians(pressure_angle_deg)
    pitch_r  = module * num_teeth / 2.0
    add_r    = pitch_r + module
    ded_r    = pitch_r - 1.25 * module
    base_r   = pitch_r * math.cos(pa)
    root_r   = max(ded_r, base_r * 0.98)

    tooth_angle = 2.0 * math.pi / num_teeth
    inv_pa      = math.tan(pa) - pa       # involute function at pressure angle

    # Half-tooth angle at base circle (standard derivation):
    #   at pitch circle, half-tooth = π/(2N)
    #   corrected to base circle: + inv(pa)
    half_tooth = math.pi / (2.0 * num_teeth) + inv_pa

    # Verify tooth fits (sanity: gap must be positive)
    gap_angle = tooth_angle - 2.0 * half_tooth
    if gap_angle <= 0:
        # Gear proportions impossible — clamp (shouldn't happen for N≥10)
        half_tooth = tooth_angle * 0.45

    # Involute parameter range: base circle → addendum circle
    t_min = 0.0
    t_max = math.sqrt(max(0.0, (add_r / base_r) ** 2 - 1.0))

    N_PTS = 16   # points per involute flank

    def arc_pts_fn(radius: float, a_start: float, a_end: float, n: int = 6):
        """Linear angle interpolation along a circle — handles CW (a_end < a_start)."""
        return [
            [round(cx + radius * math.cos(a_start + (a_end - a_start) * k / (n - 1)), 4),
             round(cy + radius * math.sin(a_start + (a_end - a_start) * k / (n - 1)), 4)]
            for k in range(n)
        ]

    entities: list[dict] = []

    # ── Reference circles ────────────────────────────────────────────────────
    entities.append({"type": "CIRCLE", "layer": layer,         "center": [cx, cy], "radius": round(add_r, 4)})
    entities.append({"type": "CIRCLE", "layer": "CENTERLINES", "center": [cx, cy], "radius": round(pitch_r, 4)})
    entities.append({"type": "CIRCLE", "layer": "HIDDEN",      "center": [cx, cy], "radius": round(ded_r, 4)})

    # ── Centerlines ──────────────────────────────────────────────────────────
    ext = add_r + module * 2
    entities += [
        {"type": "LINE", "layer": "CENTERLINES", "start": [round(cx - ext, 3), round(cy, 3)],
                                                  "end":   [round(cx + ext, 3), round(cy, 3)]},
        {"type": "LINE", "layer": "CENTERLINES", "start": [round(cx, 3), round(cy - ext, 3)],
                                                  "end":   [round(cx, 3), round(cy + ext, 3)]},
    ]

    # ── Tooth profiles ────────────────────────────────────────────────────────
    for i in range(num_teeth):
        theta_c      = i * tooth_angle
        left_offset  = theta_c - half_tooth   # left flank root angle (at base circle)
        right_offset = theta_c + half_tooth   # right flank root angle (at base circle)

        pts_l, pts_r = [], []
        for j in range(N_PTS):
            t   = t_min + (t_max - t_min) * j / (N_PTS - 1)
            r   = base_r * math.sqrt(1.0 + t * t)
            phi = t - math.atan(t)            # involute angle (increases with t)

            # Left flank: angles increase root→tip (CCW face of tooth)
            al = left_offset + phi
            pts_l.append([cx + r * math.cos(al), cy + r * math.sin(al)])

            # Right flank: angles decrease root→tip (CW face of tooth)
            ar = right_offset - phi
            pts_r.append([cx + r * math.cos(ar), cy + r * math.sin(ar)])

        # Tip arc: left tip → right tip
        # left tip angle < right tip angle → arc goes CCW (increasing angle)
        tip_l_ang = math.atan2(pts_l[-1][1] - cy, pts_l[-1][0] - cx)
        tip_r_ang = math.atan2(pts_r[-1][1] - cy, pts_r[-1][0] - cx)
        # tip_r_ang > tip_l_ang for a valid tooth
        tip_arc = arc_pts_fn(add_r, tip_l_ang, tip_r_ang, n=5)

        # Root arc: right root → next tooth left root
        # right root angle = right_offset = theta_c + half_tooth
        # next left root angle = (theta_c + tooth_angle) - half_tooth
        # span = tooth_angle - 2*half_tooth = gap_angle  (small CCW arc)
        root_r_ang   = right_offset                             # = theta_c + half_tooth
        root_end_ang = theta_c + tooth_angle - half_tooth       # next tooth left root
        root_arc = arc_pts_fn(base_r, root_r_ang, root_end_ang, n=4)

        # Assemble CCW: left flank (root→tip) | tip arc | right flank reversed (tip→root) | root arc
        tooth_pts = pts_l + tip_arc + list(reversed(pts_r)) + root_arc

        entities.append({
            "type": "LWPOLYLINE",
            "layer": layer,
            "points": [[round(p[0], 4), round(p[1], 4)] for p in tooth_pts],
            "closed": False,
            "linewidth": 0.3,
        })

    return entities

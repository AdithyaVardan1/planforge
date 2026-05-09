"""Civil engineering drawing primitives for reuse in templates."""


def room_rectangle(x: float, y: float, width: float, height: float, layer: str = "WALLS") -> dict:
    return {
        "type": "LWPOLYLINE",
        "layer": layer,
        "points": [[x, y], [x + width, y], [x + width, y + height], [x, y + height]],
        "closed": True,
        "linewidth": 0.5,
    }


def door_opening(x: float, y: float, width: float = 900, rotation: float = 0) -> list[dict]:
    """Returns line (opening) + arc (door swing)."""
    return [
        {"type": "LINE", "layer": "DOORS", "start": [x, y], "end": [x + width, y]},
        {
            "type": "ARC",
            "layer": "DOORS",
            "center": [x, y],
            "radius": width,
            "start_angle": 0,
            "end_angle": 90,
        },
    ]


def window_symbol(x: float, y: float, width: float = 1200, wall_thickness: float = 230) -> list[dict]:
    """Three lines representing a window in plan view."""
    return [
        {"type": "LINE", "layer": "WINDOWS", "start": [x, y], "end": [x + width, y]},
        {"type": "LINE", "layer": "WINDOWS", "start": [x, y + wall_thickness], "end": [x + width, y + wall_thickness]},
        {"type": "LINE", "layer": "WINDOWS", "start": [x + width / 2, y], "end": [x + width / 2, y + wall_thickness]},
    ]


def north_arrow(x: float, y: float, size: float = 500) -> list[dict]:
    """Simple north arrow for site plans."""
    return [
        {"type": "LINE", "layer": "ANNOTATIONS", "start": [x, y], "end": [x, y + size]},
        {"type": "LINE", "layer": "ANNOTATIONS", "start": [x, y + size], "end": [x - size * 0.2, y + size * 0.6]},
        {"type": "LINE", "layer": "ANNOTATIONS", "start": [x, y + size], "end": [x + size * 0.2, y + size * 0.6]},
        {"type": "TEXT", "layer": "ANNOTATIONS", "insert": [x - 100, y + size + 100], "text": "N", "height": 200},
    ]

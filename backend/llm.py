import json
import os
import math
from pathlib import Path
from json_repair import repair_json

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass


# ── Pass 1: Layout planner prompt ───────────────────────────────────────────
# Produces a compact spatial plan (rooms, sizes, positions) before any geometry.

LAYOUT_PROMPT = """
You are an engineering drawing layout planner. Output ONLY valid JSON.

Given a drawing request, produce a spatial plan that lists every element with its
position and size in millimeters. This plan will be handed to a geometry engine
to produce actual CAD entities.

Output format — civil example:
{
  "discipline": "civil",
  "title": "3-Bedroom Apartment Floor Plan",
  "scale": "1:100",
  "total_width_mm": 9000,
  "total_height_mm": 8000,
  "elements": [
    {"id": "ext_wall", "type": "wall", "x": 0, "y": 0, "width": 9000, "height": 8000, "thickness": 230, "label": "Exterior Wall"},
    {"id": "living", "type": "room", "x": 230, "y": 230, "width": 4500, "height": 3500, "label": "LIVING ROOM"},
    {"id": "kitchen", "type": "room", "x": 4730, "y": 230, "width": 4040, "height": 2000, "label": "KITCHEN"},
    {"id": "master_bed", "type": "room", "x": 230, "y": 3730, "width": 3500, "height": 4040, "label": "MASTER BEDROOM"},
    {"id": "master_bath", "type": "room", "x": 3730, "y": 5000, "width": 1800, "height": 2770, "label": "MASTER BATH"},
    {"id": "bed2", "type": "room", "x": 4730, "y": 2230, "width": 2000, "height": 2800, "label": "BEDROOM 2"},
    {"id": "bed3", "type": "room", "x": 6730, "y": 2230, "width": 2040, "height": 2800, "label": "BEDROOM 3"},
    {"id": "shared_bath", "type": "room", "x": 4730, "y": 5030, "width": 4040, "height": 2770, "label": "BATHROOM"},
    {"id": "foyer", "type": "room", "x": 3730, "y": 230, "width": 1000, "height": 3500, "label": "FOYER"},
    {"id": "door_main", "type": "door", "x": 4230, "y": 0, "width": 900, "wall": "south", "label": "Main Entry"},
    {"id": "door_master", "type": "door", "x": 230, "y": 3730, "width": 800, "wall": "south", "label": "Master Bedroom Door"},
    {"id": "win_living_1", "type": "window", "x": 500, "y": 0, "width": 1500, "wall": "south", "label": "Living Window 1"},
    {"id": "win_living_2", "type": "window", "x": 2200, "y": 0, "width": 1500, "wall": "south", "label": "Living Window 2"}
  ]
}

Output format — mechanical example:
{
  "discipline": "mechanical",
  "title": "Flange Plate Drawing",
  "scale": "1:1",
  "total_width_mm": 300,
  "total_height_mm": 300,
  "elements": [
    {"id": "flange", "type": "circle", "cx": 150, "cy": 150, "radius": 100, "label": "Flange OD"},
    {"id": "center_hole", "type": "circle", "cx": 150, "cy": 150, "radius": 40, "label": "Center Bore"},
    {"id": "bolt1", "type": "circle", "cx": 230, "cy": 150, "radius": 9, "label": "Bolt Hole"},
    {"id": "bolt2", "type": "circle", "cx": 70, "cy": 150, "radius": 9, "label": "Bolt Hole"},
    {"id": "bolt3", "type": "circle", "cx": 150, "cy": 230, "radius": 9, "label": "Bolt Hole"},
    {"id": "bolt4", "type": "circle", "cx": 150, "cy": 70, "radius": 9, "label": "Bolt Hole"}
  ]
}

Rules:
- ALL values must be real numbers
- Rooms must be internally consistent — adjacent rooms share walls (no gaps, no overlaps)
- Work out positions step by step before writing coordinates
- Include ALL elements mentioned in the request plus standard ones (title block, north arrow for site plans)
- Return valid JSON only
"""

# ── Pass 2: Geometry generator prompt ───────────────────────────────────────
# Takes the layout plan and produces the full DXF entity list.

GEOMETRY_PROMPT = """
You are a CAD geometry engine. Output ONLY valid JSON.

You will receive a spatial layout plan. Convert it into a complete DXF entity specification
using the exact coordinates from the plan. Every element in the plan must become one or more
DXF entities.

## Output format

{
  "title": "...",
  "discipline": "civil",
  "scale_note": "Scale: 1:100",
  "drawing_units": "mm",
  "layers": [
    {"name": "WALLS", "color_index": 7, "linetype": "CONTINUOUS"},
    {"name": "DOORS", "color_index": 4, "linetype": "CONTINUOUS"},
    {"name": "WINDOWS", "color_index": 3, "linetype": "CONTINUOUS"},
    {"name": "DIMENSIONS", "color_index": 2, "linetype": "CONTINUOUS"},
    {"name": "CENTERLINES", "color_index": 1, "linetype": "CENTER"},
    {"name": "ANNOTATIONS", "color_index": 5, "linetype": "CONTINUOUS"},
    {"name": "HATCHING", "color_index": 8, "linetype": "CONTINUOUS"},
    {"name": "OUTLINE", "color_index": 7, "linetype": "CONTINUOUS"}
  ],
  "entities": [ ... ],
  "dimensions": [ ... ],
  "annotations": [
    {"type": "TITLE_BLOCK", "title": "...", "drawn_by": "PlanForge AI", "scale": "1:100", "date": "auto"}
  ],
  "blocks": []
}

## Entity types available

LINE:        {"type": "LINE", "layer": "WALLS", "start": [x1,y1], "end": [x2,y2]}
LWPOLYLINE:  {"type": "LWPOLYLINE", "layer": "WALLS", "points": [[x,y],...], "closed": true, "linewidth": 0.5}
RECTANGLE:   {"type": "RECTANGLE", "layer": "WALLS", "corner": [x,y], "width": w, "height": h}
CIRCLE:      {"type": "CIRCLE", "layer": "OUTLINE", "center": [cx,cy], "radius": r}
ARC:         {"type": "ARC", "layer": "DOORS", "center": [cx,cy], "radius": r, "start_angle": 0, "end_angle": 90}
TEXT:        {"type": "TEXT", "layer": "ANNOTATIONS", "insert": [x,y], "text": "LABEL", "height": 200}

## Dimension types available

LINEAR:   {"type": "LINEAR", "layer": "DIMENSIONS", "p1": [x1,y1], "p2": [x2,y2], "base": [bx,by]}
ALIGNED:  {"type": "ALIGNED", "layer": "DIMENSIONS", "p1": [x1,y1], "p2": [x2,y2], "distance": 500}
DIAMETER: {"type": "DIAMETER", "layer": "DIMENSIONS", "center": [cx,cy], "radius": r, "angle": 45}
RADIUS:   {"type": "RADIUS", "layer": "DIMENSIONS", "center": [cx,cy], "radius": r, "angle": 45}

## Civil engineering conventions
- Exterior wall: LWPOLYLINE on WALLS layer, linewidth 0.5, closed=true
- Interior wall: LINE or LWPOLYLINE on WALLS layer
- Door opening: gap in wall LINE + ARC for door swing (radius = door width, 90 degrees)
- Window: RECTANGLE on WINDOWS layer across the wall thickness
- Room label: TEXT at room center on ANNOTATIONS layer, height 200
- Dimensions: overall width + height + each room's key dimension on DIMENSIONS layer, base offset 600 outside the drawing
- Centerlines extend 200mm past geometry on each side

## Mechanical engineering conventions
- Main outline: LWPOLYLINE or CIRCLE on OUTLINE layer
- Centerlines: LINE on CENTERLINES layer, extending 5mm past each feature
- Hidden features: LINE on HIDDEN layer
- Dimensions: every feature dimensioned; diameter dims for circles; overall dims outside
- Hatch section cuts: HATCH with ANSI31 pattern on HATCHING layer

## Hard rules
- ALL coordinate values must be real numbers — no symbolic names
- Every room/feature from the layout plan must appear as entities
- Include at minimum: overall LINEAR dimensions for width and height
- Return valid JSON only — no comments, no trailing commas, no markdown
"""


# ── JSON helpers ─────────────────────────────────────────────────────────────

def _parse_json(raw: str) -> dict:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    repaired = repair_json(raw, return_objects=True)
    if isinstance(repaired, dict):
        return repaired
    raise ValueError(f"Cannot parse JSON. Output starts with: {raw[:300]}")


# ── Geometric validation ─────────────────────────────────────────────────────

def _validate_spec(spec: dict) -> list[str]:
    """Return a list of problems found in the spec (empty = OK)."""
    problems = []
    entities = spec.get("entities", [])

    if len(entities) < 5:
        problems.append(f"Too few entities: {len(entities)} (minimum 5 expected)")

    for i, ent in enumerate(entities):
        etype = ent.get("type", "?")
        try:
            if etype == "LINE":
                for coord in ent.get("start", []) + ent.get("end", []):
                    if not isinstance(coord, (int, float)):
                        problems.append(f"Entity {i} LINE has non-numeric coord: {coord}")
            elif etype in ("CIRCLE", "ARC"):
                r = ent.get("radius", 0)
                if not isinstance(r, (int, float)) or r <= 0:
                    problems.append(f"Entity {i} {etype} has invalid radius: {r}")
                for coord in ent.get("center", []):
                    if not isinstance(coord, (int, float)):
                        problems.append(f"Entity {i} {etype} has non-numeric center coord: {coord}")
            elif etype == "RECTANGLE":
                w, h = ent.get("width", 0), ent.get("height", 0)
                if not isinstance(w, (int, float)) or w <= 0:
                    problems.append(f"Entity {i} RECTANGLE has invalid width: {w}")
                if not isinstance(h, (int, float)) or h <= 0:
                    problems.append(f"Entity {i} RECTANGLE has invalid height: {h}")
            elif etype == "LWPOLYLINE":
                pts = ent.get("points", [])
                if len(pts) < 2:
                    problems.append(f"Entity {i} LWPOLYLINE has fewer than 2 points")
                for pt in pts:
                    for coord in pt:
                        if not isinstance(coord, (int, float)):
                            problems.append(f"Entity {i} LWPOLYLINE has non-numeric point: {coord}")
        except Exception as e:
            problems.append(f"Entity {i} validation error: {e}")

    return problems


# ── Claude provider ──────────────────────────────────────────────────────────

def _call_claude(system: str, user: str, max_tokens: int = 16000) -> str:
    import anthropic
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return msg.content[0].text


def _parse_with_claude(prompt: str, discipline: str) -> dict:
    user = f"Discipline: {discipline}\n\nDrawing request: {prompt}"

    # Pass 1 — layout plan
    layout_raw = _call_claude(LAYOUT_PROMPT, user, max_tokens=4096)
    layout = _parse_json(layout_raw)

    # Pass 2 — geometry from layout
    geometry_user = (
        f"Discipline: {discipline}\n"
        f"Original request: {prompt}\n\n"
        f"Spatial layout plan to convert to DXF entities:\n"
        f"{json.dumps(layout, indent=2)}"
    )
    geometry_raw = _call_claude(GEOMETRY_PROMPT, geometry_user, max_tokens=16000)
    return _parse_json(geometry_raw)


# ── Gemini provider ──────────────────────────────────────────────────────────

_GEMINI_MODELS = [
    "gemini-3.1-pro",
    "gemini-3.1-pro-preview",
    "gemini-2.5-pro",
    "gemini-2.5-flash",
    "gemini-2.0-pro-exp",
]


def _call_gemini(system: str, user: str, max_tokens: int = 65536) -> str:
    from google import genai
    from google.genai import types
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    client = genai.Client(api_key=api_key)

    last_exc = None
    for model_id in _GEMINI_MODELS:
        try:
            response = client.models.generate_content(
                model=model_id,
                contents=user,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    max_output_tokens=max_tokens,
                    temperature=0.1,
                ),
            )
            return response.text
        except Exception as exc:
            last_exc = exc
            if "not found" in str(exc).lower() or "404" in str(exc):
                continue
            raise
    raise RuntimeError(f"All Gemini models failed. Last error: {last_exc}")


def _parse_with_gemini(prompt: str, discipline: str) -> dict:
    user = f"Discipline: {discipline}\n\nDrawing request: {prompt}"

    # Pass 1 — layout plan
    layout_raw = _call_gemini(LAYOUT_PROMPT, user, max_tokens=4096)
    layout = _parse_json(layout_raw)

    # Pass 2 — geometry from layout
    geometry_user = (
        f"Discipline: {discipline}\n"
        f"Original request: {prompt}\n\n"
        f"Spatial layout plan to convert to DXF entities:\n"
        f"{json.dumps(layout, indent=2)}"
    )
    geometry_raw = _call_gemini(GEOMETRY_PROMPT, geometry_user, max_tokens=65536)
    return _parse_json(geometry_raw)


# ── Public API ───────────────────────────────────────────────────────────────

MAX_RETRIES = 2

def parse_drawing_spec(prompt: str, discipline: str, provider: str = "claude") -> dict:
    """Two-pass generation with geometric validation and auto-retry."""
    fn = _parse_with_gemini if provider == "gemini" else _parse_with_claude
    last_exc = None

    for attempt in range(MAX_RETRIES + 1):
        try:
            spec = fn(prompt, discipline)
            problems = _validate_spec(spec)
            if problems:
                # Log but don't fail — partial drawings are still useful
                print(f"[validate] attempt {attempt+1} issues: {problems[:3]}")
                if len(problems) > 3 and attempt < MAX_RETRIES:
                    raise ValueError(f"Spec has {len(problems)} geometry problems: {problems[0]}")
            return spec
        except Exception as exc:
            last_exc = exc
            print(f"[generate] attempt {attempt+1} failed: {exc}")
            if attempt == MAX_RETRIES:
                break

    raise last_exc


def available_providers() -> list[dict]:
    providers = []
    if os.environ.get("ANTHROPIC_API_KEY"):
        providers.append({"id": "claude", "name": "Claude Sonnet 4", "available": True})
    else:
        providers.append({"id": "claude", "name": "Claude Sonnet 4", "available": False})

    if os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
        providers.append({"id": "gemini", "name": "Gemini 3.1 Pro", "available": True})
    else:
        providers.append({"id": "gemini", "name": "Gemini 3.1 Pro", "available": False})

    return providers

import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import uuid
from schemas import GenerateRequest
from llm import parse_drawing_spec, available_providers
from generator import generate_dxf, generate_svg_preview

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("planforge")

app = FastAPI(title="PlanForge API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

dxf_cache: dict[str, bytes] = {}


@app.post("/generate")
async def generate(req: GenerateRequest):
    log.info(f"[generate] provider={req.provider} discipline={req.discipline} prompt={req.prompt[:80]!r}")

    try:
        spec = parse_drawing_spec(req.prompt, req.discipline, req.provider)
    except Exception as e:
        log.error(f"[generate] spec parse failed: {e}")
        raise HTTPException(status_code=422, detail=f"Could not parse drawing spec: {str(e)}")

    try:
        dxf_bytes = generate_dxf(spec)
        svg_preview = generate_svg_preview(spec)
    except Exception as e:
        log.error(f"[generate] DXF generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"DXF generation failed: {str(e)}")

    token = str(uuid.uuid4())
    dxf_cache[token] = dxf_bytes
    filename = f"{spec.get('title', 'drawing').lower().replace(' ', '_')}.dxf"

    entity_count = len(spec.get("entities", []))
    log.info(f"[generate] OK — {entity_count} entities, token={token[:8]}")

    return {
        "filename": filename,
        "preview_svg": svg_preview,
        "download_token": token,
        "provider": req.provider,
        "spec_summary": {
            "entity_count": entity_count,
            "layer_count": len(spec.get("layers", [])),
            "dimension_count": len(spec.get("dimensions", [])),
            "title": spec.get("title"),
        },
    }


@app.get("/download/{token}")
async def download(token: str):
    if token not in dxf_cache:
        raise HTTPException(status_code=404, detail="File not found or expired")
    dxf_bytes = dxf_cache[token]
    return Response(
        content=dxf_bytes,
        media_type="application/dxf",
        headers={"Content-Disposition": "attachment; filename=planforge_drawing.dxf"},
    )


@app.get("/providers")
async def get_providers():
    return {"providers": available_providers()}


@app.get("/examples")
async def get_examples():
    return {
        "civil": [
            "A 3-bedroom apartment floor plan, 80 sqm. Living room in the center, master bedroom with attached bathroom, two other bedrooms sharing a bathroom, kitchen connected to living room, entrance foyer.",
            "Road cross-section showing a 7m carriageway with 1.5m footpaths on both sides, 200mm sub-base, 150mm base course, 40mm wearing course, kerb stones, and side drains.",
            "Site layout plan for a 30m x 20m plot with a 2-car parking area, 3m boundary setback on all sides, main gate on the south side, garden area in the rear.",
            "Staircase plan and section: 10 risers at 175mm height, 250mm tread width, 1.2m width, with handrail indicated on both sides.",
            "Retaining wall cross-section: 3m high RC retaining wall, 400mm thick base, 250mm stem, with footing, drainage hole, and soil layers labeled.",
        ],
        "mechanical": [
            "Flange plate drawing: 200mm diameter, 12mm thick, with 4 bolt holes of 18mm diameter on a 160mm PCD, center hole 80mm diameter.",
            "Spur gear tooth profile: 20 teeth, module 4, pressure angle 20 degrees, pitch diameter 80mm, with centerline and key dimension callouts.",
            "Shaft drawing: stepped shaft, 400mm total length. Left end 40mm diameter for 100mm, then 50mm diameter for 200mm, then 35mm diameter for 100mm. Keyway on the 50mm section.",
            "Bracket drawing: L-shaped bracket, 150mm horizontal leg and 100mm vertical leg, both 8mm thick, with 4 mounting holes of 10mm diameter.",
            "Pipe elbow: 90-degree elbow, 50mm nominal bore, 5mm wall thickness, with centerline, bend radius 75mm, and end-to-end dimensions.",
        ],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

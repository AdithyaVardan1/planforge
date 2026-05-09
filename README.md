# PlanForge — Text to CAD DXF Generator

Describe any engineering drawing in plain English and download a professional DXF file — openable in AutoCAD, FreeCAD, LibreCAD, nanoCAD, and any DXF-compatible tool.

## Supported Drawing Types

**Civil Engineering**
- Floor plans and apartment layouts
- Road cross-sections
- Site layout plans
- Staircase plans and sections
- Retaining wall cross-sections

**Mechanical Engineering**
- Flange and plate drawings
- Gear tooth profiles
- Stepped shaft drawings
- Bracket and structural shapes
- Pipe fittings and elbows

## Installation

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Configuration

Set API keys — you need at least one. Create `backend/.env`:

```
# Claude (Anthropic) — https://console.anthropic.com
ANTHROPIC_API_KEY=sk-ant-...

# Gemini (Google) — https://aistudio.google.com/apikey
GEMINI_API_KEY=AIza...
```

Or export them as environment variables before running:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
export GEMINI_API_KEY=AIza...
```

The UI will show each provider as selectable only when its key is present. You can configure both and switch between them per-generation.

## Running

### Option A — single script

```bash
chmod +x start.sh
./start.sh
```

### Option B — manually

```bash
# Terminal 1 — backend
cd backend
.venv/bin/uvicorn main:app --reload

# Terminal 2 — frontend
cd frontend
npm run dev
```

Open **http://localhost:5173** in your browser.

## How It Works

1. User types a natural language description and selects Civil or Mechanical
2. The backend sends the prompt to Claude (`claude-sonnet-4-20250514`) with a strict system prompt that returns structured JSON
3. `generator.py` renders that JSON into a proper DXF using `ezdxf` — layers, dimensions, title block, all correct
4. A live SVG preview is shown in the browser via ezdxf's drawing addon
5. User clicks **DOWNLOAD DXF** to save the file

## Compatibility

Generated DXF files (R2010 format) open in:
- AutoCAD 2010 and later
- FreeCAD
- LibreCAD
- nanoCAD
- BricsCAD
- DraftSight
- Any DXF R2010-compatible viewer

## Future Work (v2)

- 3D DXF entities (ezdxf supports these)
- PDF export via ezdxf matplotlib backend
- Image-to-DXF (upload a sketch)
- DWG conversion via ODA File Converter
- User accounts and drawing history
- Revit/BIM format export

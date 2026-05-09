import { useEffect, useState } from "react"

const API_BASE = "http://localhost:8000"

const FALLBACK = {
  civil: [
    "A 3-bedroom apartment floor plan, 80 sqm. Living room in the center, master bedroom with attached bathroom, two other bedrooms sharing a bathroom, kitchen connected to living room, entrance foyer.",
    "Road cross-section: 7m carriageway with 1.5m footpaths on both sides, 200mm sub-base, 150mm base course, 40mm wearing course, kerb stones, and side drains.",
    "Staircase plan and section: 10 risers at 175mm height, 250mm tread width, 1.2m width, with handrail indicated on both sides.",
  ],
  mechanical: [
    "Flange plate: 200mm diameter, 12mm thick, with 4 bolt holes of 18mm diameter on a 160mm PCD, center hole 80mm diameter.",
    "Stepped shaft, 400mm total length. Left end 40mm diameter for 100mm, then 50mm diameter for 200mm, then 35mm diameter for 100mm. Keyway on the 50mm section.",
    "L-shaped bracket, 150mm horizontal leg and 100mm vertical leg, both 8mm thick, with 4 mounting holes of 10mm diameter.",
  ],
}

export default function ExamplePrompts({ discipline, onSelect }) {
  const [examples, setExamples] = useState(FALLBACK)

  useEffect(() => {
    fetch(`${API_BASE}/examples`)
      .then((r) => r.json())
      .then((data) => setExamples(data))
      .catch(() => {})
  }, [])

  const list = (examples[discipline] || []).slice(0, 4)

  return (
    <div className="examples-section">
      <div className="examples-label">EXAMPLE PROMPTS — click to use</div>
      <div className="examples-grid">
        {list.map((ex, i) => (
          <button
            key={i}
            className="example-card"
            onClick={() => onSelect(ex)}
            title={ex}
          >
            {ex.length > 120 ? ex.slice(0, 118) + "…" : ex}
          </button>
        ))}
      </div>
    </div>
  )
}

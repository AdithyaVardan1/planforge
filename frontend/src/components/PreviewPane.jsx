import { useState } from "react"

const ZOOM_STEPS = [0.5, 0.75, 1, 1.25, 1.5, 2, 2.5, 3]

export default function PreviewPane({ svgContent }) {
  const [zoomIndex, setZoomIndex] = useState(2)

  const zoom = ZOOM_STEPS[zoomIndex]

  function zoomIn() {
    setZoomIndex((i) => Math.min(i + 1, ZOOM_STEPS.length - 1))
  }

  function zoomOut() {
    setZoomIndex((i) => Math.max(i - 1, 0))
  }

  function zoomReset() {
    setZoomIndex(2)
  }

  return (
    <div className="preview-pane">
      <div className="preview-header">
        <span>DRAWING PREVIEW</span>
        <div className="zoom-controls">
          <button className="zoom-btn" onClick={zoomOut} title="Zoom out">−</button>
          <span className="zoom-level" onClick={zoomReset} style={{ cursor: "pointer" }} title="Reset zoom">
            {Math.round(zoom * 100)}%
          </span>
          <button className="zoom-btn" onClick={zoomIn} title="Zoom in">+</button>
        </div>
      </div>

      <div className="preview-viewport">
        {svgContent ? (
          <div
            className="svg-wrapper"
            style={{ transform: `scale(${zoom})` }}
            dangerouslySetInnerHTML={{ __html: svgContent }}
          />
        ) : (
          <div className="preview-placeholder">
            <BlueprintIcon />
            <span>Preview not available</span>
            <span style={{ fontSize: "0.75rem" }}>Open the downloaded DXF in your CAD tool</span>
          </div>
        )}
      </div>
    </div>
  )
}

function BlueprintIcon() {
  return (
    <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1">
      <rect x="3" y="3" width="18" height="18" rx="1" />
      <line x1="7" y1="7" x2="17" y2="7" />
      <line x1="7" y1="10" x2="14" y2="10" />
      <line x1="7" y1="13" x2="17" y2="13" />
      <line x1="7" y1="16" x2="11" y2="16" />
    </svg>
  )
}

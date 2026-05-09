const PLACEHOLDERS = {
  civil:
    "Describe your drawing...\ne.g. 'A 3-bedroom apartment floor plan, 80 sqm. Living room in center, master bedroom with attached bathroom, kitchen connected to living room, entrance foyer.'",
  mechanical:
    "Describe your drawing...\ne.g. 'A flange plate, 200mm diameter, 12mm thick, with 4 bolt holes of 18mm diameter on a 160mm PCD, center hole 80mm diameter.'",
}

export default function PromptInput({ value, onChange, onSubmit, loading, discipline }) {
  function handleKeyDown(e) {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      onSubmit()
    }
  }

  return (
    <div className="prompt-section">
      <label className="prompt-label" htmlFor="drawing-prompt">
        DRAWING DESCRIPTION
      </label>
      <textarea
        id="drawing-prompt"
        className="prompt-textarea"
        rows={6}
        placeholder={PLACEHOLDERS[discipline]}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={loading}
      />
      <button
        className="generate-btn"
        onClick={onSubmit}
        disabled={loading || !value.trim()}
      >
        {loading ? (
          <>
            <div className="spinner" style={{ width: 14, height: 14 }} />
            GENERATING...
          </>
        ) : (
          <>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
            </svg>
            GENERATE DXF
          </>
        )}
      </button>
      <div style={{ textAlign: "right", marginTop: "0.4rem", fontFamily: "var(--mono)", fontSize: "0.68rem", color: "var(--text-dim)" }}>
        Ctrl+Enter to generate
      </div>
    </div>
  )
}

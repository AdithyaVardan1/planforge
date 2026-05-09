import { useEffect, useState } from "react"

const API_BASE = "http://localhost:8000"

const PROVIDER_META = {
  claude: {
    label: "Claude Sonnet 4",
    sublabel: "Anthropic",
    icon: ClaudeIcon,
    accentVar: "--accent-claude",
  },
  gemini: {
    label: "Gemini 3.1 Pro",
    sublabel: "Google",
    icon: GeminiIcon,
    accentVar: "--accent-gemini",
  },
}

export default function ProviderSelector({ value, onChange }) {
  const [availability, setAvailability] = useState({ claude: true, gemini: true })

  useEffect(() => {
    fetch(`${API_BASE}/providers`)
      .then((r) => r.json())
      .then((data) => {
        const map = {}
        for (const p of data.providers) map[p.id] = p.available
        setAvailability(map)
        // If current selection has no key, switch to first available
        if (!map[value]) {
          const first = data.providers.find((p) => p.available)
          if (first) onChange(first.id)
        }
      })
      .catch(() => {})
  }, [])

  return (
    <div className="provider-row">
      <span className="provider-label">AI ENGINE</span>
      <div className="provider-pills">
        {Object.entries(PROVIDER_META).map(([id, meta]) => {
          const available = availability[id] !== false
          const Icon = meta.icon
          return (
            <button
              key={id}
              className={`provider-pill provider-pill--${id} ${value === id ? "active" : ""} ${!available ? "locked" : ""}`}
              onClick={() => available && onChange(id)}
              title={!available ? `Set ${id === "claude" ? "ANTHROPIC_API_KEY" : "GEMINI_API_KEY"} to enable` : undefined}
            >
              <Icon />
              <span className="provider-pill__name">{meta.label}</span>
              <span className="provider-pill__sub">{meta.sublabel}</span>
              {!available && <span className="provider-pill__badge">NO KEY</span>}
            </button>
          )
        })}
      </div>
    </div>
  )
}

function ClaudeIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 14H9V8h2v8zm4 0h-2V8h2v8z"/>
    </svg>
  )
}

function GeminiIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 2L9.5 9.5 2 12l7.5 2.5L12 22l2.5-7.5L22 12l-7.5-2.5z"/>
    </svg>
  )
}

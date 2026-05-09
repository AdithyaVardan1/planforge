export default function TypeSelector({ value, onChange }) {
  return (
    <div className="type-selector">
      <button
        className={`type-btn ${value === "civil" ? "active" : ""}`}
        onClick={() => onChange("civil")}
      >
        <FloorPlanIcon />
        CIVIL ENGINEERING
      </button>
      <button
        className={`type-btn ${value === "mechanical" ? "active" : ""}`}
        onClick={() => onChange("mechanical")}
      >
        <GearIcon />
        MECHANICAL ENGINEERING
      </button>
    </div>
  )
}

function FloorPlanIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
      <rect x="3" y="3" width="18" height="18" rx="1" />
      <line x1="3" y1="10" x2="12" y2="10" />
      <line x1="12" y1="10" x2="12" y2="21" />
      <line x1="12" y1="3" x2="12" y2="10" />
      <line x1="12" y1="16" x2="21" y2="16" />
    </svg>
  )
}

function GearIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
      <circle cx="12" cy="12" r="3" />
      <path d="M12 2v2M12 20v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M2 12h2M20 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42" />
    </svg>
  )
}

export default function DownloadButton({ onClick, filename }) {
  return (
    <div className="download-section">
      <button className="download-btn" onClick={onClick}>
        <span style={{ display: "flex", alignItems: "center", gap: "0.6rem" }}>
          <DownloadIcon />
          DOWNLOAD DXF
        </span>
        <span style={{ fontSize: "0.75rem", opacity: 0.7 }}>{filename}</span>
      </button>
      <p className="download-compat">
        Opens in AutoCAD · FreeCAD · LibreCAD · nanoCAD · BricsCAD · DraftSight
      </p>
    </div>
  )
}

function DownloadIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
      <polyline points="7 10 12 15 17 10" />
      <line x1="12" y1="15" x2="12" y2="3" />
    </svg>
  )
}

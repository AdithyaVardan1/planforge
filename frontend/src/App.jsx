import { useState } from "react"
import PromptInput from "./components/PromptInput"
import TypeSelector from "./components/TypeSelector"
import ProviderSelector from "./components/ProviderSelector"
import PreviewPane from "./components/PreviewPane"
import DownloadButton from "./components/DownloadButton"
import ExamplePrompts from "./components/ExamplePrompts"

const API_BASE = "http://localhost:8000"

export default function App() {
  const [discipline, setDiscipline] = useState("civil")
  const [provider, setProvider] = useState("claude")
  const [prompt, setPrompt] = useState("")
  const [state, setState] = useState("idle")
  const [genStage, setGenStage] = useState(0)
  const [result, setResult] = useState(null)
  const [error, setError] = useState("")

  async function handleGenerate() {
    if (!prompt.trim()) return
    setState("generating")
    setGenStage(0)
    setError("")
    setResult(null)

    // Cycle stage labels to give user feedback during the two-pass generation
    const stageTimer = setInterval(() => {
      setGenStage(s => Math.min(s + 1, 2))
    }, 4000)

    try {
      const res = await fetch(`${API_BASE}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt, discipline, units: "mm", provider }),
      })
      clearInterval(stageTimer)
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || "Generation failed")
      }
      const data = await res.json()
      setResult(data)
      setState("done")
    } catch (e) {
      clearInterval(stageTimer)
      setError(e.message)
      setState("error")
    }
  }

  function handleDownload() {
    if (!result) return
    window.location.href = `${API_BASE}/download/${result.download_token}`
  }

  function handleReset() {
    setState("idle")
    setResult(null)
    setError("")
  }

  const model = provider === "gemini" ? "Gemini 3.1 Pro" : "Claude Sonnet 4"
  const genStages = [
    `[1/2] ${model} planning layout and room positions...`,
    `[2/2] ${model} generating DXF geometry from layout...`,
    `Rendering entities and building DXF file...`,
  ]
  const generatingLabel = genStages[genStage]

  return (
    <div className="app-container">
      <header>
        <div className="logo">
          <span className="logo-bracket">[</span>
          PlanForge
          <span className="logo-bracket">]</span>
        </div>
        <p className="tagline">
          Text → AutoCAD DXF · Describe any engineering drawing in plain English.
        </p>
      </header>

      <main>
        <div className="selectors-row">
          <TypeSelector value={discipline} onChange={setDiscipline} />
          <ProviderSelector value={provider} onChange={setProvider} />
        </div>

        {state === "idle" && (
          <ExamplePrompts discipline={discipline} onSelect={setPrompt} />
        )}

        <PromptInput
          value={prompt}
          onChange={setPrompt}
          onSubmit={handleGenerate}
          loading={state === "generating"}
          discipline={discipline}
          provider={provider}
        />

        {state === "generating" && (
          <div className="generating-status">
            <div className="spinner" />
            <span>{generatingLabel}</span>
          </div>
        )}

        {state === "error" && (
          <div className="error-box">Error: {error}</div>
        )}

        {state === "done" && result && (
          <>
            <div className="result-meta">
              <span>{result.spec_summary.title}</span>
              <span>{result.spec_summary.entity_count} entities</span>
              <span>{result.spec_summary.layer_count} layers</span>
              <span>{result.spec_summary.dimension_count} dimensions</span>
              <span className={`result-meta__provider result-meta__provider--${result.provider}`}>
                via {result.provider === "gemini" ? "Gemini 3.1 Pro" : "Claude Sonnet 4"}
              </span>
            </div>

            <PreviewPane svgContent={result.preview_svg} />

            <DownloadButton onClick={handleDownload} filename={result.filename} />

            <button className="btn-secondary" onClick={handleReset}>
              ← GENERATE ANOTHER
            </button>
          </>
        )}
      </main>

      <footer>
        <p>Opens in AutoCAD · FreeCAD · LibreCAD · nanoCAD · Any DXF viewer</p>
      </footer>
    </div>
  )
}

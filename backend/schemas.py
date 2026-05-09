from pydantic import BaseModel
from typing import Literal, Optional


class GenerateRequest(BaseModel):
    prompt: str
    discipline: Literal["civil", "mechanical"]
    units: Literal["mm", "m"] = "mm"
    provider: Literal["claude", "gemini"] = "claude"


class GenerateResponse(BaseModel):
    filename: str
    preview_svg: str
    download_token: str


class DrawingSpec(BaseModel):
    """Structured drawing spec returned by the LLM provider."""
    title: str
    discipline: str
    scale_note: str
    layers: list[dict]
    entities: list[dict]
    dimensions: list[dict]
    annotations: list[dict]

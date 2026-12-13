# app/schemas.py
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10000)


class AnalyzeLLMOutput(BaseModel):
    """Схема того, что обязана вернуть LLM (валидируем ответ модели)."""
    summary: str
    keywords: list[str] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    summary: str
    keywords: list[str]
    model: str | None = None
    tokens_used: dict[str, int] | None = None


class HealthResponse(BaseModel):
    status: str
    llm_configured: bool
    routers: list[str]

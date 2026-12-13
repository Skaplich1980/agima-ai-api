# app/routes.py
from fastapi import APIRouter, HTTPException, Request
from pydantic import ValidationError

from app.schemas import (
    AnalyzeLLMOutput,
    AnalyzeRequest,
    AnalyzeResponse,
    HealthResponse,
)
from core.llm_client import LLMClient

router = APIRouter()

ANALYZE_SYSTEM_PROMPT = (
    "You are a text analysis assistant. "
    'Return ONLY a JSON object: {"summary": "<1-2 sentences>", "keywords": ["..."]}. '
    "No markdown, no commentary."
)


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    settings = request.app.state.settings
    return HealthResponse(
        status="ok",
        llm_configured=settings.llm_available,
        routers=[r["name"] for r in settings.routers_config],
    )


@router.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(payload: AnalyzeRequest, request: Request) -> AnalyzeResponse:
    # Зависимости берём из app.state (заполняется в create_app) — удобно подменять в тестах
    llm: LLMClient = request.app.state.llm
    result = await llm.chat(
        system_prompt=ANALYZE_SYSTEM_PROMPT,
        user_prompt=payload.text,
        temperature=0.2,
        max_tokens=500,
        json_kind="object",
    )
    if not result.success:
        raise HTTPException(status_code=503, detail=result.error_message)
    try:
        parsed = AnalyzeLLMOutput.model_validate(result.data)
    except ValidationError as exc:
        raise HTTPException(
            status_code=502, detail=f"LLM вернул невалидную структуру: {exc.errors()[:3]}"
        )
    return AnalyzeResponse(
        **parsed.model_dump(), model=result.model, tokens_used=result.tokens_used
    )

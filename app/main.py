# app/main.py
"""App factory. Запуск: uvicorn app.main:create_app --factory --reload"""
from pathlib import Path

from fastapi import FastAPI

from app.routes import router
from core.config import Settings
from core.llm_client import LLMClient
from core.logger_setup import create_run_directory, setup_agent_logger


def create_app(
    settings: Settings | None = None,
    log_dir: Path = Path("logs"),
) -> FastAPI:
    # Параметры инъектируются — в тестах передаём Settings(_env_file=None) и tmp_path
    settings = settings or Settings()
    run_paths = create_run_directory(log_dir)
    logger = setup_agent_logger("api", "api", "llm-client", run_paths, settings.log_level)

    app = FastAPI(title="AGIMA AI API", version="0.1.0")
    app.state.settings = settings
    app.state.llm = LLMClient(settings, logger)
    app.state.run_paths = run_paths
    app.include_router(router)
    return app

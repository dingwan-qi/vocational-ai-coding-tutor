import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    app_env: str = "development"
    llm_mode: str = "mock"
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.3

    @property
    def effective_llm_mode(self) -> str:
        if self.llm_mode.lower() == "real" and self.llm_api_key:
            return "real"
        return "mock"


def _float_env(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except ValueError:
        return default


def get_settings() -> Settings:
    return Settings(
        app_env=os.getenv("APP_ENV", "development"),
        llm_mode=os.getenv("LLM_MODE", "mock").lower(),
        llm_api_key=os.getenv("LLM_API_KEY", ""),
        llm_base_url=os.getenv("LLM_BASE_URL", "").rstrip("/"),
        llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini") or "gpt-4o-mini",
        llm_temperature=_float_env("LLM_TEMPERATURE", 0.3),
    )


@lru_cache(maxsize=1)
def get_project_root() -> Path:
    return ROOT_DIR

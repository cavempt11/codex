"""Configuration helpers for the Temu JP product analyzer."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    temu_api_key: str
    openai_api_key: str
    temu_api_url: str = "https://api.data-provider.com/v1/temu/market/search"
    openai_model: str = "gpt-4o"
    target_site: str = "JP"
    min_rating: float = 3.5
    max_rating: float = 4.2
    max_weight_g: float = 1000
    min_weekly_sales: int = 100
    keywords: list[str] = field(
        default_factory=lambda: ["収納便利", "便利グッズ", "キッチン収納"]
    )


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def load_settings() -> Settings:
    """Load runtime settings from environment variables."""

    return Settings(
        temu_api_key=_required_env("TEMU_API_KEY"),
        openai_api_key=_required_env("OPENAI_API_KEY"),
        temu_api_url=os.getenv(
            "TEMU_API_URL", "https://api.data-provider.com/v1/temu/market/search"
        ),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o"),
    )

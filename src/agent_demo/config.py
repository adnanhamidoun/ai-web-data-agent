from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class AzureOpenAISettings:
    api_key: str
    endpoint: str
    api_version: str
    deployment: str

    @property
    def provider(self) -> str:
        return f"azure/{self.deployment}"


@dataclass(frozen=True)
class BrowserSettings:
    headless: bool = True
    viewport_width: int = 1440
    viewport_height: int = 1000
    use_undetected: bool = True


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def load_azure_settings() -> AzureOpenAISettings:
    load_dotenv()

    api_key = os.getenv("AZURE_OPENAI_API_KEY") or os.getenv("AZURE_API_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT") or os.getenv("AZURE_API_BASE")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION") or os.getenv("AZURE_API_VERSION")
    deployment = os.getenv("AZURE_OPENAI_GPT4O_DEPLOYMENT", "gpt-4o")

    missing = []
    if not api_key:
        missing.append("AZURE_OPENAI_API_KEY")
    if not endpoint:
        missing.append("AZURE_OPENAI_ENDPOINT")
    if not api_version:
        missing.append("AZURE_OPENAI_API_VERSION")
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(f"Faltan variables en .env: {joined}")

    return AzureOpenAISettings(
        api_key=api_key,
        endpoint=endpoint,
        api_version=api_version,
        deployment=deployment,
    )


def load_browser_settings() -> BrowserSettings:
    load_dotenv()

    return BrowserSettings(
        headless=_env_bool("BROWSER_HEADLESS", True),
        viewport_width=int(os.getenv("BROWSER_VIEWPORT_WIDTH", "1440")),
        viewport_height=int(os.getenv("BROWSER_VIEWPORT_HEIGHT", "1000")),
        use_undetected=_env_bool("BROWSER_USE_UNDETECTED", True),
    )

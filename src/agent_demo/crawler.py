from __future__ import annotations

import json
from typing import Any

from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig, LLMConfig
from crawl4ai.extraction_strategy import LLMExtractionStrategy

from .config import AzureOpenAISettings, BrowserSettings, load_azure_settings, load_browser_settings
from .schemas import PartidoLaLiga


MARCA_CALENDAR_URL = "https://www.marca.com/futbol/primera-division/calendario.html"

LALIGA_JORNADA_37_INSTRUCTION = (
    "Busca en la página la tabla del calendario y extrae EXCLUSIVAMENTE los 10 partidos "
    "que pertenecen a la Jornada 37 de la Liga Española de Fútbol. Ignora clasificaciones, "
    "publicidad y otras jornadas."
)


def build_browser_config(settings: BrowserSettings) -> BrowserConfig:
    return BrowserConfig(
        browser_type="chromium",
        headless=settings.headless,
        verbose=True,
        enable_stealth=True,
        viewport_width=settings.viewport_width,
        viewport_height=settings.viewport_height,
    )


def build_run_config(azure: AzureOpenAISettings) -> CrawlerRunConfig:
    return CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        flatten_shadow_dom=True,
        extraction_strategy=LLMExtractionStrategy(
            llm_config=LLMConfig(
                provider=azure.provider,
                api_token=azure.api_key,
                base_url=azure.endpoint,
            ),
            schema=PartidoLaLiga.model_json_schema(),
            extraction_type="schema",
            instruction=LALIGA_JORNADA_37_INSTRUCTION,
        ),
    )


async def extract_laliga_jornada_37(
    url: str = MARCA_CALENDAR_URL,
    azure: AzureOpenAISettings | None = None,
    browser: BrowserSettings | None = None,
) -> list[dict[str, Any]]:
    azure_settings = azure or load_azure_settings()
    browser_settings = browser or load_browser_settings()

    async with AsyncWebCrawler(config=build_browser_config(browser_settings)) as crawler:
        result = await crawler.arun(
            url=url,
            config=build_run_config(azure_settings),
        )

    if not result.extracted_content:
        return []

    data = json.loads(result.extracted_content)
    return data if isinstance(data, list) else [data]


from __future__ import annotations

import base64
from dataclasses import dataclass

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CacheMode,
    CrawlerRunConfig,
    UndetectedAdapter,
)
from crawl4ai.async_crawler_strategy import AsyncPlaywrightCrawlerStrategy

from .config import BrowserSettings, load_browser_settings
from .intent_compiler import IntentSpec


NOISE_TAGS = [
    "script",
    "style",
    "noscript",
    "svg",
    "canvas",
    "iframe",
    "nav",
    "footer",
    "aside",
]


@dataclass(frozen=True)
class NavigationSnapshot:
    requested_url: str
    final_url: str
    status_code: int | None
    success: bool
    markdown: str
    cleaned_html_chars: int
    markdown_chars: int
    screenshot_base64: str | None
    technologies: list[str]
    error_message: str | None = None

    @property
    def screenshot_bytes(self) -> bytes | None:
        if not self.screenshot_base64:
            return None
        return base64.b64decode(self.screenshot_base64)


def build_navigation_browser_config(settings: BrowserSettings) -> BrowserConfig:
    return BrowserConfig(
        browser_type="chromium",
        headless=settings.headless,
        verbose=True,
        # Patchright already applies its own stealth layer. For standard Chromium,
        # Crawl4AI applies playwright-stealth when this is enabled.
        enable_stealth=not settings.use_undetected,
        viewport_width=settings.viewport_width,
        viewport_height=settings.viewport_height,
        user_agent_mode="random",
        java_script_enabled=True,
        ignore_https_errors=True,
    )


def build_navigation_run_config() -> CrawlerRunConfig:
    return CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        wait_until="domcontentloaded",
        page_timeout=60000,
        delay_before_return_html=1.0,
        simulate_user=True,
        override_navigator=True,
        magic=True,
        flatten_shadow_dom=True,
        remove_overlay_elements=True,
        remove_consent_popups=True,
        excluded_tags=NOISE_TAGS,
        remove_forms=True,
        exclude_all_images=True,
        exclude_social_media_links=True,
        exclude_external_images=True,
        only_text=False,
        screenshot=True,
        screenshot_wait_for=0.5,
        force_viewport_screenshot=True,
        verbose=True,
    )


def _extract_markdown(result) -> str:
    markdown = getattr(result, "markdown", None)
    if markdown is None:
        return ""
    return (
        getattr(markdown, "fit_markdown", None)
        or getattr(markdown, "raw_markdown", None)
        or str(markdown)
        or ""
    )


def _build_crawler(settings: BrowserSettings, config: BrowserConfig) -> AsyncWebCrawler:
    if not settings.use_undetected:
        return AsyncWebCrawler(config=config)

    strategy = AsyncPlaywrightCrawlerStrategy(
        browser_config=config,
        browser_adapter=UndetectedAdapter(),
    )
    return AsyncWebCrawler(config=config, crawler_strategy=strategy)


async def navigate_intent(
    intent: IntentSpec,
    browser: BrowserSettings | None = None,
) -> NavigationSnapshot:
    settings = browser or load_browser_settings()
    browser_config = build_navigation_browser_config(settings)
    run_config = build_navigation_run_config()

    technologies = [
        "Patchright undetected adapter" if settings.use_undetected else "Chromium + playwright-stealth",
        "JavaScript rendering",
        "Shadow DOM flattening",
        "Cookie/overlay cleanup",
        "HTML distillation to Markdown",
        "Viewport screenshot",
    ]

    async with _build_crawler(settings, browser_config) as crawler:
        result = await crawler.arun(
            url=intent.start_url,
            config=run_config,
        )

    markdown = _extract_markdown(result)
    final_url = getattr(result, "redirected_url", None) or getattr(result, "url", None) or intent.start_url
    cleaned_html = getattr(result, "cleaned_html", None) or ""

    return NavigationSnapshot(
        requested_url=intent.start_url,
        final_url=final_url,
        status_code=getattr(result, "status_code", None),
        success=bool(getattr(result, "success", False)),
        markdown=markdown,
        cleaned_html_chars=len(cleaned_html),
        markdown_chars=len(markdown),
        screenshot_base64=getattr(result, "screenshot", None),
        technologies=technologies,
        error_message=getattr(result, "error_message", None),
    )

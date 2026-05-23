from __future__ import annotations

import argparse
import asyncio
import json

from .crawler import MARCA_CALENDAR_URL, extract_laliga_jornada_37


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ejecuta la demo de scraping visual con Crawl4AI.")
    parser.add_argument(
        "--url",
        default=MARCA_CALENDAR_URL,
        help="URL del calendario a analizar.",
    )
    return parser.parse_args()


async def main_async() -> None:
    args = parse_args()
    print("Arrancando demo de agente visual con Crawl4AI...")
    data = await extract_laliga_jornada_37(url=args.url)
    print(json.dumps(data, indent=2, ensure_ascii=False))


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()


"""Crawl API documentation pages for Restful-Booker and JSONPlaceholder using Crawl4AI.

Run manually whenever you want to refresh the local API documentation snapshots:
    .venv\\Scripts\\python.exe scripts\\crawl_api_docs.py
"""

import asyncio
from pathlib import Path
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs" / "crawled"

TARGETS = [
    {
        "name": "restful_booker_home",
        "url": "https://restful-booker.herokuapp.com/",
        "wait_for": None,
        "delay": 1.0,
    },
    {
        "name": "restful_booker_apidoc",
        "url": "https://restful-booker.herokuapp.com/apidoc/index.html",
        "wait_for": (
            "js:() => document.body && "
            "!document.body.innerText.trim().startsWith('Loading') && "
            "document.body.innerText.length > 500"
        ),
        "delay": 4.0,
    },
    {
        "name": "jsonplaceholder_home",
        "url": "https://jsonplaceholder.typicode.com/",
        "wait_for": None,
        "delay": 1.0,
    },
    {
        "name": "dummyjson_auth",
        "url": "https://dummyjson.com/docs/auth",
        "wait_for": None,
        "delay": 2.0,
    },
    {
        "name": "dummyjson_products",
        "url": "https://dummyjson.com/docs/products",
        "wait_for": None,
        "delay": 2.0,
    },
]


async def crawl_all() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    browser_cfg = BrowserConfig(headless=True, verbose=False)

    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        for target in TARGETS:
            run_cfg = CrawlerRunConfig(
                verbose=False,
                wait_until="networkidle",
                delay_before_return_html=target["delay"],
                wait_for=target["wait_for"],
            )
            result = await crawler.arun(url=target["url"], config=run_cfg)
            if result.success and result.markdown:
                out_file = DOCS_DIR / f"{target['name']}.md"
                out_file.write_text(str(result.markdown), encoding="utf-8")
                print(f"[OK] {target['name']} ({result.status_code}) -> {out_file} ({len(result.markdown)} chars)")
            else:
                print(f"[FAIL] {target['name']} -> {result.error_message}")


if __name__ == "__main__":
    asyncio.run(crawl_all())

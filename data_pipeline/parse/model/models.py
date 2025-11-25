from typing import Protocol, List, Dict, Any, Optional
from enum import Enum
import asyncio
import logging
from playwright.async_api import Page, Browser, async_playwright


class SCRAPING_PROVIDERS(Enum):
    MYNTRA_PRODUCT = "myntra_product"
    AMAZON_LOP = "amazon_lop"
    AMAZON_PRODUCT = "amazon_product"


class ScraperFunction(Protocol):
    async def __call__(self, page: Page, url: str | List[str], **kwargs) -> Dict[str, Any]: ...


class BrowserDriver:
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.playwright = None

    async def __aenter__(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=False)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def scrape(self, scraper_func: ScraperFunction, url: str | List[str], **kwargs) -> Dict[str, Any]:
        if not self.browser:
            raise RuntimeError("Browser not initialized. Use 'async with' context manager.")

        page = await self.browser.new_page()
        try:
            return await scraper_func(page, url, **kwargs)
        finally:
            await page.close()

    async def parallel_scrape(
        self, scraper_func: ScraperFunction, urls: List[str], batch_size: int = 5, **kwargs
    ) -> List[Dict[str, Any]]:
        if not self.browser:
            raise RuntimeError("Browser not initialized. Use 'async with' context manager.")

        results = []
        for i in range(0, len(urls), batch_size):
            batch_urls = urls[i : i + batch_size]
            pages = []
            try:
                # Create pages for this batch
                pages = await asyncio.gather(*[self.browser.new_page() for _ in batch_urls])

                # Run scraping tasks in parallel
                batch_results = await asyncio.gather(
                    *[scraper_func(page, url, **kwargs) for page, url in zip(pages, batch_urls)]
                )

                results.extend(batch_results)

            except Exception as e:
                # Log error but continue with other batches
                logging.error(f"Error in parallel scraping batch: {str(e)}")
                raise
            finally:
                # Always close pages
                await asyncio.gather(*[page.close() for page in pages])

        return results

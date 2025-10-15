from playwright.async_api import Page
from typing import Dict, Any
from .parse import ScrapingConfig

config = ScrapingConfig(wait_for="#productTitle", url_pattern="{url}", timeout=30000)  # Direct URL for product


async def scrape(page: Page, **kwargs) -> Dict[str, Any]:
    """Scrape product details from Amazon product page."""
    await page.wait_for_selector(config.wait_for, timeout=config.timeout)

    # Get basic product details
    title = await page.locator("#productTitle").text_content()

    # Get price (handle different price selectors)
    price = None
    price_selectors = ["#priceblock_ourprice", "#priceblock_dealprice", ".a-price .a-offscreen"]
    for selector in price_selectors:
        price_elem = await page.query_selector(selector)
        if price_elem:
            price = await price_elem.text_content()
            break

    # Get additional data
    rating = await page.locator("#acrPopover").get_attribute("title")
    description = await page.locator("#productDescription").text_content()

    return {
        "title": title.strip() if title else "",
        "price": price.strip() if price else None,
        "url": page.url,
        "website": "amazon",
        "additional_data": {"rating": rating, "description": description.strip() if description else ""},
    }

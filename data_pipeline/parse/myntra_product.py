from playwright.async_api import Page
from typing import Dict, Any


async def scrape(page: Page, **kwargs) -> Dict[str, Any]:
    """Scrape product details from Myntra product page."""
    # Wait for title
    await page.wait_for_selector("h1.pdp-title", timeout=30000)

    # Get product details
    title = await page.locator("h1.pdp-title").text_content()
    price = await page.locator(".pdp-price strong").text_content()

    # Get additional data
    brand = await page.locator(".pdp-title .brand-name").text_content()
    description = await page.locator(".pdp-product-description").text_content()

    return {
        "title": title.strip() if title else "",
        "price": price.strip() if price else None,
        "url": page.url,
        "website": "myntra",
        "additional_data": {
            "brand": brand.strip() if brand else "",
            "description": description.strip() if description else "",
        },
    }

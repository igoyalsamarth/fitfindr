from playwright.async_api import Page
from typing import Dict, Any, List
from .parse import ScrapingConfig

config = ScrapingConfig(wait_for=".s-result-list", url_pattern="https://www.amazon.in/s?k={query}", timeout=30000)


async def scrape(page: Page, **kwargs) -> Dict[str, Any]:
    """Scrape search results from Amazon."""
    await page.wait_for_selector(config.wait_for, timeout=config.timeout)

    # Get all product cards
    products = []
    cards = await page.query_selector_all('[data-component-type="s-search-result"]')

    # Get only first 5 products
    for card in cards[:5]:
        try:
            # Get product link and title
            title_elem = await card.query_selector("h2 .a-link-normal")
            title = await title_elem.text_content() if title_elem else ""
            url = await title_elem.get_attribute("href") if title_elem else ""

            # Get price
            price_elem = await card.query_selector(".a-price .a-offscreen")
            price = await price_elem.text_content() if price_elem else None

            # Get rating if available
            rating_elem = await card.query_selector(".a-icon-star-small")
            rating = await rating_elem.text_content() if rating_elem else None

            if title and url:
                products.append(
                    {
                        "title": title.strip(),
                        "price": price.strip() if price else None,
                        "url": f"https://www.amazon.in{url}" if url.startswith("/") else url,
                        "website": "amazon",
                        "additional_data": {"rating": rating.strip() if rating else None},
                    }
                )
        except Exception as e:
            continue

    # Get total results count if available
    total_results = 0
    try:
        results_text = await page.locator(".s-result-count").text_content()
        total_results = int(results_text.split(" ")[0].replace(",", ""))
    except:
        pass

    return {"products": products, "total_results": total_results, "page": 1, "source_url": page.url}

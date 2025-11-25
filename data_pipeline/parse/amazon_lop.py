from playwright.async_api import Page
from typing import Dict, Any, List
import re
import logging
from urllib.parse import quote_plus
from data_pipeline.parse.model.amazon_model import AmazonSearchResult


async def scrape(page: Page, url: str | List[str], **kwargs) -> Dict[str, Any]:
    """Scrape search results from Amazon and return top 5 non-sponsored product URLs."""
    # Navigate to search URL if provided
    if isinstance(url, list):
        # Construct search query from list of terms
        search_query = " ".join(url)
        search_url = f"https://www.amazon.in/s?k={quote_plus(search_query)}"
    else:
        search_url = url

    # Navigate to the search page
    await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)

    # Wait for search results to load
    await page.wait_for_selector('[data-component-type="s-search-result"]', timeout=30000)

    # Get all product cards
    cards = await page.query_selector_all('div[data-component-type="s-search-result"][role="listitem"]')

    product_urls = []

    for card in cards:
        try:
            # Check if this is a sponsored product
            sponsored_label = await card.query_selector(".puis-sponsored-label-text")
            if sponsored_label:
                # Skip sponsored products
                continue

            # Get product link
            link_elem = await card.query_selector('a.a-link-normal[href*="/dp/"]')
            if not link_elem:
                continue

            href = await link_elem.get_attribute("href")
            if not href:
                continue

            # Extract the product URL and ensure it's absolute
            base_url = "https://www.amazon.in"
            full_url = href if href.startswith("http") else f"{base_url}{href}"

            # Extract URL up to /dp/{productId}/
            match = re.search(r"(.*\/dp\/[A-Z0-9]+)\/", full_url)
            if match:
                product_url = f"{match.group(1)}/"
            else:
                product_url = full_url

            if product_url and product_url not in product_urls:
                product_urls.append(product_url)

                # Only collect top 5 non-sponsored products
                if len(product_urls) >= 5:
                    break

        except Exception as e:
            # Continue processing other products if one fails
            logging.debug(f"Error processing product card: {e}")
            continue

    # Validate data before returning
    result_data = {"source_url": product_urls}
    try:
        validated_result = AmazonSearchResult(**result_data)
        return validated_result.model_dump()
    except Exception as e:
        logging.error(f"Data validation failed for Amazon search results: {e}")
        logging.error(f"Data: {result_data}")
        raise ValueError(f"Invalid data structure for AmazonSearchResult: {e}") from e

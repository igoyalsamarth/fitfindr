from playwright.async_api import Page
from typing import Dict, Any, List
import logging
from data_pipeline.parse.model.myntra_model import MyntraProductData


async def scrape(page: Page, url: str, **kwargs) -> Dict[str, Any]:
    """Scrape product details from Myntra product page."""
    try:
        # Navigate with longer timeout and different wait strategy
        await page.goto(url, timeout=60000, wait_until="domcontentloaded")

        # Add a small delay to let dynamic content load
        await page.wait_for_timeout(2000)

        # Wait for key elements
        await page.wait_for_selector(".pdp-title", timeout=10000)

        # Click "See More" if it exists
        try:
            await page.wait_for_selector(".index-showMoreText", timeout=5000)
            await page.click(".index-showMoreText")
            # Small delay to let expanded content load
            await page.wait_for_timeout(1000)
        except Exception:
            # If "See More" button doesn't exist, continue with extraction
            logging.debug('No "See More" button found, continuing with extraction')

        # Extract product details
        brand_elem = page.locator(".pdp-title")
        brand = await brand_elem.text_content() if await brand_elem.count() > 0 else None

        title_elem = page.locator(".pdp-name")
        title = await title_elem.text_content() if await title_elem.count() > 0 else None

        # Try the first price format with a shorter timeout
        price_text = ""
        mrp_text = ""

        try:
            # Check if elements exist first
            price_elem = page.locator(".pdp-price strong").first
            mrp_elem = page.locator(".pdp-mrp s").first

            # Only try to get text content if elements exist
            if await price_elem.is_visible():
                price_text = (await price_elem.text_content()) or ""

            if await mrp_elem.is_visible():
                mrp_text = (await mrp_elem.text_content()) or ""

        except Exception:
            logging.debug("Could not find price/MRP in standard format, trying alternative...")

        # If either price or MRP is not found, try the alternative format
        if not price_text or not mrp_text:
            try:
                # Try to find the alternative price element
                alternative_price_elem = page.locator(".pdp-price strong").first
                if await alternative_price_elem.is_visible():
                    alternative_text = await alternative_price_elem.text_content()
                    if alternative_text:
                        price_text = alternative_text
                        mrp_text = alternative_text  # Use the same value for both price and MRP

            except Exception:
                logging.debug("Could not find price in alternative format")

        price = price_text.replace("₹", "").replace(" ", "").strip() if price_text else ""
        mrp = mrp_text.replace("₹", "").replace(" ", "").strip() if mrp_text else ""

        # Extract features and keywords from product description
        features_keywords = await page.evaluate(
            """() => {
            const descriptionContent = document.querySelector('.pdp-product-description-content');
            if (!descriptionContent) return { features: [], keywords: [] };

            const keywords = [];
            const features = [];

            // Find all ul elements
            const uls = descriptionContent.querySelectorAll('ul');
            if (uls.length >= 2) {
                // First ul contains keywords
                const firstUl = uls[0];
                if (firstUl) {
                    const keywordItems = firstUl.querySelectorAll('li');
                    keywords.push(...Array.from(keywordItems).map(li => li.textContent?.trim() || ''));
                }

                // Second ul contains features
                const secondUl = uls[1];
                if (secondUl) {
                    const featureItems = secondUl.querySelectorAll('li');
                    features.push(...Array.from(featureItems).map(li => li.textContent?.trim() || ''));
                }
            }

            // If no features were found in ULs, try to extract from product description
            if (features.length === 0) {
                const productDesc = descriptionContent.textContent?.trim();
                if (productDesc) {
                    // Split description into sentences and filter out empty ones
                    const sentences = productDesc.split(/[.!]/).map(s => s.trim()).filter(Boolean);
                    features.push(...sentences);
                }
            }

            return { features, keywords };
        }"""
        )

        features: List[str] = features_keywords.get("features", [])
        keywords: List[str] = features_keywords.get("keywords", [])

        # Extract specifications
        specifications = await page.evaluate(
            """() => {
            const specs = {};
            const rows = document.querySelectorAll('.index-row');
            rows.forEach(row => {
                const key = row.querySelector('.index-rowKey')?.textContent?.trim();
                const value = row.querySelector('.index-rowValue')?.textContent?.trim();
                if (key && value) {
                    // For Fabrics, split by comma to get array of fabric types
                    if (key === 'Fabrics') {
                        specs[key] = value.split(',').map(fabric => fabric.trim()).join(',');
                    } else {
                        specs[key] = value;
                    }
                }
            });
            return specs;
        }"""
        )

        # Extract image URLs from the image-grid-container
        images = await page.evaluate(
            """() => {
            // First try to find images within the image-grid-container
            const container = document.querySelector('.image-grid-container.common-clearfix');
            if (container) {
                const imageElements = container.querySelectorAll('.image-grid-image');
                return Array.from(imageElements).map(img => {
                    // Extract URL from background-image style
                    const style = window.getComputedStyle(img);
                    const bgImage = style.backgroundImage;
                    // Remove url() and quotes from the background-image value
                    return bgImage.replace(/^url\\(['"](.+)['"]\\)$/, '$1');
                }).filter(Boolean);
            }

            // Fallback to other selectors if container not found
            const fallback1 = document.querySelectorAll('.im');
            const fallbackElements = fallback1.length > 0 ? fallback1 : document.querySelectorAll('.image-grid-image');
            return Array.from(fallbackElements).map(img => img.src).filter(Boolean);
        }"""
        )

        image_urls: List[str] = images if images else []

        # Transform specifications into the required format
        fabrics_str = specifications.get("Fabrics", "")
        fabric_type_list = [f.strip() for f in fabrics_str.split(",") if f.strip()] if fabrics_str else []

        transformed_specs = {
            "features": features,
            "fabricType": fabric_type_list,
            "fit": [specifications.get("Fit", "")] if specifications.get("Fit") else [],
            "neckline": [specifications.get("Neck", "")] if specifications.get("Neck") else [],
            "occasion": [specifications.get("Occasions", "")] if specifications.get("Occasions") else [],
            "pattern": [specifications.get("Patterns", "")] if specifications.get("Patterns") else [],
            "patternType": (
                [specifications.get("Print or Pattern Types", "")]
                if specifications.get("Print or Pattern Types")
                else []
            ),
            "length": [specifications.get("Length", "")] if specifications.get("Length") else [],
            "sleeveType": ([specifications.get("Sleeve Length", "")] if specifications.get("Sleeve Length") else []),
            "sustainable": ([specifications.get("Sustainable", "")] if specifications.get("Sustainable") else []),
            "washCare": ([specifications.get("Wash Care", "")] if specifications.get("Wash Care") else []),
            "weaveType": ([specifications.get("Weave Type", "")] if specifications.get("Weave Type") else []),
            "productDetails": {
                "quantity": (specifications.get("Multipack Set") or specifications.get("Number of Items") or "1"),
            },
        }

        result_data = {
            "title": title.strip() if title else "",
            "brand": brand.strip() if brand else "",
            "price": price.strip() if price else "",
            "mrp": mrp.strip() if mrp else "",
            "imageUrls": image_urls,
            "specifications": transformed_specs,
            "url": url,
            "keywords": keywords,
        }

        # Validate data before returning
        try:
            validated_result = MyntraProductData(**result_data)
            return validated_result.model_dump()
        except Exception as validation_error:
            logging.error(f"Data validation failed for Myntra product: {validation_error}")
            logging.error(f"Data: {result_data}")
            raise ValueError(f"Invalid data structure for MyntraProductData: {validation_error}") from validation_error

    except Exception as error:
        logging.error(f"Error scraping Myntra product: {error}")
        raise

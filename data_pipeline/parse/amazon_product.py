from playwright.async_api import Page
from typing import Dict, Any, List
import logging
from data_pipeline.parse.model.amazon_model import AmazonProductData


async def scrape(page: Page, url: str | List[str], **kwargs) -> Dict[str, Any]:
    """
    Scrape product details from Amazon product page.

    Note: This function accepts str | List[str] for type compatibility,
    but in the actual flow, only single URLs (str) are passed via parallel_scrape.
    The list handling is kept for type safety but should not be used.
    """
    # In the actual flow, parallel_scrape passes individual URLs (strings)
    # This check is here for type safety, but the list branch should not be used
    if isinstance(url, list):
        raise ValueError("List of URLs not supported. Use parallel_scrape with individual URLs instead.")

    # Scrape a single product page
    return await scrape_single_product(page, url)


async def scrape_single_product(page: Page, url: str) -> Dict[str, Any]:
    """Scrape a single Amazon product page."""
    await page.goto(url, wait_until="domcontentloaded", timeout=30000)
    await page.wait_for_timeout(2000)  # Let dynamic content load

    product_details = await page.evaluate(
        """() => {
        const getTextContent = (selector) => {
            const element = document.querySelector(selector);
            return element?.textContent?.trim() || '';
        };
        
        // Extract features from bullet points
        const features = Array.from(document.querySelectorAll('ul.a-unordered-list.a-vertical.a-spacing-small > li span.a-list-item'))
            .map(span => span.textContent?.trim())
            .filter(text => text);
        
        // Get product details from technical specifications
        const detailsMap = new Map();
        document.querySelectorAll('#productDetails_techSpec_section_1 tr, #detailBullets_feature_div li').forEach(row => {
            const label = row.querySelector('th, .a-text-bold')?.textContent?.trim().replace(/[:\\n]/g, '') || '';
            const value = row.querySelector('td, .a-text-bold + span')?.textContent?.trim() || '';
            if (label && value) {
                detailsMap.set(label.toLowerCase(), value);
            }
        });
        
        // Helper function to extract product fact detail
        const extractProductFact = (factName) => {
            return Array.from(document.querySelectorAll('.product-facts-detail .a-fixed-left-grid-inner'))
                .filter(grid => {
                    const leftCol = grid.querySelector('.a-col-left .a-color-base');
                    return leftCol?.textContent?.trim() === factName;
                })
                .map(grid => {
                    const rightCol = grid.querySelector('.a-col-right .a-color-base');
                    return rightCol?.textContent?.trim() || '';
                })
                .filter(val => val);
        };
        
        // Extract product details
        const extractProductDetail = (detailName) => {
            const elements = Array.from(document.querySelectorAll('li .a-list-item'))
                .filter(item => {
                    const bold = item.querySelector('.a-text-bold');
                    return bold?.textContent?.trim().includes(detailName);
                });
            
            if (detailName === 'Manufacturer') {
                const second = elements[1]?.querySelector('span:not(.a-text-bold)')?.textContent?.trim();
                return second || elements[0]?.querySelector('span:not(.a-text-bold)')?.textContent?.trim() || '';
            }
            
            return elements[0]?.querySelector('span:not(.a-text-bold)')?.textContent?.trim() || '';
        };
        
        return {
            title: getTextContent('#productTitle'),
            price: getTextContent('.a-price-whole').replace(/,/g, ''),
            mrp: getTextContent('.a-price.a-text-price[data-a-strike="true"] .a-offscreen').replace(/^₹/, '').replace(/,/g, ''),
            imageUrls: Array.from(document.querySelectorAll('ul[aria-label="Image thumbnails"] img'))
                .map(img => img.getAttribute('src') || '')
                .filter(url => url !== ''),
            specifications: {
                features: features,
                fabricType: extractProductFact('Material composition'),
                fit: extractProductFact('Fit type'),
                sleeveType: extractProductFact('Sleeve type'),
                pattern: extractProductFact('Pattern'),
                collarStyle: extractProductFact('Collar style'),
                length: extractProductFact('Length'),
                productDetails: {
                    styleId: extractProductDetail('Item model number'),
                    countryOfOrigin: extractProductDetail('Country of Origin'),
                    genericName: extractProductDetail('Generic Name'),
                    manufacturer: extractProductDetail('Manufacturer')
                }
            }
        };
    }"""
    )

    result_data = {**product_details, "url": url}

    # Validate data before returning
    try:
        validated_result = AmazonProductData(**result_data)
        return validated_result.model_dump()
    except Exception as validation_error:
        logging.error(f"Data validation failed for Amazon product: {validation_error}")
        logging.error(f"Data: {result_data}")
        raise ValueError(f"Invalid data structure for AmazonProductData: {validation_error}") from validation_error

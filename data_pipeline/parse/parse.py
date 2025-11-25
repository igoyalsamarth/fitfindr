from typing import Dict, Any
import logging
from importlib import import_module
from data_pipeline.parse.model.amazon_model import AmazonSearchResult, AmazonProductData, AmazonProducts
from data_pipeline.parse.model.myntra_model import MyntraProductData
from data_pipeline.parse.model.models import BrowserDriver


class ParseData:
    def __init__(self):
        # Load all scrapers directly
        myntra_module = import_module("data_pipeline.parse.myntra_product")
        amazon_lop_module = import_module("data_pipeline.parse.amazon_lop")
        amazon_product_module = import_module("data_pipeline.parse.amazon_product")

        self.myntra_scraper = myntra_module.scrape
        self.amazon_search = amazon_lop_module.scrape
        self.amazon_product = amazon_product_module.scrape

    async def parse(self, starting_url: str) -> Dict[str, Any]:
        try:
            async with BrowserDriver() as driver:

                myntra_product_data = await driver.scrape(self.myntra_scraper, starting_url)
                myntra_product = MyntraProductData(**myntra_product_data)

                amazon_search_lop_data = await driver.scrape(
                    self.amazon_search, [myntra_product.brand, myntra_product.title]
                )
                amazon_search_lop = AmazonSearchResult(**amazon_search_lop_data)

                # Scrape Amazon products in parallel using multiple tabs
                amazon_products_data = await driver.parallel_scrape(
                    self.amazon_product, amazon_search_lop.source_url, batch_size=5  # Process 5 products at a time
                )
                amazon_products = AmazonProducts(
                    products=[AmazonProductData(**product_data) for product_data in amazon_products_data]
                )

                return {"myntra": myntra_product.model_dump(), "amazon": amazon_products.model_dump()}

        except Exception as e:
            logging.error(f"Error during scraping: {str(e)}")
            return {"error": str(e)}

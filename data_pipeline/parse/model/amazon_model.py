from typing import List
from pydantic import BaseModel


class ProductDetails(BaseModel):
    styleId: str
    countryOfOrigin: str
    genericName: str
    manufacturer: str


class Specifications(BaseModel):
    features: List[str]
    fabricType: List[str]
    fit: List[str]
    sleeveType: List[str]
    pattern: List[str]
    collarStyle: List[str]
    length: List[str]
    productDetails: ProductDetails


class AmazonProductData(BaseModel):
    title: str
    price: str
    mrp: str
    imageUrls: List[str]
    specifications: Specifications
    url: str


class AmazonProducts(BaseModel):
    products: List[AmazonProductData]


class AmazonSearchResult(BaseModel):
    source_url: List[str]

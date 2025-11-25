from typing import List, Optional
from pydantic import BaseModel, Field


class ProductDetails(BaseModel):
    styleId: str = Field(default="")
    countryOfOrigin: str = Field(default="")
    genericName: str = Field(default="")
    manufacturer: str = Field(default="")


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

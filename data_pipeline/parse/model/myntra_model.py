from typing import List
from pydantic import BaseModel


class ProductDetails(BaseModel):
    quantity: str


class Specifications(BaseModel):
    features: List[str]
    fabricType: List[str]
    fit: List[str]
    neckline: List[str]
    occasion: List[str]
    pattern: List[str]
    patternType: List[str]
    length: List[str]
    sleeveType: List[str]
    sustainable: List[str]
    washCare: List[str]
    weaveType: List[str]
    productDetails: ProductDetails


class MyntraProductData(BaseModel):
    brand: str
    title: str
    price: str
    mrp: str
    imageUrls: List[str]
    specifications: Specifications
    keywords: List[str]
    url: str

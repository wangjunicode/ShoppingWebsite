"""Product schemas"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class ProductImageSchema(BaseModel):
    """Product image schema"""
    id: Optional[int] = None
    url: str
    sort_order: int = 0
    
    class Config:
        from_attributes = True


class ProductSpecSchema(BaseModel):
    """Product specification schema"""
    id: Optional[int] = None
    name: str = Field(..., max_length=50)
    value: str = Field(..., max_length=50)
    price_adjustment: float = 0
    stock: int = 0
    
    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    """Base product schema"""
    name: str = Field(..., min_length=1, max_length=200)
    price: float = Field(..., gt=0)
    original_price: Optional[float] = None
    stock: int = Field(default=0, ge=0)
    description: Optional[str] = Field(None, max_length=500)
    detail_html: Optional[str] = None


class ProductCreate(ProductBase):
    """Product creation schema"""
    category_id: int
    images: List[ProductImageSchema] = []
    specs: List[ProductSpecSchema] = []


class ProductUpdate(BaseModel):
    """Product update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    category_id: Optional[int] = None
    price: Optional[float] = Field(None, gt=0)
    original_price: Optional[float] = None
    stock: Optional[int] = Field(None, ge=0)
    description: Optional[str] = Field(None, max_length=500)
    detail_html: Optional[str] = None
    is_on_sale: Optional[bool] = None
    images: Optional[List[ProductImageSchema]] = None
    specs: Optional[List[ProductSpecSchema]] = None


class ProductListResponse(BaseModel):
    """Product list item response"""
    id: int
    category_id: int
    name: str
    price: float
    original_price: Optional[float]
    stock: int
    sales: int
    description: Optional[str]
    is_on_sale: bool
    image: Optional[str]  # First image URL
    created_at: datetime
    
    class Config:
        from_attributes = True


class ProductDetailResponse(ProductBase):
    """Product detail response"""
    id: int
    category_id: int
    sales: int
    is_on_sale: bool
    created_at: datetime
    images: List[ProductImageSchema]
    specs: List[ProductSpecSchema]
    
    class Config:
        from_attributes = True


class ProductPageResponse(BaseModel):
    """Paginated product list response"""
    items: List[ProductListResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

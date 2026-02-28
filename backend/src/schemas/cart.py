"""Cart schemas"""
from typing import Optional, List
from pydantic import BaseModel, Field


class CartItemAdd(BaseModel):
    """Add item to cart"""
    product_id: int
    spec_id: Optional[int] = None
    quantity: int = Field(default=1, ge=1)


class CartItemUpdate(BaseModel):
    """Update cart item quantity"""
    quantity: int = Field(..., ge=1)


class CartItemMerge(BaseModel):
    """Single item for merge"""
    product_id: int
    spec_id: Optional[int] = None
    quantity: int = Field(default=1, ge=1)


class CartMerge(BaseModel):
    """Merge local cart to server"""
    items: List[CartItemMerge]


class CartItemResponse(BaseModel):
    """Cart item response"""
    id: int
    product_id: int
    product_name: str
    product_image: Optional[str]
    product_price: float
    spec_id: Optional[int]
    spec_name: Optional[str]
    spec_value: Optional[str]
    price_adjustment: float
    quantity: int
    stock: int
    is_on_sale: bool
    subtotal: float
    
    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    """Cart response"""
    items: List[CartItemResponse]
    total_count: int
    total_amount: float

"""Order schemas"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class OrderItemCreate(BaseModel):
    """Order item for creation"""
    product_id: int
    spec_id: Optional[int] = None
    quantity: int = Field(..., ge=1)


class OrderCreate(BaseModel):
    """Order creation schema"""
    address_id: int
    items: List[OrderItemCreate]
    from_cart: bool = False  # If true, remove items from cart after order


class OrderItemResponse(BaseModel):
    """Order item response"""
    id: int
    product_id: int
    product_name: str
    spec_name: Optional[str]
    price: float
    quantity: int
    product_image: Optional[str]
    subtotal: float
    
    class Config:
        from_attributes = True


class AddressSnapshot(BaseModel):
    """Address snapshot in order"""
    name: str
    phone: str
    province: str
    city: str
    district: str
    detail: str


class OrderResponse(BaseModel):
    """Order response"""
    id: int
    order_no: str
    total_amount: float
    freight: float
    status: str
    status_text: str
    address: AddressSnapshot
    items: List[OrderItemResponse]
    payment_no: Optional[str]
    paid_at: Optional[datetime]
    shipping_no: Optional[str]
    shipped_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    """Order list item response"""
    id: int
    order_no: str
    total_amount: float
    status: str
    status_text: str
    item_count: int
    first_item_image: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class OrderPageResponse(BaseModel):
    """Paginated order list response"""
    items: List[OrderListResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class PaymentRequest(BaseModel):
    """Payment request"""
    pass  # Simulated payment, no extra params needed


class PaymentResponse(BaseModel):
    """Payment response"""
    success: bool
    message: str
    payment_no: Optional[str]
    paid_at: Optional[datetime]


class ShipRequest(BaseModel):
    """Ship order request"""
    shipping_no: str = Field(..., min_length=1, max_length=64)

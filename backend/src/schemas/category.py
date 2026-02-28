"""Category schemas"""
from typing import Optional, List
from pydantic import BaseModel, Field


class CategoryBase(BaseModel):
    """Base category schema"""
    name: str = Field(..., min_length=1, max_length=50)
    icon: Optional[str] = None
    sort_order: int = 0


class CategoryCreate(CategoryBase):
    """Category creation schema"""
    parent_id: Optional[int] = None


class CategoryUpdate(BaseModel):
    """Category update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    icon: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class CategoryResponse(CategoryBase):
    """Category response schema"""
    id: int
    parent_id: Optional[int]
    is_active: bool
    
    class Config:
        from_attributes = True


class CategoryTreeResponse(CategoryResponse):
    """Category with children"""
    children: List["CategoryTreeResponse"] = []
    
    class Config:
        from_attributes = True

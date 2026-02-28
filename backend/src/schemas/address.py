"""Address schemas"""
from typing import Optional
from pydantic import BaseModel, Field


class AddressBase(BaseModel):
    """Base address schema"""
    name: str = Field(..., min_length=1, max_length=50)
    phone: str = Field(..., min_length=1, max_length=20)
    province: str = Field(..., min_length=1, max_length=50)
    city: str = Field(..., min_length=1, max_length=50)
    district: str = Field(..., min_length=1, max_length=50)
    detail: str = Field(..., min_length=1, max_length=200)


class AddressCreate(AddressBase):
    """Address creation schema"""
    is_default: bool = False


class AddressUpdate(BaseModel):
    """Address update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    phone: Optional[str] = Field(None, min_length=1, max_length=20)
    province: Optional[str] = Field(None, min_length=1, max_length=50)
    city: Optional[str] = Field(None, min_length=1, max_length=50)
    district: Optional[str] = Field(None, min_length=1, max_length=50)
    detail: Optional[str] = Field(None, min_length=1, max_length=200)
    is_default: Optional[bool] = None


class AddressResponse(AddressBase):
    """Address response schema"""
    id: int
    is_default: bool
    
    class Config:
        from_attributes = True

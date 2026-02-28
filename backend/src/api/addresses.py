"""Addresses API"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.address import Address
from schemas.address import AddressCreate, AddressUpdate, AddressResponse
from utils.deps import get_current_user_required

router = APIRouter()


@router.get("", response_model=List[AddressResponse])
async def get_addresses(
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Get user's addresses"""
    addresses = db.query(Address).filter(
        Address.user_id == user.id
    ).order_by(Address.is_default.desc()).all()
    
    return [AddressResponse.model_validate(addr) for addr in addresses]


@router.post("", response_model=AddressResponse)
async def create_address(
    data: AddressCreate,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Create a new address"""
    # If this is the first address or set as default, update other addresses
    if data.is_default:
        db.query(Address).filter(
            Address.user_id == user.id
        ).update({"is_default": False})
    
    # If first address, make it default
    existing_count = db.query(Address).filter(Address.user_id == user.id).count()
    if existing_count == 0:
        data.is_default = True
    
    address = Address(
        user_id=user.id,
        name=data.name,
        phone=data.phone,
        province=data.province,
        city=data.city,
        district=data.district,
        detail=data.detail,
        is_default=data.is_default
    )
    db.add(address)
    db.commit()
    db.refresh(address)
    
    return AddressResponse.model_validate(address)


@router.put("/{address_id}", response_model=AddressResponse)
async def update_address(
    address_id: int,
    data: AddressUpdate,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Update an address"""
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == user.id
    ).first()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
    
    # Update fields
    if data.name is not None:
        address.name = data.name
    if data.phone is not None:
        address.phone = data.phone
    if data.province is not None:
        address.province = data.province
    if data.city is not None:
        address.city = data.city
    if data.district is not None:
        address.district = data.district
    if data.detail is not None:
        address.detail = data.detail
    if data.is_default is not None:
        if data.is_default:
            # Clear other defaults
            db.query(Address).filter(
                Address.user_id == user.id,
                Address.id != address_id
            ).update({"is_default": False})
        address.is_default = data.is_default
    
    db.commit()
    db.refresh(address)
    
    return AddressResponse.model_validate(address)


@router.delete("/{address_id}")
async def delete_address(
    address_id: int,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Delete an address"""
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == user.id
    ).first()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
    
    was_default = address.is_default
    db.delete(address)
    
    # If deleted address was default, set another as default
    if was_default:
        another = db.query(Address).filter(
            Address.user_id == user.id
        ).first()
        if another:
            another.is_default = True
    
    db.commit()
    
    return {"message": "Address deleted successfully"}


@router.put("/{address_id}/default", response_model=AddressResponse)
async def set_default_address(
    address_id: int,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Set address as default"""
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == user.id
    ).first()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
    
    # Clear other defaults
    db.query(Address).filter(
        Address.user_id == user.id
    ).update({"is_default": False})
    
    address.is_default = True
    db.commit()
    db.refresh(address)
    
    return AddressResponse.model_validate(address)

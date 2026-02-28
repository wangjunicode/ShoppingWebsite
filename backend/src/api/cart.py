"""Cart API"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.cart import Cart, CartItem
from models.product import Product, ProductImage, ProductSpec
from schemas.cart import (
    CartItemAdd, CartItemUpdate, CartMerge,
    CartItemResponse, CartResponse
)
from utils.deps import get_current_user_required

router = APIRouter()


def get_or_create_cart(user: User, db: Session) -> Cart:
    """Get user's cart or create one"""
    cart = db.query(Cart).filter(Cart.user_id == user.id).first()
    if not cart:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


def build_cart_response(cart: Cart, db: Session) -> CartResponse:
    """Build cart response with full item details"""
    items = []
    total_amount = 0
    
    for item in cart.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            continue
        
        # Get first image
        first_image = db.query(ProductImage).filter(
            ProductImage.product_id == product.id
        ).order_by(ProductImage.sort_order).first()
        
        # Get spec if exists
        spec = None
        spec_name = None
        spec_value = None
        price_adjustment = 0
        stock = product.stock
        
        if item.spec_id:
            spec = db.query(ProductSpec).filter(ProductSpec.id == item.spec_id).first()
            if spec:
                spec_name = spec.name
                spec_value = spec.value
                price_adjustment = spec.price_adjustment
                stock = spec.stock
        
        final_price = product.price + price_adjustment
        subtotal = final_price * item.quantity
        total_amount += subtotal
        
        items.append(CartItemResponse(
            id=item.id,
            product_id=product.id,
            product_name=product.name,
            product_image=first_image.url if first_image else None,
            product_price=product.price,
            spec_id=item.spec_id,
            spec_name=spec_name,
            spec_value=spec_value,
            price_adjustment=price_adjustment,
            quantity=item.quantity,
            stock=stock,
            is_on_sale=product.is_on_sale and not product.is_deleted,
            subtotal=subtotal
        ))
    
    return CartResponse(
        items=items,
        total_count=len(items),
        total_amount=total_amount
    )


@router.get("", response_model=CartResponse)
async def get_cart(
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Get user's cart"""
    cart = get_or_create_cart(user, db)
    return build_cart_response(cart, db)


@router.post("/items", response_model=CartResponse)
async def add_to_cart(
    data: CartItemAdd,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Add item to cart"""
    # Validate product
    product = db.query(Product).filter(
        Product.id == data.product_id,
        Product.is_on_sale == True,
        Product.is_deleted == False
    ).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found or not available"
        )
    
    # Validate spec if provided
    if data.spec_id:
        spec = db.query(ProductSpec).filter(
            ProductSpec.id == data.spec_id,
            ProductSpec.product_id == data.product_id
        ).first()
        if not spec:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid product specification"
            )
    
    # Get or create cart
    cart = get_or_create_cart(user, db)
    
    # Check if item already exists
    existing_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.product_id == data.product_id,
        CartItem.spec_id == data.spec_id
    ).first()
    
    if existing_item:
        # Update quantity
        existing_item.quantity += data.quantity
    else:
        # Add new item
        item = CartItem(
            cart_id=cart.id,
            product_id=data.product_id,
            spec_id=data.spec_id,
            quantity=data.quantity
        )
        db.add(item)
    
    db.commit()
    db.refresh(cart)
    
    return build_cart_response(cart, db)


@router.put("/items/{item_id}", response_model=CartResponse)
async def update_cart_item(
    item_id: int,
    data: CartItemUpdate,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Update cart item quantity"""
    cart = get_or_create_cart(user, db)
    
    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found"
        )
    
    item.quantity = data.quantity
    db.commit()
    db.refresh(cart)
    
    return build_cart_response(cart, db)


@router.delete("/items/{item_id}", response_model=CartResponse)
async def remove_from_cart(
    item_id: int,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Remove item from cart"""
    cart = get_or_create_cart(user, db)
    
    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found"
        )
    
    db.delete(item)
    db.commit()
    db.refresh(cart)
    
    return build_cart_response(cart, db)


@router.post("/merge", response_model=CartResponse)
async def merge_cart(
    data: CartMerge,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Merge local cart items to server"""
    cart = get_or_create_cart(user, db)
    
    for merge_item in data.items:
        # Validate product
        product = db.query(Product).filter(
            Product.id == merge_item.product_id,
            Product.is_on_sale == True,
            Product.is_deleted == False
        ).first()
        
        if not product:
            continue
        
        # Check existing item
        existing_item = db.query(CartItem).filter(
            CartItem.cart_id == cart.id,
            CartItem.product_id == merge_item.product_id,
            CartItem.spec_id == merge_item.spec_id
        ).first()
        
        if existing_item:
            existing_item.quantity += merge_item.quantity
        else:
            item = CartItem(
                cart_id=cart.id,
                product_id=merge_item.product_id,
                spec_id=merge_item.spec_id,
                quantity=merge_item.quantity
            )
            db.add(item)
    
    db.commit()
    db.refresh(cart)
    
    return build_cart_response(cart, db)

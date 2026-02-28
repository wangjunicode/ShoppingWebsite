"""Orders API"""
import json
import uuid
import random
import time
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.cart import Cart, CartItem
from models.product import Product, ProductImage, ProductSpec
from models.order import Order, OrderItem
from models.address import Address
from schemas.order import (
    OrderCreate, OrderResponse, OrderListResponse, OrderPageResponse,
    OrderItemResponse, AddressSnapshot,
    PaymentRequest, PaymentResponse
)
from utils.deps import get_current_user_required

router = APIRouter()

# Order status mapping
STATUS_TEXT = {
    "pending": "待支付",
    "paid": "待发货",
    "shipped": "待收货",
    "completed": "已完成",
    "cancelled": "已取消"
}


def generate_order_no() -> str:
    """Generate unique order number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = str(random.randint(1000, 9999))
    return f"ORD{timestamp}{random_suffix}"


def build_order_response(order: Order, db: Session) -> OrderResponse:
    """Build order response"""
    address_data = json.loads(order.address_snapshot)
    
    items = []
    for item in order.items:
        items.append(OrderItemResponse(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product_name,
            spec_name=item.spec_name,
            price=item.price,
            quantity=item.quantity,
            product_image=item.product_image,
            subtotal=item.price * item.quantity
        ))
    
    return OrderResponse(
        id=order.id,
        order_no=order.order_no,
        total_amount=order.total_amount,
        freight=order.freight,
        status=order.status,
        status_text=STATUS_TEXT.get(order.status, order.status),
        address=AddressSnapshot(**address_data),
        items=items,
        payment_no=order.payment_no,
        paid_at=order.paid_at,
        shipping_no=order.shipping_no,
        shipped_at=order.shipped_at,
        completed_at=order.completed_at,
        created_at=order.created_at
    )


@router.post("", response_model=OrderResponse)
async def create_order(
    data: OrderCreate,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Create a new order"""
    # Validate address
    address = db.query(Address).filter(
        Address.id == data.address_id,
        Address.user_id == user.id
    ).first()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid address"
        )
    
    # Validate items and calculate total
    order_items = []
    total_amount = 0
    
    for item_data in data.items:
        product = db.query(Product).filter(
            Product.id == item_data.product_id,
            Product.is_on_sale == True,
            Product.is_deleted == False
        ).first()
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product {item_data.product_id} not available"
            )
        
        # Get spec if provided
        spec = None
        spec_name = None
        price = product.price
        stock = product.stock
        
        if item_data.spec_id:
            spec = db.query(ProductSpec).filter(
                ProductSpec.id == item_data.spec_id,
                ProductSpec.product_id == product.id
            ).first()
            if spec:
                spec_name = f"{spec.name}: {spec.value}"
                price += spec.price_adjustment
                stock = spec.stock
        
        # Check stock
        if item_data.quantity > stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for {product.name}"
            )
        
        # Get first image
        first_image = db.query(ProductImage).filter(
            ProductImage.product_id == product.id
        ).order_by(ProductImage.sort_order).first()
        
        order_items.append({
            "product_id": product.id,
            "spec_id": item_data.spec_id,
            "product_name": product.name,
            "spec_name": spec_name,
            "price": price,
            "quantity": item_data.quantity,
            "product_image": first_image.url if first_image else None,
            "product": product,
            "spec": spec
        })
        
        total_amount += price * item_data.quantity
    
    # Create order
    order = Order(
        order_no=generate_order_no(),
        user_id=user.id,
        address_snapshot=json.dumps(address.to_dict()),
        total_amount=total_amount,
        freight=0,
        status="pending"
    )
    db.add(order)
    db.flush()
    
    # Create order items and update stock
    for item_data in order_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item_data["product_id"],
            spec_id=item_data["spec_id"],
            product_name=item_data["product_name"],
            spec_name=item_data["spec_name"],
            price=item_data["price"],
            quantity=item_data["quantity"],
            product_image=item_data["product_image"]
        )
        db.add(order_item)
        
        # Deduct stock
        if item_data["spec"]:
            item_data["spec"].stock -= item_data["quantity"]
        else:
            item_data["product"].stock -= item_data["quantity"]
    
    # Remove items from cart if from_cart is True
    if data.from_cart:
        cart = db.query(Cart).filter(Cart.user_id == user.id).first()
        if cart:
            for item_data in data.items:
                cart_item = db.query(CartItem).filter(
                    CartItem.cart_id == cart.id,
                    CartItem.product_id == item_data.product_id,
                    CartItem.spec_id == item_data.spec_id
                ).first()
                if cart_item:
                    db.delete(cart_item)
    
    db.commit()
    db.refresh(order)
    
    return build_order_response(order, db)


@router.get("", response_model=OrderPageResponse)
async def get_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    status: Optional[str] = None,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Get user's orders"""
    query = db.query(Order).filter(Order.user_id == user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    total = query.count()
    
    orders = query.order_by(Order.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = []
    for order in orders:
        first_item = order.items[0] if order.items else None
        items.append(OrderListResponse(
            id=order.id,
            order_no=order.order_no,
            total_amount=order.total_amount,
            status=order.status,
            status_text=STATUS_TEXT.get(order.status, order.status),
            item_count=len(order.items),
            first_item_image=first_item.product_image if first_item else None,
            created_at=order.created_at
        ))
    
    return OrderPageResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Get order detail"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return build_order_response(order, db)


@router.post("/{order_id}/pay", response_model=PaymentResponse)
async def pay_order(
    order_id: int,
    data: PaymentRequest,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Simulate payment for order"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not pending payment"
        )
    
    # Simulate payment delay
    time.sleep(1)
    
    # Simulate payment success (90% success rate)
    if random.random() < 0.9:
        order.status = "paid"
        order.payment_no = f"PAY{uuid.uuid4().hex[:16].upper()}"
        order.paid_at = datetime.utcnow()
        
        # Update product sales
        for item in order.items:
            product = db.query(Product).filter(Product.id == item.product_id).first()
            if product:
                product.sales += item.quantity
        
        db.commit()
        
        return PaymentResponse(
            success=True,
            message="Payment successful",
            payment_no=order.payment_no,
            paid_at=order.paid_at
        )
    else:
        return PaymentResponse(
            success=False,
            message="Payment failed, please try again",
            payment_no=None,
            paid_at=None
        )


@router.post("/{order_id}/cancel")
async def cancel_order(
    order_id: int,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Cancel order"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.status not in ["pending", "paid"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order cannot be cancelled"
        )
    
    # Restore stock
    for item in order.items:
        if item.spec_id:
            spec = db.query(ProductSpec).filter(ProductSpec.id == item.spec_id).first()
            if spec:
                spec.stock += item.quantity
        else:
            product = db.query(Product).filter(Product.id == item.product_id).first()
            if product:
                product.stock += item.quantity
    
    order.status = "cancelled"
    db.commit()
    
    return {"message": "Order cancelled successfully"}


@router.post("/{order_id}/confirm")
async def confirm_order(
    order_id: int,
    user: User = Depends(get_current_user_required),
    db: Session = Depends(get_db)
):
    """Confirm order receipt"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.status != "shipped":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not shipped"
        )
    
    order.status = "completed"
    order.completed_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Order confirmed successfully"}

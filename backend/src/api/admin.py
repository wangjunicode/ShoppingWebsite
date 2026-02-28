"""Admin API"""
import os
import uuid
from typing import Optional, List
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from config import settings
from models.user import User
from models.category import Category
from models.product import Product, ProductImage, ProductSpec
from models.order import Order, OrderItem
from schemas.user import UserListResponse
from schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse, CategoryTreeResponse
from schemas.product import (
    ProductCreate, ProductUpdate, ProductListResponse,
    ProductDetailResponse, ProductPageResponse
)
from schemas.order import OrderPageResponse, OrderListResponse, OrderResponse, ShipRequest
from utils.deps import get_admin_user

router = APIRouter()


# ==================== Dashboard ====================

@router.get("/dashboard")
async def get_dashboard(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics"""
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Today's orders
    today_orders = db.query(Order).filter(
        func.date(Order.created_at) == today
    ).count()
    
    # Today's revenue
    today_revenue = db.query(func.sum(Order.total_amount)).filter(
        func.date(Order.created_at) == today,
        Order.status.in_(["paid", "shipped", "completed"])
    ).scalar() or 0
    
    # This week's revenue
    week_revenue = db.query(func.sum(Order.total_amount)).filter(
        Order.created_at >= week_ago,
        Order.status.in_(["paid", "shipped", "completed"])
    ).scalar() or 0
    
    # This month's revenue
    month_revenue = db.query(func.sum(Order.total_amount)).filter(
        Order.created_at >= month_ago,
        Order.status.in_(["paid", "shipped", "completed"])
    ).scalar() or 0
    
    # Pending orders count
    pending_orders = db.query(Order).filter(Order.status == "pending").count()
    pending_ship = db.query(Order).filter(Order.status == "paid").count()
    
    # Low stock products
    low_stock = db.query(Product).filter(
        Product.stock < 10,
        Product.is_deleted == False
    ).count()
    
    # Total users
    total_users = db.query(User).filter(User.role == "user").count()
    
    # Total products
    total_products = db.query(Product).filter(Product.is_deleted == False).count()
    
    return {
        "today_orders": today_orders,
        "today_revenue": float(today_revenue),
        "week_revenue": float(week_revenue),
        "month_revenue": float(month_revenue),
        "pending_payment": pending_orders,
        "pending_ship": pending_ship,
        "low_stock": low_stock,
        "total_users": total_users,
        "total_products": total_products
    }


# ==================== Categories ====================

@router.get("/categories", response_model=List[CategoryTreeResponse])
async def admin_get_categories(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all categories (including inactive)"""
    root_categories = db.query(Category).filter(
        Category.parent_id.is_(None)
    ).order_by(Category.sort_order).all()
    
    def build_tree(category):
        children = db.query(Category).filter(
            Category.parent_id == category.id
        ).order_by(Category.sort_order).all()
        
        return CategoryTreeResponse(
            id=category.id,
            parent_id=category.parent_id,
            name=category.name,
            icon=category.icon,
            sort_order=category.sort_order,
            is_active=category.is_active,
            children=[build_tree(child) for child in children]
        )
    
    return [build_tree(cat) for cat in root_categories]


@router.post("/categories", response_model=CategoryResponse)
async def create_category(
    data: CategoryCreate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new category"""
    # Validate parent if provided
    if data.parent_id:
        parent = db.query(Category).filter(Category.id == data.parent_id).first()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Parent category not found"
            )
        # Only allow two levels
        if parent.parent_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot create category under subcategory"
            )
    
    category = Category(
        parent_id=data.parent_id,
        name=data.name,
        icon=data.icon,
        sort_order=data.sort_order
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    
    return CategoryResponse.model_validate(category)


@router.put("/categories/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    data: CategoryUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Update a category"""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    if data.name is not None:
        category.name = data.name
    if data.icon is not None:
        category.icon = data.icon
    if data.sort_order is not None:
        category.sort_order = data.sort_order
    if data.is_active is not None:
        category.is_active = data.is_active
    
    db.commit()
    db.refresh(category)
    
    return CategoryResponse.model_validate(category)


@router.delete("/categories/{category_id}")
async def delete_category(
    category_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Delete a category"""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Check if has products
    product_count = db.query(Product).filter(
        Product.category_id == category_id,
        Product.is_deleted == False
    ).count()
    
    if product_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete category with products"
        )
    
    # Check if has children
    children_count = db.query(Category).filter(Category.parent_id == category_id).count()
    if children_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete category with subcategories"
        )
    
    db.delete(category)
    db.commit()
    
    return {"message": "Category deleted successfully"}


# ==================== Products ====================

@router.get("/products", response_model=ProductPageResponse)
async def admin_get_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_id: Optional[int] = None,
    keyword: Optional[str] = None,
    is_on_sale: Optional[bool] = None,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all products (including off-sale)"""
    query = db.query(Product).filter(Product.is_deleted == False)
    
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    if keyword:
        query = query.filter(Product.name.ilike(f"%{keyword}%"))
    
    if is_on_sale is not None:
        query = query.filter(Product.is_on_sale == is_on_sale)
    
    total = query.count()
    
    products = query.order_by(Product.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = []
    for product in products:
        first_image = db.query(ProductImage).filter(
            ProductImage.product_id == product.id
        ).order_by(ProductImage.sort_order).first()
        
        items.append(ProductListResponse(
            id=product.id,
            category_id=product.category_id,
            name=product.name,
            price=product.price,
            original_price=product.original_price,
            stock=product.stock,
            sales=product.sales,
            description=product.description,
            is_on_sale=product.is_on_sale,
            image=first_image.url if first_image else None,
            created_at=product.created_at
        ))
    
    return ProductPageResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.post("/products", response_model=ProductDetailResponse)
async def create_product(
    data: ProductCreate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new product"""
    # Validate category
    category = db.query(Category).filter(Category.id == data.category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category not found"
        )
    
    product = Product(
        category_id=data.category_id,
        name=data.name,
        price=data.price,
        original_price=data.original_price,
        stock=data.stock,
        description=data.description,
        detail_html=data.detail_html
    )
    db.add(product)
    db.flush()
    
    # Add images
    for i, img in enumerate(data.images):
        product_image = ProductImage(
            product_id=product.id,
            url=img.url,
            sort_order=img.sort_order or i
        )
        db.add(product_image)
    
    # Add specs
    for spec in data.specs:
        product_spec = ProductSpec(
            product_id=product.id,
            name=spec.name,
            value=spec.value,
            price_adjustment=spec.price_adjustment,
            stock=spec.stock
        )
        db.add(product_spec)
    
    db.commit()
    db.refresh(product)
    
    return ProductDetailResponse(
        id=product.id,
        category_id=product.category_id,
        name=product.name,
        price=product.price,
        original_price=product.original_price,
        stock=product.stock,
        sales=product.sales,
        description=product.description,
        detail_html=product.detail_html,
        is_on_sale=product.is_on_sale,
        created_at=product.created_at,
        images=[{"id": img.id, "url": img.url, "sort_order": img.sort_order} for img in product.images],
        specs=[{
            "id": spec.id,
            "name": spec.name,
            "value": spec.value,
            "price_adjustment": spec.price_adjustment,
            "stock": spec.stock
        } for spec in product.specs]
    )


@router.put("/products/{product_id}", response_model=ProductDetailResponse)
async def update_product(
    product_id: int,
    data: ProductUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Update a product"""
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.is_deleted == False
    ).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Update basic fields
    if data.name is not None:
        product.name = data.name
    if data.category_id is not None:
        product.category_id = data.category_id
    if data.price is not None:
        product.price = data.price
    if data.original_price is not None:
        product.original_price = data.original_price
    if data.stock is not None:
        product.stock = data.stock
    if data.description is not None:
        product.description = data.description
    if data.detail_html is not None:
        product.detail_html = data.detail_html
    if data.is_on_sale is not None:
        product.is_on_sale = data.is_on_sale
    
    # Update images
    if data.images is not None:
        # Remove old images
        db.query(ProductImage).filter(ProductImage.product_id == product_id).delete()
        # Add new images
        for i, img in enumerate(data.images):
            product_image = ProductImage(
                product_id=product.id,
                url=img.url,
                sort_order=img.sort_order or i
            )
            db.add(product_image)
    
    # Update specs
    if data.specs is not None:
        # Remove old specs
        db.query(ProductSpec).filter(ProductSpec.product_id == product_id).delete()
        # Add new specs
        for spec in data.specs:
            product_spec = ProductSpec(
                product_id=product.id,
                name=spec.name,
                value=spec.value,
                price_adjustment=spec.price_adjustment,
                stock=spec.stock
            )
            db.add(product_spec)
    
    db.commit()
    db.refresh(product)
    
    return ProductDetailResponse(
        id=product.id,
        category_id=product.category_id,
        name=product.name,
        price=product.price,
        original_price=product.original_price,
        stock=product.stock,
        sales=product.sales,
        description=product.description,
        detail_html=product.detail_html,
        is_on_sale=product.is_on_sale,
        created_at=product.created_at,
        images=[{"id": img.id, "url": img.url, "sort_order": img.sort_order} for img in product.images],
        specs=[{
            "id": spec.id,
            "name": spec.name,
            "value": spec.value,
            "price_adjustment": spec.price_adjustment,
            "stock": spec.stock
        } for spec in product.specs]
    )


@router.delete("/products/{product_id}")
async def delete_product(
    product_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Soft delete a product"""
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.is_deleted == False
    ).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    product.is_deleted = True
    product.is_on_sale = False
    db.commit()
    
    return {"message": "Product deleted successfully"}


@router.put("/products/{product_id}/status")
async def update_product_status(
    product_id: int,
    is_on_sale: bool = Query(...),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Update product sale status"""
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.is_deleted == False
    ).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    product.is_on_sale = is_on_sale
    db.commit()
    
    return {"message": f"Product {'on sale' if is_on_sale else 'off sale'} successfully"}


# ==================== Orders ====================

@router.get("/orders", response_model=OrderPageResponse)
async def admin_get_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all orders"""
    query = db.query(Order)
    
    if status:
        query = query.filter(Order.status == status)
    
    if keyword:
        query = query.filter(Order.order_no.ilike(f"%{keyword}%"))
    
    total = query.count()
    
    orders = query.order_by(Order.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    status_text_map = {
        "pending": "待支付",
        "paid": "待发货",
        "shipped": "待收货",
        "completed": "已完成",
        "cancelled": "已取消"
    }
    
    items = []
    for order in orders:
        first_item = order.items[0] if order.items else None
        items.append(OrderListResponse(
            id=order.id,
            order_no=order.order_no,
            total_amount=order.total_amount,
            status=order.status,
            status_text=status_text_map.get(order.status, order.status),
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


@router.put("/orders/{order_id}/ship")
async def ship_order(
    order_id: int,
    data: ShipRequest,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Ship an order"""
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    if order.status != "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not ready for shipping"
        )
    
    order.status = "shipped"
    order.shipping_no = data.shipping_no
    order.shipped_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Order shipped successfully"}


# ==================== Users ====================

@router.get("/users", response_model=List[UserListResponse])
async def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all users"""
    users = db.query(User).order_by(User.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return [UserListResponse.model_validate(user) for user in users]


@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    is_active: bool = Query(...),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Enable/disable user"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot disable yourself"
        )
    
    user.is_active = is_active
    db.commit()
    
    return {"message": f"User {'enabled' if is_active else 'disabled'} successfully"}


# ==================== Upload ====================

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    admin: User = Depends(get_admin_user)
):
    """Upload a file"""
    # Validate file type
    if file.content_type not in settings.upload_allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File type not allowed"
        )
    
    # Generate unique filename
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"{uuid.uuid4().hex}.{ext}"
    
    # Save file
    workspace_dir = Path(__file__).parent.parent.parent.parent
    uploads_dir = workspace_dir / "data" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = uploads_dir / filename
    
    content = await file.read()
    
    # Check file size
    if len(content) > settings.upload_max_size_mb * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size is {settings.upload_max_size_mb}MB"
        )
    
    with open(file_path, "wb") as f:
        f.write(content)
    
    return {"url": f"/api/uploads/{filename}"}

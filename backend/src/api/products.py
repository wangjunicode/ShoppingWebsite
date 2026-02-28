"""Products API"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_

from database import get_db
from models.category import Category
from models.product import Product, ProductImage
from schemas.category import CategoryTreeResponse
from schemas.product import (
    ProductListResponse, ProductDetailResponse, ProductPageResponse
)

router = APIRouter()


@router.get("/categories", response_model=List[CategoryTreeResponse])
async def get_categories(db: Session = Depends(get_db)):
    """Get all active categories as tree structure"""
    # Get all active root categories
    root_categories = db.query(Category).filter(
        Category.parent_id.is_(None),
        Category.is_active == True
    ).order_by(Category.sort_order).all()
    
    def build_tree(category):
        children = db.query(Category).filter(
            Category.parent_id == category.id,
            Category.is_active == True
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


@router.get("/products", response_model=ProductPageResponse)
async def get_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    keyword: Optional[str] = None,
    sort_by: str = Query("created_at", regex="^(price|sales|created_at)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    db: Session = Depends(get_db)
):
    """Get product list with pagination and filters"""
    query = db.query(Product).filter(
        Product.is_on_sale == True,
        Product.is_deleted == False
    )
    
    # Filter by category (include subcategories)
    if category_id:
        category = db.query(Category).filter(Category.id == category_id).first()
        if category:
            # Get all subcategory IDs
            subcategory_ids = [category_id]
            subcategories = db.query(Category).filter(Category.parent_id == category_id).all()
            subcategory_ids.extend([c.id for c in subcategories])
            query = query.filter(Product.category_id.in_(subcategory_ids))
    
    # Filter by price
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)
    
    # Filter by keyword
    if keyword:
        query = query.filter(
            or_(
                Product.name.ilike(f"%{keyword}%"),
                Product.description.ilike(f"%{keyword}%")
            )
        )
    
    # Get total count
    total = query.count()
    
    # Sort
    sort_column = getattr(Product, sort_by)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    # Pagination
    offset = (page - 1) * page_size
    products = query.offset(offset).limit(page_size).all()
    
    # Build response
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


@router.get("/products/search", response_model=ProductPageResponse)
async def search_products(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Search products by keyword"""
    return await get_products(
        page=page,
        page_size=page_size,
        keyword=q,
        db=db
    )


@router.get("/products/{product_id}", response_model=ProductDetailResponse)
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get product detail"""
    product = db.query(Product).options(
        joinedload(Product.images),
        joinedload(Product.specs)
    ).filter(
        Product.id == product_id,
        Product.is_deleted == False
    ).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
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

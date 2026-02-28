"""Product models"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class Product(Base):
    """Product table"""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    name = Column(String(200), nullable=False, index=True)
    price = Column(Float, nullable=False)
    original_price = Column(Float)
    stock = Column(Integer, default=0)
    sales = Column(Integer, default=0)
    description = Column(String(500))
    detail_html = Column(Text)
    is_on_sale = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    category = relationship("Category", back_populates="products")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan", order_by="ProductImage.sort_order")
    specs = relationship("ProductSpec", back_populates="product", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Product {self.name}>"


class ProductImage(Base):
    """Product image table"""
    __tablename__ = "product_images"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    url = Column(String(255), nullable=False)
    sort_order = Column(Integer, default=0)
    
    # Relationships
    product = relationship("Product", back_populates="images")


class ProductSpec(Base):
    """Product specification table"""
    __tablename__ = "product_specs"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    name = Column(String(50), nullable=False)  # e.g., "颜色", "尺寸"
    value = Column(String(50), nullable=False)  # e.g., "红色", "XL"
    price_adjustment = Column(Float, default=0)  # Price difference
    stock = Column(Integer, default=0)
    
    # Relationships
    product = relationship("Product", back_populates="specs")

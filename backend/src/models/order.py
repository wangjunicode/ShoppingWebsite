"""Order models"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class Order(Base):
    """Order table"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(32), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    address_snapshot = Column(Text, nullable=False)  # JSON string
    total_amount = Column(Float, nullable=False)
    freight = Column(Float, default=0)
    status = Column(String(20), nullable=False, default="pending")  # pending, paid, shipped, completed, cancelled
    payment_no = Column(String(64))
    paid_at = Column(DateTime)
    shipping_no = Column(String(64))
    shipped_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Order {self.order_no}>"


class OrderItem(Base):
    """Order item table"""
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    spec_id = Column(Integer, ForeignKey("product_specs.id"), nullable=True)
    product_name = Column(String(200), nullable=False)  # Snapshot
    spec_name = Column(String(100))  # Snapshot
    price = Column(Float, nullable=False)  # Snapshot
    quantity = Column(Integer, nullable=False)
    product_image = Column(String(255))  # Snapshot
    
    # Relationships
    order = relationship("Order", back_populates="items")
    product = relationship("Product")
    spec = relationship("ProductSpec")

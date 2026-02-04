"""ERP database schema for the field sales agent."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .models import Base, TimestampMixin


class Product(Base, TimestampMixin):
    """ERP Product model representing items in the catalog."""
    
    __tablename__ = 'products'
    
    product_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100))
    unit_price: Mapped[Optional[float]] = mapped_column(Float)
    cost: Mapped[Optional[float]] = mapped_column(Float)
    margin_percent: Mapped[Optional[float]] = mapped_column(Float)
    stock_quantity: Mapped[Optional[int]] = mapped_column(Integer)
    reorder_point: Mapped[Optional[int]] = mapped_column(Integer)
    
    # Relationships
    order_items = relationship("OrderItem", back_populates="product", cascade="all, delete-orphan")
    
    @property
    def is_low_stock(self) -> bool:
        """Check if product is below reorder point."""
        return self.stock_quantity <= self.reorder_point
    
    @property
    def margin_amount(self) -> float:
        """Calculate margin amount."""
        return self.unit_price - self.cost if self.unit_price and self.cost else 0.0
    
    def __repr__(self):
        return f"<Product(product_id='{self.product_id}', name='{self.product_name}', price={self.unit_price})>"


class Order(Base, TimestampMixin):
    """ERP Order model representing customer purchases."""
    
    __tablename__ = 'orders'
    
    order_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    account_id: Mapped[Optional[str]] = mapped_column(String(50))  # Links to CRM accounts
    order_date: Mapped[Optional[datetime]] = mapped_column(Date)
    ship_date: Mapped[Optional[datetime]] = mapped_column(Date, nullable=True)
    total_amount: Mapped[Optional[float]] = mapped_column(Float)
    status: Mapped[Optional[str]] = mapped_column(String(50))  # 'pending', 'shipped', 'delivered', 'cancelled'
    payment_status: Mapped[Optional[str]] = mapped_column(String(50))  # 'pending', 'paid', 'overdue'
    
    # Relationships
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    
    @property
    def is_overdue(self) -> bool:
        """Check if payment is overdue."""
        return self.payment_status == 'overdue'
    
    @property
    def is_shipped(self) -> bool:
        """Check if order has been shipped."""
        return self.status in ['shipped', 'delivered']
    
    def __repr__(self):
        return f"<Order(order_id='{self.order_id}', status='{self.status}', total={self.total_amount})>"


class OrderItem(Base, TimestampMixin):
    """ERP OrderItem model representing line items in orders."""
    
    __tablename__ = 'order_items'
    
    item_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    order_id: Mapped[str] = mapped_column(String(50), ForeignKey('orders.order_id'), nullable=False)
    product_id: Mapped[str] = mapped_column(String(50), ForeignKey('products.product_id'), nullable=False)
    quantity: Mapped[Optional[int]] = mapped_column(Integer)
    unit_price: Mapped[Optional[float]] = mapped_column(Float)
    discount_percent: Mapped[Optional[float]] = mapped_column(Float, default=0.0)
    line_total: Mapped[Optional[float]] = mapped_column(Float)
    
    # Relationships
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")
    
    @property
    def discount_amount(self) -> float:
        """Calculate discount amount."""
        return self.unit_price * self.quantity * (self.discount_percent / 100.0) if self.unit_price and self.quantity else 0.0
    
    @property
    def subtotal(self) -> float:
        """Calculate subtotal before discount."""
        return self.unit_price * self.quantity if self.unit_price and self.quantity else 0.0
    
    def __repr__(self):
        return f"<OrderItem(item_id='{self.item_id}', quantity={self.quantity}, total={self.line_total})>"

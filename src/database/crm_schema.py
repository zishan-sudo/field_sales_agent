"""CRM database schema for the field sales agent."""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, 
    String, Text, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .models import Base, TimestampMixin


class Account(Base, TimestampMixin):
    """CRM Account model representing customer companies."""
    
    __tablename__ = 'accounts'
    
    account_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    industry: Mapped[Optional[str]] = mapped_column(String(100))
    annual_revenue: Mapped[Optional[float]] = mapped_column(Float)
    employee_count: Mapped[Optional[int]] = mapped_column(Integer)
    region: Mapped[Optional[str]] = mapped_column(String(100))
    churn_risk_score: Mapped[Optional[float]] = mapped_column(Float)  # 0.0 to 1.0
    last_contact_date: Mapped[Optional[datetime]] = mapped_column(Date)
    account_status: Mapped[Optional[str]] = mapped_column(String(50))  # 'active', 'at_risk', 'inactive'
    assigned_rep: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Relationships
    contacts = relationship("Contact", back_populates="account", cascade="all, delete-orphan")
    opportunities = relationship("Opportunity", back_populates="account", cascade="all, delete-orphan")
    notes = relationship("SalesNote", back_populates="account", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Account(account_id='{self.account_id}', company_name='{self.company_name}')>"


class Contact(Base, TimestampMixin):
    """CRM Contact model representing individuals at customer companies."""
    
    __tablename__ = 'contacts'
    
    contact_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    account_id: Mapped[str] = mapped_column(String(50), ForeignKey('accounts.account_id'), nullable=False)
    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))
    title: Mapped[Optional[str]] = mapped_column(String(150))
    email: Mapped[Optional[str]] = mapped_column(String(255))
    phone: Mapped[Optional[str]] = mapped_column(String(50))
    decision_maker: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Relationships
    account = relationship("Account", back_populates="contacts")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('account_id', 'email', name='uq_account_email'),
    )
    
    @property
    def full_name(self) -> str:
        """Get the contact's full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name or self.last_name or ""
    
    def __repr__(self):
        return f"<Contact(contact_id='{self.contact_id}', name='{self.full_name}')>"


class Opportunity(Base, TimestampMixin):
    """CRM Opportunity model representing sales deals."""
    
    __tablename__ = 'opportunities'
    
    opportunity_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    account_id: Mapped[str] = mapped_column(String(50), ForeignKey('accounts.account_id'), nullable=False)
    opportunity_name: Mapped[Optional[str]] = mapped_column(String(255))
    stage: Mapped[Optional[str]] = mapped_column(String(50))  # 'prospecting', 'qualification', 'proposal', 'negotiation', 'closed_won', 'closed_lost'
    amount: Mapped[Optional[float]] = mapped_column(Float)
    probability: Mapped[Optional[float]] = mapped_column(Float)  # 0.0 to 1.0
    close_date: Mapped[Optional[datetime]] = mapped_column(Date)
    
    # Relationships
    account = relationship("Account", back_populates="opportunities")
    
    def __repr__(self):
        return f"<Opportunity(opportunity_id='{self.opportunity_id}', stage='{self.stage}', amount={self.amount})>"


class SalesNote(Base, TimestampMixin):
    """CRM SalesNote model for tracking customer interactions."""
    
    __tablename__ = 'sales_notes'
    
    note_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    account_id: Mapped[str] = mapped_column(String(50), ForeignKey('accounts.account_id'), nullable=False)
    contact_id: Mapped[Optional[str]] = mapped_column(String(50), ForeignKey('contacts.contact_id'), nullable=True)
    note_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    note_type: Mapped[Optional[str]] = mapped_column(String(50))  # 'call', 'meeting', 'email', 'other'
    note_text: Mapped[Optional[str]] = mapped_column(Text)
    next_steps: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sentiment: Mapped[Optional[str]] = mapped_column(String(20))  # 'positive', 'neutral', 'negative'
    
    # Relationships
    account = relationship("Account", back_populates="notes")
    contact = relationship("Contact")
    
    def __repr__(self):
        return f"<SalesNote(note_id='{self.note_id}', type='{self.note_type}', sentiment='{self.sentiment}')>"

"""Base database models for the field sales agent."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class TimestampMixin:
    """Mixin for adding timestamp fields to models."""
    
    created_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_date = Column(
        DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow, 
        nullable=False
    )


class SoftDeleteMixin:
    """Mixin for soft delete functionality."""
    
    deleted_at = Column(DateTime, nullable=True)
    is_deleted = Column(String(1), default='N', nullable=False)
    
    def soft_delete(self):
        """Mark the record as deleted."""
        self.is_deleted = 'Y'
        self.deleted_at = datetime.utcnow()
    
    def restore(self):
        """Restore the soft-deleted record."""
        self.is_deleted = 'N'
        self.deleted_at = None

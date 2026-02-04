"""Database initialization script for the field sales agent."""

import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.database.crm_schema import Base as CRMBase
from src.database.erp_schema import Base as ERPBase
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_database_directory():
    """Create the data directory if it doesn't exist."""
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    logger.info(f"Data directory: {data_dir.absolute()}")


def init_crm_database():
    """Initialize the CRM database with schema."""
    settings = get_settings()
    db_path = settings.crm_database_url.replace("sqlite:///", "")
    
    # Create engine
    engine = create_engine(settings.crm_database_url, echo=False)
    
    # Create tables
    CRMBase.metadata.create_all(engine)
    
    logger.info(f"CRM database initialized: {db_path}")
    return engine


def init_erp_database():
    """Initialize the ERP database with schema."""
    settings = get_settings()
    db_path = settings.erp_database_url.replace("sqlite:///", "")
    
    # Create engine
    engine = create_engine(settings.erp_database_url, echo=False)
    
    # Create tables
    ERPBase.metadata.create_all(engine)
    
    logger.info(f"ERP database initialized: {db_path}")
    return engine


def main():
    """Main initialization function."""
    logger.info("Initializing databases...")
    
    # Create data directory
    create_database_directory()
    
    # Initialize databases
    crm_engine = init_crm_database()
    erp_engine = init_erp_database()
    
    logger.info("Database initialization complete!")
    
    # Create session factories
    crm_session_factory = sessionmaker(bind=crm_engine)
    erp_session_factory = sessionmaker(bind=erp_engine)
    
    return crm_session_factory, erp_session_factory


if __name__ == "__main__":
    main()

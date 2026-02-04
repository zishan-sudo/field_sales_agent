"""Script to clear all data from databases."""

from sqlalchemy.orm import Session

from src.database.crm_schema import Account, Contact, Opportunity, SalesNote, Base as CRMBase
from src.database.erp_schema import Product, Order, OrderItem, Base as ERPBase
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def clear_crm_database(session: Session):
    """Clear all data from CRM database."""
    logger.info("Clearing CRM database...")
    
    # Delete in order of dependencies
    session.query(SalesNote).delete()
    session.query(Opportunity).delete()
    session.query(Contact).delete()
    session.query(Account).delete()
    
    session.commit()
    logger.info("CRM database cleared")


def clear_erp_database(session: Session):
    """Clear all data from ERP database."""
    logger.info("Clearing ERP database...")
    
    # Delete in order of dependencies
    session.query(OrderItem).delete()
    session.query(Order).delete()
    session.query(Product).delete()
    
    session.commit()
    logger.info("ERP database cleared")


def main():
    """Main function to clear all databases."""
    from scripts.init_databases import main as init_main
    
    # Initialize databases
    crm_session_factory, erp_session_factory = init_main()
    
    # Create sessions
    crm_session = crm_session_factory()
    erp_session = erp_session_factory()
    
    try:
        # Clear databases
        clear_crm_database(crm_session)
        clear_erp_database(erp_session)
        
        logger.info("All databases cleared successfully!")
        
    except Exception as e:
        logger.error(f"Error clearing databases: {e}")
        crm_session.rollback()
        erp_session.rollback()
        raise
    finally:
        crm_session.close()
        erp_session.close()


if __name__ == "__main__":
    main()

"""Script to populate databases with mock data."""

from typing import List

from sqlalchemy.orm import Session

from src.database.crm_schema import Account, Contact, Opportunity, SalesNote
from src.database.erp_schema import Product, Order, OrderItem
from src.database.seed_data import DataGenerator
from src.utils.logger import get_logger

logger = get_logger(__name__)


def seed_crm_data(session: Session):
    """Seed CRM database with mock data."""
    logger.info("Seeding CRM data...")
    
    generator = DataGenerator()
    
    # Generate accounts
    accounts = generator.generate_accounts(count=50)
    session.add_all(accounts)
    session.commit()
    logger.info(f"Created {len(accounts)} accounts")
    
    # Generate contacts
    contacts = generator.generate_contacts(accounts, contacts_per_account=2)
    session.add_all(contacts)
    session.commit()
    logger.info(f"Created {len(contacts)} contacts")
    
    # Generate opportunities
    opportunities = generator.generate_opportunities(accounts, opportunities_per_account=0.6)
    session.add_all(opportunities)
    session.commit()
    logger.info(f"Created {len(opportunities)} opportunities")
    
    # Generate sales notes
    notes = generator.generate_sales_notes(accounts, contacts, notes_per_account=1.0)
    session.add_all(notes)
    session.commit()
    logger.info(f"Created {len(notes)} sales notes")
    
    return accounts, contacts, opportunities, notes


def seed_erp_data(session: Session, accounts: List[Account]):
    """Seed ERP database with mock data."""
    logger.info("Seeding ERP data...")
    
    generator = DataGenerator()
    
    # Generate products
    products = generator.generate_products(count=20)
    session.add_all(products)
    session.commit()
    logger.info(f"Created {len(products)} products")
    
    # Generate orders with accounts
    orders = generator.generate_orders(accounts, products, orders_per_account=4.0)
    session.add_all(orders)
    session.commit()
    logger.info(f"Created {len(orders)} orders")
    
    # Generate order items
    order_items = generator.generate_order_items(orders, products)
    session.add_all(order_items)
    session.commit()
    logger.info(f"Created {len(order_items)} order items")
    
    return products, orders, order_items


def link_orders_to_accounts(crm_session: Session, erp_session: Session):
    """Link ERP orders to CRM accounts."""
    logger.info("Linking orders to accounts...")
    
    # Get all accounts and orders
    accounts = crm_session.query(Account).all()
    orders = erp_session.query(Order).all()
    
    # Randomly assign orders to accounts
    for order in orders:
        if accounts and random.random() < 0.8:  # 80% of orders have an account
            account = random.choice(accounts)
            order.account_id = account.account_id
    
    erp_session.commit()
    logger.info("Orders linked to accounts")


def main():
    """Main seeding function."""
    from scripts.init_databases import main as init_main
    
    # Initialize databases
    crm_session_factory, erp_session_factory = init_main()
    
    # Create sessions
    crm_session = crm_session_factory()
    erp_session = erp_session_factory()
    
    try:
        # Seed CRM data
        crm_data = seed_crm_data(crm_session)
        accounts, contacts, opportunities, notes = crm_data
        
        # Seed ERP data with accounts
        erp_data = seed_erp_data(erp_session, accounts)
        products, orders, order_items = erp_data
        
        logger.info("Mock data seeding complete!")
        
        # Print summary
        print("\n=== Database Summary ===")
        print(f"Accounts: {len(accounts)}")
        print(f"Contacts: {len(contacts)}")
        print(f"Opportunities: {len(opportunities)}")
        print(f"Sales Notes: {len(notes)}")
        print(f"Products: {len(products)}")
        print(f"Orders: {len(orders)}")
        print(f"Order Items: {len(order_items)}")
        print("========================\n")
        
    except Exception as e:
        logger.error(f"Error seeding data: {e}")
        crm_session.rollback()
        erp_session.rollback()
        raise
    finally:
        crm_session.close()
        erp_session.close()


if __name__ == "__main__":
    main()

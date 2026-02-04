"""Mock data generator for CRM and ERP databases."""

import random
from datetime import datetime, timedelta
from typing import List

from faker import Faker

from .crm_schema import Account, Contact, Opportunity, SalesNote
from .erp_schema import Product, Order, OrderItem

fake = Faker()


class DataGenerator:
    """Generates realistic mock data for the field sales agent."""
    
    def __init__(self):
        self.industries = [
            "Technology", "Manufacturing", "Retail", "Healthcare", "Finance",
            "Education", "Construction", "Transportation", "Energy", "Telecommunications"
        ]
        
        self.regions = [
            "North America", "Europe", "Asia Pacific", "Latin America", "Middle East"
        ]
        
        self.product_categories = [
            "Software", "Hardware", "Services", "Consulting", "Support",
            "Training", "Licensing", "Maintenance", "Cloud Services", "Equipment"
        ]
        
        self.opportunity_stages = [
            "prospecting", "qualification", "proposal", "negotiation", "closed_won", "closed_lost"
        ]
        
        self.order_statuses = ["pending", "shipped", "delivered", "cancelled"]
        self.payment_statuses = ["pending", "paid", "overdue"]
        
        self.note_types = ["call", "meeting", "email", "other"]
        self.sentiments = ["positive", "neutral", "negative"]
    
    def generate_accounts(self, count: int = 50) -> List[Account]:
        """Generate mock account data."""
        accounts = []
        
        for i in range(count):
            account = Account(
                account_id=f"ACC{i+1:03d}",
                company_name=fake.company(),
                industry=random.choice(self.industries),
                annual_revenue=random.uniform(100000, 50000000),
                employee_count=random.randint(10, 10000),
                region=random.choice(self.regions),
                churn_risk_score=random.uniform(0.1, 0.95),
                last_contact_date=fake.date_between(start_date='-365d', end_date='today'),
                account_status=random.choice(["active", "at_risk", "inactive"]),
                assigned_rep=fake.name()
            )
            accounts.append(account)
        
        return accounts
    
    def generate_contacts(self, accounts: List[Account], contacts_per_account: int = 2) -> List[Contact]:
        """Generate mock contact data."""
        contacts = []
        
        for account in accounts:
            for i in range(random.randint(1, contacts_per_account + 1)):
                contact = Contact(
                    contact_id=f"CON{len(contacts)+1:04d}",
                    account_id=account.account_id,
                    first_name=fake.first_name(),
                    last_name=fake.last_name(),
                    title=random.choice([
                        "CEO", "CTO", "CFO", "VP of Sales", "Sales Manager",
                        "Procurement Manager", "IT Director", "Operations Manager"
                    ]),
                    email=fake.email(),
                    phone=fake.phone_number(),
                    decision_maker=random.random() < 0.3  # 30% are decision makers
                )
                contacts.append(contact)
        
        return contacts
    
    def generate_opportunities(self, accounts: List[Account], opportunities_per_account: float = 0.6) -> List[Opportunity]:
        """Generate mock opportunity data."""
        opportunities = []
        
        for account in accounts:
            if random.random() < opportunities_per_account:
                num_opps = random.randint(1, 2)
                for i in range(num_opps):
                    opportunity = Opportunity(
                        opportunity_id=f"OPP{len(opportunities)+1:04d}",
                        account_id=account.account_id,
                        opportunity_name=f"Deal with {account.company_name}",
                        stage=random.choice(self.opportunity_stages),
                        amount=random.uniform(5000, 500000),
                        probability=random.uniform(0.1, 0.9),
                        close_date=fake.date_between(start_date='today', end_date='+180d')
                    )
                    opportunities.append(opportunity)
        
        return opportunities
    
    def generate_products(self, count: int = 20) -> List[Product]:
        """Generate mock product data."""
        products = []
        
        for i in range(count):
            unit_price = random.uniform(100, 10000)
            cost = unit_price * random.uniform(0.3, 0.8)
            margin_percent = ((unit_price - cost) / unit_price) * 100 if unit_price > 0 else 0
            
            product = Product(
                product_id=f"PROD{i+1:03d}",
                product_name=f"{random.choice(['Enterprise', 'Professional', 'Standard'])} {random.choice(['Software', 'Hardware', 'Service'])} {i+1}",
                category=random.choice(self.product_categories),
                unit_price=unit_price,
                cost=cost,
                margin_percent=margin_percent,
                stock_quantity=random.randint(0, 1000),
                reorder_point=random.randint(10, 100)
            )
            products.append(product)
        
        return products
    
    def generate_orders(self, accounts: List[Account], products: List[Product], orders_per_account: float = 4.0) -> List[Order]:
        """Generate mock order data."""
        orders = []
        
        for account in accounts:
            num_orders = int(random.expovariate(1.0 / orders_per_account))
            for i in range(max(0, num_orders)):
                order_date = fake.date_between(start_date='-365d', end_date='today')
                
                # Calculate total amount based on random items
                num_items = random.randint(1, 5)
                total_amount = 0
                
                for _ in range(num_items):
                    product = random.choice(products)
                    quantity = random.randint(1, 10)
                    total_amount += product.unit_price * quantity
                
                order = Order(
                    order_id=f"ORD{len(orders)+1:04d}",
                    account_id=account.account_id,
                    order_date=order_date,
                    ship_date=fake.date_between(start_date=order_date, end_date='today') if random.random() > 0.2 else None,
                    total_amount=total_amount,
                    status=random.choice(self.order_statuses),
                    payment_status=random.choice(self.payment_statuses)
                )
                orders.append(order)
        
        return orders
    
    def generate_order_items(self, orders: List[Order], products: List[Product]) -> List[OrderItem]:
        """Generate mock order item data."""
        order_items = []
        
        for order in orders:
            num_items = random.randint(1, 5)
            
            for i in range(num_items):
                product = random.choice(products)
                quantity = random.randint(1, 10)
                unit_price = product.unit_price
                discount_percent = random.uniform(0, 20)  # 0-20% discount
                line_total = unit_price * quantity * (1 - discount_percent / 100)
                
                order_item = OrderItem(
                    item_id=f"ITM{len(order_items)+1:05d}",
                    order_id=order.order_id,
                    product_id=product.product_id,
                    quantity=quantity,
                    unit_price=unit_price,
                    discount_percent=discount_percent,
                    line_total=line_total
                )
                order_items.append(order_item)
        
        return order_items
    
    def generate_sales_notes(self, accounts: List[Account], contacts: List[Contact], notes_per_account: float = 1.0) -> List[SalesNote]:
        """Generate mock sales note data."""
        notes = []
        
        for account in accounts:
            num_notes = int(random.expovariate(1.0 / notes_per_account))
            account_contacts = [c for c in contacts if c.account_id == account.account_id]
            
            for i in range(max(0, num_notes)):
                contact = random.choice(account_contacts) if account_contacts else None
                
                note = SalesNote(
                    note_id=f"NOTE{len(notes)+1:04d}",
                    account_id=account.account_id,
                    contact_id=contact.contact_id if contact else None,
                    note_date=fake.date_time_between(start_date='-180d', end_date='now'),
                    note_type=random.choice(self.note_types),
                    note_text=fake.paragraph(nb_sentences=3),
                    next_steps=fake.sentence(),
                    sentiment=random.choice(self.sentiments)
                )
                notes.append(note)
        
        return notes

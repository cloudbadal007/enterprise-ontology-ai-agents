"""Script to load seed data into PostgreSQL."""

import sys
import os
import csv
import psycopg2
from psycopg2.extras import execute_values

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


def load_customers(conn):
    """Load customers from CSV."""
    logger.info("Loading customers...")
    
    cursor = conn.cursor()
    
    with open("data/seed_customers.csv", "r") as f:
        reader = csv.DictReader(f)
        customers = list(reader)
    
    # Insert customers
    for customer in customers:
        cursor.execute("""
            INSERT INTO customers (id, name, tier, email, phone, created_at, total_orders, lifetime_value)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, (
            customer["id"],
            customer["name"],
            customer["tier"],
            customer.get("email"),
            customer.get("phone"),
            customer.get("created_at"),
            customer.get("total_orders", 0),
            customer.get("lifetime_value", 0.0)
        ))
    
    conn.commit()
    logger.info(f"Loaded {len(customers)} customers")


def load_orders(conn):
    """Load orders from CSV."""
    logger.info("Loading orders...")
    
    cursor = conn.cursor()
    
    try:
        with open("data/seed_orders.csv", "r") as f:
            reader = csv.DictReader(f)
            orders = list(reader)
        
        # Insert orders
        for order in orders:
            cursor.execute("""
                INSERT INTO orders (id, customer_id, status, priority, created_at, total_amount)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, (
                order["id"],
                order["customer_id"],
                order["status"],
                order.get("priority", "Normal"),
                order.get("created_at"),
                order.get("total_amount", 0.0)
            ))
        
        conn.commit()
        logger.info(f"Loaded {len(orders)} orders")
    except FileNotFoundError:
        logger.warning("seed_orders.csv not found, skipping orders")


def load_shipments(conn):
    """Load shipments from CSV."""
    logger.info("Loading shipments...")
    
    cursor = conn.cursor()
    
    try:
        with open("data/seed_shipments.csv", "r") as f:
            reader = csv.DictReader(f)
            shipments = list(reader)
        
        # Insert shipments
        for shipment in shipments:
            cursor.execute("""
                INSERT INTO shipments (
                    id, order_id, carrier, status, estimated_delivery,
                    actual_delivery, delay_hours, risk_score, created_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, (
                shipment["id"],
                shipment["order_id"],
                shipment["carrier"],
                shipment["status"],
                shipment.get("estimated_delivery"),
                shipment.get("actual_delivery"),
                shipment.get("delay_hours", 0),
                shipment.get("risk_score", 0.0),
                shipment.get("created_at")
            ))
        
        conn.commit()
        logger.info(f"Loaded {len(shipments)} shipments")
    except FileNotFoundError:
        logger.warning("seed_shipments.csv not found, skipping shipments")


def main():
    """Main function to load all data."""
    logger.info("Starting data load...")
    
    try:
        conn = psycopg2.connect(config.DATABASE_URL)
        
        load_customers(conn)
        load_orders(conn)
        load_shipments(conn)
        
        conn.close()
        logger.info("Data load complete!")
        
    except Exception as e:
        logger.error(f"Data load failed: {e}")
        raise


if __name__ == "__main__":
    main()

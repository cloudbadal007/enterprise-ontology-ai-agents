"""Generate seed data for orders and shipments."""

import csv
import random
from datetime import datetime, timedelta
from typing import List, Tuple

# Customer IDs (1-50)
CUSTOMER_IDS = list(range(1, 51))

# Order statuses
ORDER_STATUSES = ["Pending", "Processing", "Shipped", "Delivered", "Cancelled"]
ORDER_PRIORITIES = ["Low", "Normal", "High", "Urgent"]

# Shipment statuses
SHIPMENT_STATUSES = ["InTransit", "Delayed", "Delivered", "Cancelled"]
CARRIERS = ["FedEx", "UPS", "DHL", "USPS", "Amazon Logistics"]

# Generate orders
def generate_orders(num_orders: int = 200) -> List[Tuple]:
    """Generate order data."""
    orders = []
    base_date = datetime(2024, 1, 1)
    
    for i in range(1, num_orders + 1):
        customer_id = random.choice(CUSTOMER_IDS)
        status = random.choices(
            ORDER_STATUSES,
            weights=[0.1, 0.2, 0.3, 0.35, 0.05]  # More delivered orders
        )[0]
        priority = random.choices(
            ORDER_PRIORITIES,
            weights=[0.2, 0.5, 0.2, 0.1]
        )[0]
        created_at = base_date + timedelta(days=random.randint(0, 90))
        total_amount = round(random.uniform(100.0, 10000.0), 2)
        
        orders.append((
            i,
            customer_id,
            status,
            priority,
            created_at.strftime("%Y-%m-%d %H:%M:%S"),
            total_amount
        ))
    
    return orders

# Generate shipments
def generate_shipments(num_shipments: int = 300) -> List[Tuple]:
    """Generate shipment data."""
    shipments = []
    base_date = datetime(2024, 1, 1)
    
    # First, generate orders to reference
    orders = generate_orders(200)
    order_ids = [o[0] for o in orders]
    
    # Some orders have multiple shipments
    shipment_order_map = []
    for order_id in order_ids:
        num_shipments_for_order = random.choices([1, 2, 3], weights=[0.7, 0.2, 0.1])[0]
        for _ in range(num_shipments_for_order):
            shipment_order_map.append(order_id)
    
    # Limit to requested number
    shipment_order_map = shipment_order_map[:num_shipments]
    
    for i, order_id in enumerate(shipment_order_map, 1):
        carrier = random.choice(CARRIERS)
        status = random.choices(
            SHIPMENT_STATUSES,
            weights=[0.4, 0.15, 0.4, 0.05]  # More in-transit and delivered
        )[0]
        
        created_at = base_date + timedelta(days=random.randint(0, 90))
        estimated_delivery = created_at + timedelta(days=random.randint(1, 7))
        
        # Calculate delay and risk score
        if status == "Delayed":
            delay_hours = random.randint(25, 120)
            actual_delivery = estimated_delivery + timedelta(hours=delay_hours)
            risk_score = round(random.uniform(0.6, 1.0), 2)
        elif status == "Delivered":
            delay_hours = random.randint(0, 24)
            actual_delivery = estimated_delivery + timedelta(hours=random.randint(-12, 12))
            risk_score = round(random.uniform(0.0, 0.3), 2)
        else:  # InTransit or Cancelled
            delay_hours = random.randint(0, 24)
            actual_delivery = None
            if status == "InTransit":
                risk_score = round(random.uniform(0.2, 0.8), 2)
            else:
                risk_score = round(random.uniform(0.7, 1.0), 2)
        
        shipments.append((
            i,
            order_id,
            carrier,
            status,
            estimated_delivery.strftime("%Y-%m-%d %H:%M:%S") if estimated_delivery else None,
            actual_delivery.strftime("%Y-%m-%d %H:%M:%S") if actual_delivery else None,
            delay_hours,
            risk_score,
            created_at.strftime("%Y-%m-%d %H:%M:%S")
        ))
    
    return shipments, orders

# Write to CSV files
if __name__ == "__main__":
    shipments, orders = generate_shipments(300)
    
    # Write orders
    with open("seed_orders.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "customer_id", "status", "priority", "created_at", "total_amount"])
        writer.writerows(orders)
    
    # Write shipments
    with open("seed_shipments.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "id", "order_id", "carrier", "status", "estimated_delivery",
            "actual_delivery", "delay_hours", "risk_score", "created_at"
        ])
        writer.writerows(shipments)
    
    print(f"Generated {len(orders)} orders and {len(shipments)} shipments")

"""Advanced query examples using the ontology agent."""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.ontology.ontology_agent import OntologyAgent
from src.utils.logging import get_logger

logger = get_logger(__name__)


def example_delayed_shipments():
    """Find all delayed shipments using inference."""
    print("\n" + "="*60)
    print("QUERY: Find Delayed Shipments (Using Inference)")
    print("="*60)
    
    agent = OntologyAgent()
    
    # This query uses the Delayed class which is automatically inferred
    # from delay_hours > 24
    results = agent.semantic_query(
        "delayed_shipments",
        {"min_delay_hours": 24}
    )
    
    print(f"\nFound {len(results)} delayed shipments")
    print("\nFirst 5 results:")
    for i, result in enumerate(results[:5], 1):
        print(f"\n{i}. Shipment ID: {result.get('shipmentId')}")
        print(f"   Customer: {result.get('customerName')} ({result.get('tier')})")
        print(f"   Delay Hours: {result.get('delayHours')}")
        print(f"   Risk Score: {result.get('riskScore')}")
        print(f"   Status: {result.get('status')}")


def example_high_risk_shipments():
    """Find high-risk shipments using inference."""
    print("\n" + "="*60)
    print("QUERY: Find High-Risk Shipments (Using Inference)")
    print("="*60)
    
    agent = OntologyAgent()
    
    # This query uses the HighRiskShipment class which is automatically inferred
    # from risk_score > 0.7
    results = agent.semantic_query(
        "high_risk_shipments",
        {"min_risk_score": 0.7}
    )
    
    print(f"\nFound {len(results)} high-risk shipments")
    print("\nFirst 5 results:")
    for i, result in enumerate(results[:5], 1):
        print(f"\n{i}. Shipment ID: {result.get('shipmentId')}")
        print(f"   Customer: {result.get('customerName')} ({result.get('tier')})")
        print(f"   Risk Score: {result.get('riskScore')}")
        print(f"   Delay Hours: {result.get('delayHours')}")


def example_customers_by_tier():
    """Find customers by tier."""
    print("\n" + "="*60)
    print("QUERY: Find VIP Customers")
    print("="*60)
    
    agent = OntologyAgent()
    
    results = agent.semantic_query(
        "customers_by_tier",
        {"tier": "VIP"}
    )
    
    print(f"\nFound {len(results)} VIP customers")
    print("\nFirst 10 customers:")
    for i, result in enumerate(results[:10], 1):
        print(f"{i}. {result.get('customerName')} (ID: {result.get('customerId')})")


def example_relationship_explanation():
    """Explain relationships for an entity."""
    print("\n" + "="*60)
    print("QUERY: Explain Relationships")
    print("="*60)
    
    agent = OntologyAgent()
    
    # Explain relationships for a shipment
    relationships = agent.explain_relationship(1, "Shipment")
    
    print(f"\nRelationships for Shipment ID 1:")
    for rel in relationships:
        print(f"  - {rel.get('relationship')}: {rel.get('relatedEntity')} ({rel.get('relatedType')})")


def example_business_rule_validation():
    """Validate a business rule."""
    print("\n" + "="*60)
    print("QUERY: Validate Business Rule")
    print("="*60)
    
    agent = OntologyAgent()
    
    # Validate that VIP customers don't have too many delayed shipments
    validation = agent.validate_action(
        "vip_delayed_shipment_limit",
        {"max_delayed": 5}
    )
    
    print(f"\nValidation Result:")
    print(f"  Valid: {validation['valid']}")
    print(f"  Violations: {len(validation['violations'])}")
    print(f"  Explanation: {validation['explanation']}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Advanced Query Examples")
    print("="*60)
    
    try:
        example_delayed_shipments()
        example_high_risk_shipments()
        example_customers_by_tier()
        example_relationship_explanation()
        example_business_rule_validation()
        
        print("\n" + "="*60)
        print("All examples completed!")
        print("="*60)
        
    except Exception as e:
        print(f"\nError: {e}")
        print("Note: Make sure the ontology endpoint (Blazegraph) is running")

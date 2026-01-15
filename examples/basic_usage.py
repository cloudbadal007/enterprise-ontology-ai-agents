"""Basic usage examples for both RAG and Ontology agents."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.traditional.rag_agent import RAGAgent
from src.traditional.vector_store import VectorStore
from src.ontology.ontology_agent import OntologyAgent
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


def example_rag_agent():
    """Example using traditional RAG agent."""
    print("\n" + "="*60)
    print("EXAMPLE: Traditional RAG Agent")
    print("="*60)
    
    try:
        # Initialize vector store
        vector_store = VectorStore()
        
        # Initialize RAG agent
        rag_agent = RAGAgent(
            vector_db=vector_store,
            sql_db_url=config.DATABASE_URL
        )
        
        # Find at-risk VIP shipments
        print("\nFinding at-risk VIP shipments using RAG approach...")
        results = rag_agent.find_at_risk_vip_shipments()
        
        print(f"\nFound {len(results)} at-risk VIP shipments")
        print("\nFirst 3 results:")
        for i, result in enumerate(results[:3], 1):
            print(f"\n{i}. Customer: {result.get('customer_name')}")
            print(f"   Shipment ID: {result.get('shipment_id')}")
            print(f"   Risk Score: {result.get('risk_score')}")
            print(f"   Delay Hours: {result.get('delay_hours')}")
        
        # Show costs
        analytics = rag_agent.get_analytics()
        print("\n" + "-"*60)
        print("COST ANALYSIS (RAG Approach):")
        print("-"*60)
        print(f"Total LLM Calls: {analytics['costs']['total_calls']}")
        print(f"Total Cost: ${analytics['costs']['total_cost_usd']}")
        print(f"Calls by Type: {analytics['costs']['calls_by_type']}")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Note: This requires OpenAI API key and vector store setup")


def example_ontology_agent():
    """Example using ontology-powered agent."""
    print("\n" + "="*60)
    print("EXAMPLE: Ontology-Powered Agent")
    print("="*60)
    
    try:
        # Initialize ontology agent
        ontology_agent = OntologyAgent()
        
        # Find at-risk VIP shipments
        print("\nFinding at-risk VIP shipments using Ontology approach...")
        results = ontology_agent.find_at_risk_vip_shipments()
        
        print(f"\nFound {len(results)} at-risk VIP shipments")
        print("\nFirst 3 results:")
        for i, result in enumerate(results[:3], 1):
            print(f"\n{i}. Customer: {result.get('customerName')}")
            print(f"   Shipment ID: {result.get('shipmentId')}")
            print(f"   Risk Score: {result.get('riskScore')}")
            print(f"   Delay Hours: {result.get('delayHours')}")
        
        # Show analytics
        analytics = ontology_agent.get_analytics()
        print("\n" + "-"*60)
        print("COST ANALYSIS (Ontology Approach):")
        print("-"*60)
        print(f"SPARQL Queries: {analytics['sparql_queries']}")
        print(f"LLM Calls: {analytics['llm_calls']}")
        print(f"Total Cost: ${analytics['total_cost_usd']}")
        print(f"\nAdvantages:")
        for advantage in analytics['advantages']:
            print(f"  - {advantage}")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Note: This requires ontology endpoint (Blazegraph) to be running")


def example_comparison():
    """Compare both approaches side by side."""
    print("\n" + "="*60)
    print("COMPARISON: RAG vs Ontology")
    print("="*60)
    
    print("\nTraditional RAG Approach:")
    print("  - Multiple LLM calls required")
    print("  - Vector similarity search")
    print("  - Higher latency")
    print("  - Higher costs")
    print("  - No semantic reasoning")
    
    print("\nOntology-Powered Approach:")
    print("  - Single SPARQL query")
    print("  - Semantic reasoning")
    print("  - Deterministic results")
    print("  - Lower costs")
    print("  - Faster execution")
    print("  - Full audit trail")
    
    print("\n" + "-"*60)
    print("RECOMMENDATION:")
    print("-"*60)
    print("Use ontology-powered approach for:")
    print("  - Structured business queries")
    print("  - Relationship navigation")
    print("  - Rule-based validation")
    print("  - Cost-sensitive applications")
    print("\nUse RAG approach for:")
    print("  - Unstructured text search")
    print("  - Document Q&A")
    print("  - When semantic structure is unavailable")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Enterprise Ontology-Powered AI Agents - Basic Usage")
    print("="*60)
    
    # Run examples
    example_ontology_agent()
    # example_rag_agent()  # Uncomment if you have OpenAI API key
    example_comparison()
    
    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60)

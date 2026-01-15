"""Side-by-side comparison of RAG and Ontology agents."""

import sys
import os
import time
from typing import Dict, Any

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.traditional.rag_agent import RAGAgent
from src.traditional.vector_store import VectorStore
from src.ontology.ontology_agent import OntologyAgent
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


def compare_approaches() -> Dict[str, Any]:
    """
    Compare RAG and Ontology approaches side by side.
    
    Returns:
        Comparison results with metrics
    """
    print("\n" + "="*80)
    print("COMPARISON: RAG vs Ontology-Powered Agents")
    print("="*80)
    
    results = {
        "rag": {},
        "ontology": {},
        "improvement": {}
    }
    
    # Test query
    query = "Find VIP customer shipments that are at risk"
    print(f"\nQuery: {query}")
    print("\n" + "-"*80)
    
    # RAG Approach
    print("\n[1] Traditional RAG Approach")
    print("-"*80)
    
    try:
        rag_start = time.time()
        
        vector_store = VectorStore()
        rag_agent = RAGAgent(vector_store, config.DATABASE_URL)
        rag_results = rag_agent.find_at_risk_vip_shipments()
        rag_analytics = rag_agent.get_analytics()
        
        rag_time = time.time() - rag_start
        
        results["rag"] = {
            "results_count": len(rag_results),
            "execution_time": rag_time,
            "llm_calls": rag_analytics["costs"]["total_calls"],
            "total_cost": rag_analytics["costs"]["total_cost_usd"],
            "approach": rag_analytics["approach"]
        }
        
        print(f"  Results: {len(rag_results)}")
        print(f"  Execution Time: {rag_time:.2f}s")
        print(f"  LLM Calls: {rag_analytics['costs']['total_calls']}")
        print(f"  Total Cost: ${rag_analytics['costs']['total_cost_usd']}")
        
    except Exception as e:
        print(f"  Error: {e}")
        print("  (RAG approach requires OpenAI API key)")
        results["rag"] = {"error": str(e)}
    
    # Ontology Approach
    print("\n[2] Ontology-Powered Approach")
    print("-"*80)
    
    try:
        ontology_start = time.time()
        
        ontology_agent = OntologyAgent()
        ontology_results = ontology_agent.find_at_risk_vip_shipments()
        ontology_analytics = ontology_agent.get_analytics()
        
        ontology_time = time.time() - ontology_start
        
        results["ontology"] = {
            "results_count": len(ontology_results),
            "execution_time": ontology_time,
            "sparql_queries": ontology_analytics["sparql_queries"],
            "llm_calls": ontology_analytics["llm_calls"],
            "total_cost": ontology_analytics["total_cost_usd"],
            "approach": ontology_analytics["approach"]
        }
        
        print(f"  Results: {len(ontology_results)}")
        print(f"  Execution Time: {ontology_time:.2f}s")
        print(f"  SPARQL Queries: {ontology_analytics['sparql_queries']}")
        print(f"  LLM Calls: {ontology_analytics['llm_calls']}")
        print(f"  Total Cost: ${ontology_analytics['total_cost_usd']}")
        
    except Exception as e:
        print(f"  Error: {e}")
        print("  (Ontology approach requires Blazegraph endpoint)")
        results["ontology"] = {"error": str(e)}
    
    # Calculate improvements
    if "error" not in results["rag"] and "error" not in results["ontology"]:
        rag_cost = results["rag"]["total_cost"]
        ontology_cost = results["ontology"]["total_cost"]
        
        if rag_cost > 0:
            cost_reduction = ((rag_cost - ontology_cost) / rag_cost) * 100
            results["improvement"]["cost_reduction_percent"] = cost_reduction
        
        rag_time = results["rag"]["execution_time"]
        ontology_time = results["ontology"]["execution_time"]
        
        if rag_time > 0:
            speed_improvement = ((rag_time - ontology_time) / rag_time) * 100
            results["improvement"]["speed_improvement_percent"] = speed_improvement
        
        # Print comparison
        print("\n" + "="*80)
        print("COMPARISON SUMMARY")
        print("="*80)
        
        if "cost_reduction_percent" in results["improvement"]:
            print(f"\nCost Reduction: {results['improvement']['cost_reduction_percent']:.1f}%")
            print(f"  RAG: ${rag_cost:.4f}")
            print(f"  Ontology: ${ontology_cost:.4f}")
        
        if "speed_improvement_percent" in results["improvement"]:
            print(f"\nSpeed Improvement: {results['improvement']['speed_improvement_percent']:.1f}%")
            print(f"  RAG: {rag_time:.2f}s")
            print(f"  Ontology: {ontology_time:.2f}s")
        
        print(f"\nLLM Calls Reduction:")
        print(f"  RAG: {results['rag']['llm_calls']} calls")
        print(f"  Ontology: {results['ontology']['llm_calls']} calls")
        
        if results["rag"]["llm_calls"] > 0:
            calls_reduction = ((results["rag"]["llm_calls"] - results["ontology"]["llm_calls"]) / 
                             results["rag"]["llm_calls"]) * 100
            print(f"  Reduction: {calls_reduction:.1f}%")
    
    return results


if __name__ == "__main__":
    print("\n" + "="*80)
    print("Agent Comparison Tool")
    print("="*80)
    
    results = compare_approaches()
    
    print("\n" + "="*80)
    print("Comparison completed!")
    print("="*80)

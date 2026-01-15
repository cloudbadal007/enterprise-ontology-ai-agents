"""Cost analysis and benchmarking tools."""

import time
from typing import Dict, Any, List
from src.ontology.ontology_agent import OntologyAgent
from src.utils.logging import get_logger

logger = get_logger(__name__)


class CostAnalyzer:
    """Analyze costs and performance of ontology vs RAG approaches."""

    def __init__(self):
        """Initialize cost analyzer."""
        self.ontology_agent = OntologyAgent()
        self.results: List[Dict[str, Any]] = []

    def run_benchmark(self, num_queries: int = 100) -> Dict[str, Any]:
        """
        Run benchmark with multiple queries.

        Args:
            num_queries: Number of queries to execute

        Returns:
            Benchmark results
        """
        logger.info(f"Running benchmark with {num_queries} queries")
        
        total_time = 0
        total_cost = 0
        
        for i in range(num_queries):
            start = time.time()
            results = self.ontology_agent.find_at_risk_vip_shipments()
            elapsed = time.time() - start
            
            analytics = self.ontology_agent.get_analytics()
            
            total_time += elapsed
            total_cost += analytics["total_cost_usd"]
            
            if (i + 1) % 10 == 0:
                logger.info(f"Completed {i + 1}/{num_queries} queries")
        
        return {
            "num_queries": num_queries,
            "total_time": total_time,
            "average_time": total_time / num_queries,
            "total_cost": total_cost,
            "average_cost": total_cost / num_queries,
            "queries_per_second": num_queries / total_time
        }

    def compare_with_rag(self, num_queries: int = 100) -> Dict[str, Any]:
        """
        Compare ontology approach with RAG approach.

        Args:
            num_queries: Number of queries to compare

        Returns:
            Comparison results
        """
        logger.info("Running comparison benchmark")
        
        # Ontology approach
        ontology_benchmark = self.run_benchmark(num_queries)
        
        # RAG approach (estimated)
        # In reality, this would require actual RAG agent execution
        # For now, we estimate based on typical RAG costs
        estimated_llm_calls_per_query = 4
        estimated_cost_per_llm_call = 0.015  # Approximate
        
        rag_total_cost = num_queries * estimated_llm_calls_per_query * estimated_cost_per_llm_call
        rag_total_time = num_queries * 5  # Estimated 5 seconds per query
        
        return {
            "ontology": ontology_benchmark,
            "rag_estimated": {
                "num_queries": num_queries,
                "total_time": rag_total_time,
                "average_time": 5.0,
                "total_cost": rag_total_cost,
                "average_cost": rag_total_cost / num_queries,
                "queries_per_second": num_queries / rag_total_time
            },
            "savings": {
                "cost_reduction": rag_total_cost - ontology_benchmark["total_cost"],
                "cost_reduction_percent": ((rag_total_cost - ontology_benchmark["total_cost"]) / rag_total_cost) * 100,
                "time_reduction": rag_total_time - ontology_benchmark["total_time"],
                "time_reduction_percent": ((rag_total_time - ontology_benchmark["total_time"]) / rag_total_time) * 100
            }
        }

    def generate_report(self, comparison: Dict[str, Any]) -> str:
        """
        Generate a human-readable report.

        Args:
            comparison: Comparison results

        Returns:
            Formatted report string
        """
        report = "\n" + "="*80 + "\n"
        report += "COST ANALYSIS REPORT\n"
        report += "="*80 + "\n\n"
        
        report += f"Number of Queries: {comparison['ontology']['num_queries']}\n\n"
        
        report += "ONTOLOGY APPROACH:\n"
        report += f"  Total Time: {comparison['ontology']['total_time']:.2f}s\n"
        report += f"  Average Time: {comparison['ontology']['average_time']:.4f}s\n"
        report += f"  Total Cost: ${comparison['ontology']['total_cost']:.4f}\n"
        report += f"  Average Cost: ${comparison['ontology']['average_cost']:.6f}\n"
        report += f"  Queries/Second: {comparison['ontology']['queries_per_second']:.2f}\n\n"
        
        report += "RAG APPROACH (Estimated):\n"
        report += f"  Total Time: {comparison['rag_estimated']['total_time']:.2f}s\n"
        report += f"  Average Time: {comparison['rag_estimated']['average_time']:.2f}s\n"
        report += f"  Total Cost: ${comparison['rag_estimated']['total_cost']:.4f}\n"
        report += f"  Average Cost: ${comparison['rag_estimated']['average_cost']:.6f}\n"
        report += f"  Queries/Second: {comparison['rag_estimated']['queries_per_second']:.2f}\n\n"
        
        report += "SAVINGS:\n"
        report += f"  Cost Reduction: ${comparison['savings']['cost_reduction']:.4f}\n"
        report += f"  Cost Reduction: {comparison['savings']['cost_reduction_percent']:.1f}%\n"
        report += f"  Time Reduction: {comparison['savings']['time_reduction']:.2f}s\n"
        report += f"  Time Reduction: {comparison['savings']['time_reduction_percent']:.1f}%\n\n"
        
        report += "="*80 + "\n"
        
        return report


if __name__ == "__main__":
    analyzer = CostAnalyzer()
    
    print("Running cost analysis...")
    comparison = analyzer.compare_with_rag(num_queries=100)
    
    report = analyzer.generate_report(comparison)
    print(report)

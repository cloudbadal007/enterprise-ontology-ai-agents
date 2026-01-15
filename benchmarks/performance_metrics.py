"""Performance metrics and monitoring."""

import time
from typing import Dict, Any
from src.ontology.ontology_agent import OntologyAgent
from src.utils.logging import get_logger

logger = get_logger(__name__)


class PerformanceMonitor:
    """Monitor performance metrics for ontology agent."""

    def __init__(self):
        """Initialize performance monitor."""
        self.agent = OntologyAgent()
        self.metrics: Dict[str, Any] = {
            "queries_executed": 0,
            "total_time": 0,
            "average_time": 0,
            "min_time": float('inf'),
            "max_time": 0,
            "errors": 0
        }

    def measure_query(self, query_func, *args, **kwargs) -> Dict[str, Any]:
        """
        Measure performance of a query.

        Args:
            query_func: Query function to measure
            *args: Arguments for query function
            **kwargs: Keyword arguments for query function

        Returns:
            Query results with performance metrics
        """
        start = time.time()
        
        try:
            results = query_func(*args, **kwargs)
            elapsed = time.time() - start
            
            # Update metrics
            self.metrics["queries_executed"] += 1
            self.metrics["total_time"] += elapsed
            self.metrics["average_time"] = self.metrics["total_time"] / self.metrics["queries_executed"]
            self.metrics["min_time"] = min(self.metrics["min_time"], elapsed)
            self.metrics["max_time"] = max(self.metrics["max_time"], elapsed)
            
            return {
                "results": results,
                "performance": {
                    "execution_time": elapsed,
                    "results_count": len(results) if isinstance(results, list) else 1
                }
            }
            
        except Exception as e:
            self.metrics["errors"] += 1
            logger.error(f"Query failed: {e}")
            raise

    def get_metrics(self) -> Dict[str, Any]:
        """
        Get current performance metrics.

        Returns:
            Performance metrics dictionary
        """
        return {
            **self.metrics,
            "queries_per_second": (
                self.metrics["queries_executed"] / self.metrics["total_time"]
                if self.metrics["total_time"] > 0 else 0
            ),
            "error_rate": (
                self.metrics["errors"] / self.metrics["queries_executed"]
                if self.metrics["queries_executed"] > 0 else 0
            )
        }

    def reset(self) -> None:
        """Reset performance metrics."""
        self.metrics = {
            "queries_executed": 0,
            "total_time": 0,
            "average_time": 0,
            "min_time": float('inf'),
            "max_time": 0,
            "errors": 0
        }


if __name__ == "__main__":
    monitor = PerformanceMonitor()
    agent = OntologyAgent()
    
    # Measure a few queries
    for i in range(10):
        result = monitor.measure_query(agent.find_at_risk_vip_shipments)
        print(f"Query {i+1}: {result['performance']['execution_time']:.4f}s, "
              f"{result['performance']['results_count']} results")
    
    metrics = monitor.get_metrics()
    print("\nPerformance Metrics:")
    print(f"  Queries Executed: {metrics['queries_executed']}")
    print(f"  Average Time: {metrics['average_time']:.4f}s")
    print(f"  Min Time: {metrics['min_time']:.4f}s")
    print(f"  Max Time: {metrics['max_time']:.4f}s")
    print(f"  Queries/Second: {metrics['queries_per_second']:.2f}")
    print(f"  Error Rate: {metrics['error_rate']:.2%}")

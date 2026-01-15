"""Ontology-powered agent with semantic reasoning capabilities."""

from typing import List, Dict, Any, Optional
from rdflib import Graph, Namespace, URIRef
from rdflib.plugins.stores.sparqlstore import SPARQLStore
from SPARQLWrapper import SPARQLWrapper, JSON
from src.ontology.sparql_queries import SPARQLQueries
from src.ontology.inference_engine import InferenceEngine
from src.utils.logging import get_logger
from src.utils.config import config

logger = get_logger(__name__)

# Define namespace
ENT = Namespace("http://yourcompany.com/ontology#")


class OntologyAgent:
    """
    Ontology-powered agent that uses semantic reasoning instead of RAG.
    
    Key advantages:
    1. Single SPARQL query replaces multiple LLM calls
    2. Deterministic results (no hallucinations)
    3. Automatic inference based on rules
    4. Full audit trail
    5. Lower costs (no LLM calls for query execution)
    """

    def __init__(self, ontology_endpoint: Optional[str] = None):
        """
        Initialize the ontology agent.

        Args:
            ontology_endpoint: SPARQL endpoint URL (defaults to config)
        """
        self.endpoint = ontology_endpoint or config.ONTOLOGY_ENDPOINT
        self.sparql = SPARQLWrapper(self.endpoint)
        self.sparql.setReturnFormat(JSON)
        
        # Load ontology into local graph for inference
        self.ontology_graph = Graph()
        self._load_ontology()
        
        # Initialize inference engine
        self.inference_engine = InferenceEngine(self.ontology_graph)
        
        # Cost tracking (minimal - only for any optional LLM calls)
        self.cost_tracker = {
            "sparql_queries": 0,
            "inference_operations": 0,
            "llm_calls": 0,
            "total_cost": 0.0
        }
        
        logger.info(f"Initialized ontology agent with endpoint: {self.endpoint}")

    def _load_ontology(self) -> None:
        """Load ontology files into the graph."""
        import os
        from src.utils.config import config
        
        ontology_dir = config.ONTOLOGY_DIR
        ontology_files = [
            "enterprise_ontology.ttl",
            "customer_schema.ttl",
            "inference_rules.ttl"
        ]
        
        for filename in ontology_files:
            filepath = os.path.join(ontology_dir, filename)
            if os.path.exists(filepath):
                try:
                    self.ontology_graph.parse(filepath, format="turtle")
                    logger.info(f"Loaded ontology: {filename}")
                except Exception as e:
                    logger.warning(f"Failed to load {filename}: {e}")

    def _execute_sparql(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute a SPARQL query and return results.

        Args:
            query: SPARQL query string

        Returns:
            List of result dictionaries
        """
        try:
            self.sparql.setQuery(query)
            results = self.sparql.query().convert()
            
            self.cost_tracker["sparql_queries"] += 1
            
            # Convert SPARQL results to list of dicts
            bindings = results["results"]["bindings"]
            formatted_results = []
            
            for binding in bindings:
                result_dict = {}
                for key, value in binding.items():
                    # Extract the actual value from SPARQL binding format
                    result_dict[key] = value["value"]
                formatted_results.append(result_dict)
            
            logger.debug(f"SPARQL query returned {len(formatted_results)} results")
            return formatted_results
            
        except Exception as e:
            logger.error(f"SPARQL query failed: {e}")
            logger.error(f"Query was: {query[:200]}...")
            raise

    def find_at_risk_vip_shipments(self) -> List[Dict[str, Any]]:
        """
        Find VIP customer shipments that are at risk.
        
        This is the EFFICIENT approach using a single SPARQL query!
        Compare this with the RAG agent's multiple LLM calls.
        
        Returns:
            List of at-risk VIP shipments
        """
        logger.info("Finding at-risk VIP shipments (Ontology approach)")
        
        # Single SPARQL query does everything:
        # 1. Finds VIP customers (using ent:VIPTier class)
        # 2. Finds their orders (using ent:placedBy property)
        # 3. Finds shipments (using ent:partOfOrder property)
        # 4. Filters for high risk or delays
        # 5. Returns formatted results
        query = SPARQLQueries.find_at_risk_vip_shipments()
        
        results = self._execute_sparql(query)
        
        logger.info(
            f"Found {len(results)} at-risk VIP shipments using ontology approach "
            f"(1 SPARQL query, 0 LLM calls)"
        )
        
        return results

    def semantic_query(
        self, query_type: str, params: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute a semantic query by type.

        Args:
            query_type: Type of query (e.g., 'at_risk_vip', 'delayed_shipments')
            params: Optional parameters for the query

        Returns:
            Query results
        """
        params = params or {}
        
        query_map = {
            "at_risk_vip": SPARQLQueries.find_at_risk_vip_shipments,
            "delayed_shipments": lambda: SPARQLQueries.find_delayed_shipments(
                params.get("min_delay_hours", 24)
            ),
            "high_risk_shipments": lambda: SPARQLQueries.find_high_risk_shipments(
                params.get("min_risk_score", 0.7)
            ),
            "customers_by_tier": lambda: SPARQLQueries.find_customers_by_tier(
                params.get("tier", "VIP")
            ),
        }
        
        if query_type not in query_map:
            raise ValueError(f"Unknown query type: {query_type}")
        
        query = query_map[query_type]()
        return self._execute_sparql(query)

    def validate_action(self, action: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a business action using ontology rules.

        Args:
            action: Action to validate
            context: Context data for validation

        Returns:
            Validation result with explanation
        """
        logger.info(f"Validating action: {action}")
        
        # Use SPARQL to check business rules
        query = SPARQLQueries.validate_business_rule(action, context)
        violations = self._execute_sparql(query)
        
        is_valid = len(violations) == 0
        
        return {
            "valid": is_valid,
            "violations": violations,
            "explanation": self.explain_reasoning(violations) if violations else "Action is valid"
        }

    def explain_relationship(
        self, entity_id: int, entity_type: str
    ) -> List[Dict[str, Any]]:
        """
        Explain relationships for an entity.

        Args:
            entity_id: ID of the entity
            entity_type: Type of entity (Customer, Order, Shipment)

        Returns:
            List of relationships
        """
        query = SPARQLQueries.explain_relationship(entity_id, entity_type)
        return self._execute_sparql(query)

    def explain_reasoning(self, results: List[Dict[str, Any]]) -> str:
        """
        Provide an explanation of how results were derived.

        Args:
            results: Query results to explain

        Returns:
            Explanation string
        """
        if not results:
            return "No results found. The query did not match any entities in the ontology."
        
        explanation = f"Found {len(results)} results using semantic reasoning:\n\n"
        explanation += "1. The ontology defines relationships between entities (Customer, Order, Shipment)\n"
        explanation += "2. Inference rules automatically classify entities (e.g., HighRiskShipment)\n"
        explanation += "3. SPARQL queries traverse these relationships deterministically\n"
        explanation += "4. No LLM calls were required - all reasoning is rule-based\n\n"
        explanation += "This approach provides:\n"
        explanation += "- Deterministic results (no hallucinations)\n"
        explanation += "- Full audit trail\n"
        explanation += "- Lower costs\n"
        explanation += "- Faster execution"
        
        return explanation

    def get_analytics(self) -> Dict[str, Any]:
        """
        Get comprehensive analytics.

        Returns:
            Dictionary with analytics data
        """
        return {
            "agent_type": "Ontology-Powered",
            "sparql_queries": self.cost_tracker["sparql_queries"],
            "inference_operations": self.cost_tracker["inference_operations"],
            "llm_calls": self.cost_tracker["llm_calls"],
            "total_cost_usd": round(self.cost_tracker["total_cost"], 4),
            "approach": "Single SPARQL query with semantic reasoning",
            "advantages": [
                "Deterministic results",
                "No LLM calls for query execution",
                "Automatic inference",
                "Full audit trail",
                "Lower costs",
                "Faster execution"
            ]
        }

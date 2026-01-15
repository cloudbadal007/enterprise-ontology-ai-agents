"""Inference engine for OWL reasoning."""

from typing import List, Optional
from rdflib import Graph, Namespace
from rdflib.plugins.sparql import prepareQuery
import owlrl
from src.utils.logging import get_logger

logger = get_logger(__name__)


class InferenceEngine:
    """
    Inference engine that performs OWL reasoning on the ontology.
    
    This enables automatic classification and rule-based inference
    without requiring LLM calls.
    """

    def __init__(self, ontology_graph: Graph):
        """
        Initialize the inference engine.

        Args:
            ontology_graph: RDF graph containing the ontology
        """
        self.graph = ontology_graph
        self.reasoned_graph: Optional[Graph] = None
        logger.info("Initialized inference engine")

    def materialize_inferences(self) -> Graph:
        """
        Materialize all inferences using OWL reasoning.

        This expands the graph with all inferred triples based on:
        - Class hierarchies
        - Property restrictions
        - Cardinality constraints
        - Custom inference rules

        Returns:
            Expanded graph with all inferences
        """
        if self.reasoned_graph is not None:
            return self.reasoned_graph

        logger.info("Materializing inferences...")
        
        # Create a copy for reasoning
        self.reasoned_graph = Graph()
        self.reasoned_graph += self.graph
        
        # Apply OWL RL reasoning (OWL 2 RL profile)
        # This handles:
        # - Subclass relationships
        # - Property restrictions
        # - Domain/range constraints
        owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(self.reasoned_graph)
        
        original_size = len(self.graph)
        reasoned_size = len(self.reasoned_graph)
        inferred_triples = reasoned_size - original_size
        
        logger.info(
            f"Materialized {inferred_triples} inferred triples "
            f"(from {original_size} to {reasoned_size} total triples)"
        )
        
        return self.reasoned_graph

    def get_inferred_types(self, entity_uri: str) -> List[str]:
        """
        Get all inferred types for an entity.

        Args:
            entity_uri: URI of the entity

        Returns:
            List of type URIs (including inferred types)
        """
        if self.reasoned_graph is None:
            self.materialize_inferences()
        
        from rdflib import RDF
        
        types = []
        for obj in self.reasoned_graph.objects(entity_uri, RDF.type):
            types.append(str(obj))
        
        return types

    def check_classification(self, entity_uri: str, class_uri: str) -> bool:
        """
        Check if an entity is classified as a specific class (including inference).

        Args:
            entity_uri: URI of the entity
            class_uri: URI of the class to check

        Returns:
            True if entity is (or can be inferred to be) of the given type
        """
        inferred_types = self.get_inferred_types(entity_uri)
        return class_uri in inferred_types

    def explain_inference(self, entity_uri: str, inferred_type: str) -> List[str]:
        """
        Explain why an entity was inferred to be of a certain type.

        Args:
            entity_uri: URI of the entity
            inferred_type: URI of the inferred type

        Returns:
            List of explanation strings
        """
        explanations = []
        
        # Check if it's a direct type
        from rdflib import RDF
        if (entity_uri, RDF.type, inferred_type) in self.graph:
            explanations.append(f"Direct type assertion: {entity_uri} is explicitly {inferred_type}")
            return explanations
        
        # Check subclass relationships
        # This is simplified - full explanation would trace through all rules
        explanations.append(
            f"Inferred through OWL reasoning: {entity_uri} satisfies constraints for {inferred_type}"
        )
        
        return explanations

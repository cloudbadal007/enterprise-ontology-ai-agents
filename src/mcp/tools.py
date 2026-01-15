"""MCP tools for ontology access."""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from src.ontology.ontology_agent import OntologyAgent
from src.utils.logging import get_logger

logger = get_logger(__name__)


class QueryOntologyInput(BaseModel):
    """Input for query_ontology tool."""
    query_type: str = Field(..., description="Type of query (at_risk_vip, delayed_shipments, etc.)")
    params: Optional[Dict[str, Any]] = Field(None, description="Optional parameters for the query")


class CheckBusinessRuleInput(BaseModel):
    """Input for check_business_rule tool."""
    rule_name: str = Field(..., description="Name of the business rule to check")
    context: Dict[str, Any] = Field(..., description="Context data for rule validation")


class ExplainRelationshipInput(BaseModel):
    """Input for explain_relationship tool."""
    entity_id: int = Field(..., description="ID of the entity")
    entity_type: str = Field(..., description="Type of entity (Customer, Order, Shipment)")


class SuggestActionsInput(BaseModel):
    """Input for suggest_actions tool."""
    entity_id: int = Field(..., description="ID of the entity")
    entity_type: str = Field(..., description="Type of entity")
    scenario: Optional[str] = Field(None, description="Optional scenario description")


class MCPTools:
    """Collection of MCP tools for ontology access."""

    def __init__(self, ontology_agent: OntologyAgent):
        """
        Initialize MCP tools.

        Args:
            ontology_agent: Ontology agent instance
        """
        self.agent = ontology_agent
        logger.info("Initialized MCP tools")

    def query_ontology(self, input_data: QueryOntologyInput) -> Dict[str, Any]:
        """
        Execute a semantic query on the ontology.

        Args:
            input_data: Query input parameters

        Returns:
            Query results
        """
        logger.info(f"Executing ontology query: {input_data.query_type}")
        
        results = self.agent.semantic_query(
            input_data.query_type,
            input_data.params or {}
        )
        
        return {
            "results": results,
            "count": len(results),
            "explanation": self.agent.explain_reasoning(results)
        }

    def check_business_rule(self, input_data: CheckBusinessRuleInput) -> Dict[str, Any]:
        """
        Validate a business rule using ontology constraints.

        Args:
            input_data: Rule validation input

        Returns:
            Validation result
        """
        logger.info(f"Checking business rule: {input_data.rule_name}")
        
        validation = self.agent.validate_action(
            input_data.rule_name,
            input_data.context
        )
        
        return validation

    def explain_relationship(self, input_data: ExplainRelationshipInput) -> Dict[str, Any]:
        """
        Explain relationships for an entity.

        Args:
            input_data: Relationship explanation input

        Returns:
            Relationship information
        """
        logger.info(f"Explaining relationships for {input_data.entity_type} {input_data.entity_id}")
        
        relationships = self.agent.explain_relationship(
            input_data.entity_id,
            input_data.entity_type
        )
        
        return {
            "entity_id": input_data.entity_id,
            "entity_type": input_data.entity_type,
            "relationships": relationships
        }

    def suggest_actions(self, input_data: SuggestActionsInput) -> Dict[str, Any]:
        """
        Suggest actions based on ontology rules and entity state.

        Args:
            input_data: Action suggestion input

        Returns:
            Suggested actions
        """
        logger.info(f"Suggesting actions for {input_data.entity_type} {input_data.entity_id}")
        
        # Get entity relationships
        relationships = self.agent.explain_relationship(
            input_data.entity_id,
            input_data.entity_type
        )
        
        # Query for similar entities or patterns
        # This is a simplified version - full implementation would use more sophisticated reasoning
        
        suggestions = []
        
        if input_data.entity_type == "Shipment":
            # Check if it's high risk
            high_risk_query = self.agent.semantic_query(
                "high_risk_shipments",
                {"min_risk_score": 0.7}
            )
            
            for result in high_risk_query:
                if str(result.get("shipmentId")) == str(input_data.entity_id):
                    suggestions.append({
                        "action": "Escalate to customer service",
                        "priority": "High",
                        "reason": "High-risk shipment detected"
                    })
                    suggestions.append({
                        "action": "Notify customer proactively",
                        "priority": "Medium",
                        "reason": "Prevent customer complaints"
                    })
        
        return {
            "entity_id": input_data.entity_id,
            "entity_type": input_data.entity_type,
            "suggestions": suggestions,
            "relationships": relationships
        }

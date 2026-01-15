"""Tests for MCP tools."""

import pytest
from unittest.mock import Mock, patch
from src.mcp.tools import (
    MCPTools,
    QueryOntologyInput,
    CheckBusinessRuleInput,
    ExplainRelationshipInput,
    SuggestActionsInput
)
from src.ontology.ontology_agent import OntologyAgent


class TestMCPTools:
    """Test cases for MCPTools."""

    @pytest.fixture
    def mock_ontology_agent(self):
        """Create a mock ontology agent."""
        with patch('src.ontology.ontology_agent.SPARQLWrapper'):
            agent = OntologyAgent()
            return agent

    @pytest.fixture
    def mcp_tools(self, mock_ontology_agent):
        """Create MCP tools instance."""
        return MCPTools(mock_ontology_agent)

    def test_initialization(self, mcp_tools):
        """Test MCP tools initialization."""
        assert mcp_tools is not None
        assert mcp_tools.agent is not None

    @patch('src.ontology.ontology_agent.OntologyAgent.semantic_query')
    def test_query_ontology(self, mock_query, mcp_tools):
        """Test query ontology tool."""
        mock_query.return_value = [
            {"shipmentId": "1", "customerName": "Test", "riskScore": "0.8"}
        ]
        
        input_data = QueryOntologyInput(query_type="at_risk_vip", params={})
        result = mcp_tools.query_ontology(input_data)
        
        assert "results" in result
        assert "count" in result
        assert "explanation" in result
        assert result["count"] == 1

    @patch('src.ontology.ontology_agent.OntologyAgent.validate_action')
    def test_check_business_rule(self, mock_validate, mcp_tools):
        """Test check business rule tool."""
        mock_validate.return_value = {
            "valid": True,
            "violations": [],
            "explanation": "Action is valid"
        }
        
        input_data = CheckBusinessRuleInput(
            rule_name="test_rule",
            context={"test": "data"}
        )
        result = mcp_tools.check_business_rule(input_data)
        
        assert "valid" in result
        assert result["valid"] is True

    @patch('src.ontology.ontology_agent.OntologyAgent.explain_relationship')
    def test_explain_relationship(self, mock_explain, mcp_tools):
        """Test explain relationship tool."""
        mock_explain.return_value = [
            {
                "relationship": "http://test.com/hasOrder",
                "relatedEntity": "http://test.com/Order_1",
                "relatedType": "http://test.com/Order"
            }
        ]
        
        input_data = ExplainRelationshipInput(entity_id=1, entity_type="Customer")
        result = mcp_tools.explain_relationship(input_data)
        
        assert "entity_id" in result
        assert "relationships" in result
        assert result["entity_id"] == 1

    @patch('src.ontology.ontology_agent.OntologyAgent.explain_relationship')
    @patch('src.ontology.ontology_agent.OntologyAgent.semantic_query')
    def test_suggest_actions(self, mock_query, mock_explain, mcp_tools):
        """Test suggest actions tool."""
        mock_explain.return_value = []
        mock_query.return_value = [
            {"shipmentId": "1", "riskScore": "0.85"}
        ]
        
        input_data = SuggestActionsInput(
            entity_id=1,
            entity_type="Shipment",
            scenario="high_risk"
        )
        result = mcp_tools.suggest_actions(input_data)
        
        assert "entity_id" in result
        assert "suggestions" in result
        assert "relationships" in result


class TestMCPInputModels:
    """Test cases for MCP input models."""

    def test_query_ontology_input(self):
        """Test QueryOntologyInput model."""
        input_data = QueryOntologyInput(
            query_type="at_risk_vip",
            params={"min_risk_score": 0.7}
        )
        
        assert input_data.query_type == "at_risk_vip"
        assert input_data.params == {"min_risk_score": 0.7}

    def test_check_business_rule_input(self):
        """Test CheckBusinessRuleInput model."""
        input_data = CheckBusinessRuleInput(
            rule_name="test_rule",
            context={"key": "value"}
        )
        
        assert input_data.rule_name == "test_rule"
        assert input_data.context == {"key": "value"}

    def test_explain_relationship_input(self):
        """Test ExplainRelationshipInput model."""
        input_data = ExplainRelationshipInput(
            entity_id=1,
            entity_type="Customer"
        )
        
        assert input_data.entity_id == 1
        assert input_data.entity_type == "Customer"

    def test_suggest_actions_input(self):
        """Test SuggestActionsInput model."""
        input_data = SuggestActionsInput(
            entity_id=1,
            entity_type="Shipment",
            scenario="high_risk"
        )
        
        assert input_data.entity_id == 1
        assert input_data.entity_type == "Shipment"
        assert input_data.scenario == "high_risk"

"""Tests for ontology-powered agent."""

import pytest
from unittest.mock import Mock, patch
from src.ontology.ontology_agent import OntologyAgent
from src.ontology.sparql_queries import SPARQLQueries


class TestOntologyAgent:
    """Test cases for OntologyAgent."""

    @pytest.fixture
    def mock_agent(self):
        """Create a mock ontology agent."""
        with patch('src.ontology.ontology_agent.SPARQLWrapper'):
            agent = OntologyAgent()
            return agent

    def test_initialization(self, mock_agent):
        """Test agent initialization."""
        assert mock_agent is not None
        assert mock_agent.endpoint is not None

    def test_find_at_risk_vip_shipments_query(self):
        """Test SPARQL query generation."""
        query = SPARQLQueries.find_at_risk_vip_shipments()
        
        assert "SELECT" in query
        assert "VIPTier" in query
        assert "HighRiskShipment" in query or "riskScore" in query
        assert "FILTER" in query

    def test_delayed_shipments_query(self):
        """Test delayed shipments query."""
        query = SPARQLQueries.find_delayed_shipments(min_delay_hours=24)
        
        assert "SELECT" in query
        assert "Delayed" in query
        assert "delayHours" in query

    def test_high_risk_shipments_query(self):
        """Test high-risk shipments query."""
        query = SPARQLQueries.find_high_risk_shipments(min_risk_score=0.7)
        
        assert "SELECT" in query
        assert "HighRiskShipment" in query
        assert "riskScore" in query

    def test_customers_by_tier_query(self):
        """Test customers by tier query."""
        query = SPARQLQueries.find_customers_by_tier("VIP")
        
        assert "SELECT" in query
        assert "VIPTier" in query
        assert "customerId" in query

    def test_explain_relationship_query(self):
        """Test relationship explanation query."""
        query = SPARQLQueries.explain_relationship(1, "Customer")
        
        assert "SELECT" in query
        assert "customerId" in query or "customerid" in query.lower() or "Customer" in query

    @patch('src.ontology.ontology_agent.SPARQLWrapper')
    def test_semantic_query(self, mock_sparql):
        """Test semantic query execution."""
        # Mock SPARQL response
        mock_response = {
            "results": {
                "bindings": [
                    {
                        "shipmentId": {"value": "1"},
                        "customerName": {"value": "Test Customer"},
                        "riskScore": {"value": "0.8"}
                    }
                ]
            }
        }
        
        mock_wrapper = Mock()
        mock_wrapper.query.return_value.convert.return_value = mock_response
        mock_sparql.return_value = mock_wrapper
        
        agent = OntologyAgent()
        results = agent.semantic_query("at_risk_vip", {})
        
        assert len(results) > 0
        assert results[0]["shipmentId"] == "1"

    def test_get_analytics(self, mock_agent):
        """Test analytics retrieval."""
        analytics = mock_agent.get_analytics()
        
        assert "agent_type" in analytics
        assert analytics["agent_type"] == "Ontology-Powered"
        assert "sparql_queries" in analytics
        assert "advantages" in analytics

    @patch('src.ontology.ontology_agent.SPARQLWrapper')
    def test_find_at_risk_vip_shipments(self, mock_sparql):
        """Test find_at_risk_vip_shipments method."""
        mock_response = {
            "results": {
                "bindings": [
                    {
                        "shipmentId": {"value": "1"},
                        "customerName": {"value": "VIP Customer"},
                        "riskScore": {"value": "0.85"}
                    }
                ]
            }
        }
        
        mock_wrapper = Mock()
        mock_wrapper.query.return_value.convert.return_value = mock_response
        mock_sparql.return_value = mock_wrapper
        
        agent = OntologyAgent()
        results = agent.find_at_risk_vip_shipments()
        
        assert len(results) > 0
        assert results[0]["shipmentId"] == "1"

    @patch('src.ontology.ontology_agent.SPARQLWrapper')
    def test_validate_action(self, mock_sparql):
        """Test validate_action method."""
        mock_response = {
            "results": {
                "bindings": []  # No violations
            }
        }
        
        mock_wrapper = Mock()
        mock_wrapper.query.return_value.convert.return_value = mock_response
        mock_sparql.return_value = mock_wrapper
        
        agent = OntologyAgent()
        validation = agent.validate_action("test_rule", {})
        
        assert "valid" in validation
        assert "violations" in validation
        assert "explanation" in validation

    @patch('src.ontology.ontology_agent.SPARQLWrapper')
    def test_explain_relationship(self, mock_sparql):
        """Test explain_relationship method."""
        mock_response = {
            "results": {
                "bindings": [
                    {
                        "relationship": {"value": "http://test.com/hasOrder"},
                        "relatedEntity": {"value": "http://test.com/Order_1"},
                        "relatedType": {"value": "http://test.com/Order"}
                    }
                ]
            }
        }
        
        mock_wrapper = Mock()
        mock_wrapper.query.return_value.convert.return_value = mock_response
        mock_sparql.return_value = mock_wrapper
        
        agent = OntologyAgent()
        relationships = agent.explain_relationship(1, "Customer")
        
        assert len(relationships) > 0

    @patch('src.ontology.ontology_agent.SPARQLWrapper')
    def test_explain_reasoning(self, mock_sparql):
        """Test explain_reasoning method."""
        agent = OntologyAgent()
        results = [{"shipmentId": "1"}]
        
        explanation = agent.explain_reasoning(results)
        
        assert isinstance(explanation, str)
        assert len(explanation) > 0

    @patch('src.ontology.ontology_agent.SPARQLWrapper')
    def test_semantic_query_unknown_type(self, mock_sparql):
        """Test semantic_query with unknown query type."""
        agent = OntologyAgent()
        
        with pytest.raises(ValueError):
            agent.semantic_query("unknown_type", {})

    @patch('src.ontology.ontology_agent.SPARQLWrapper')
    def test_execute_sparql_error_handling(self, mock_sparql):
        """Test SPARQL execution error handling."""
        mock_wrapper = Mock()
        mock_wrapper.query.side_effect = Exception("SPARQL error")
        mock_sparql.return_value = mock_wrapper
        
        agent = OntologyAgent()
        
        with pytest.raises(Exception):
            agent._execute_sparql("SELECT ?x WHERE { ?x ?y ?z }")


class TestSPARQLQueries:
    """Test cases for SPARQL queries."""

    def test_prefixes_included(self):
        """Test that all queries include necessary prefixes."""
        queries = [
            SPARQLQueries.find_at_risk_vip_shipments(),
            SPARQLQueries.find_delayed_shipments(),
            SPARQLQueries.find_high_risk_shipments(),
            SPARQLQueries.find_customers_by_tier("VIP"),
        ]
        
        for query in queries:
            assert "PREFIX ent:" in query
            assert "PREFIX rdf:" in query
            assert "PREFIX rdfs:" in query

    def test_find_at_risk_vip_shipments_structure(self):
        """Test find_at_risk_vip_shipments query structure."""
        query = SPARQLQueries.find_at_risk_vip_shipments()
        
        assert "SELECT" in query
        assert "VIPTier" in query
        assert "WHERE" in query
        assert "FILTER" in query

    def test_find_customers_by_tier_all_tiers(self):
        """Test find_customers_by_tier for all tier types."""
        for tier in ["Standard", "Premium", "VIP"]:
            query = SPARQLQueries.find_customers_by_tier(tier)
            assert f"{tier}Tier" in query

    def test_find_delayed_shipments_with_params(self):
        """Test find_delayed_shipments with different parameters."""
        query1 = SPARQLQueries.find_delayed_shipments(min_delay_hours=24)
        query2 = SPARQLQueries.find_delayed_shipments(min_delay_hours=48)
        
        assert "24" in query1
        assert "48" in query2

    def test_find_high_risk_shipments_with_params(self):
        """Test find_high_risk_shipments with different parameters."""
        query1 = SPARQLQueries.find_high_risk_shipments(min_risk_score=0.7)
        query2 = SPARQLQueries.find_high_risk_shipments(min_risk_score=0.9)
        
        assert "0.7" in query1
        assert "0.9" in query2

    def test_validate_business_rule_query(self):
        """Test validate_business_rule query generation."""
        query = SPARQLQueries.validate_business_rule(
            "vip_delayed_shipment_limit",
            {"max_delayed": 5}
        )
        
        assert "SELECT" in query
        assert "VIPTier" in query or "VIP" in query

    def test_explain_relationship_all_entity_types(self):
        """Test explain_relationship for all entity types."""
        for entity_type in ["Customer", "Order", "Shipment"]:
            query = SPARQLQueries.explain_relationship(1, entity_type)
            assert "SELECT" in query
            assert entity_type.lower() in query.lower()

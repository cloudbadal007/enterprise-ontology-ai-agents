"""Tests for MCP server."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
from src.mcp.ontology_server import app


class TestMCPServer:
    """Test cases for MCP server."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert data["service"] == "Ontology MCP Server"

    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    @patch('src.mcp.ontology_server.mcp_tools.query_ontology')
    def test_query_ontology_endpoint(self, mock_query, client):
        """Test query ontology endpoint."""
        mock_query.return_value = {
            "results": [{"shipmentId": "1"}],
            "count": 1,
            "explanation": "Test explanation"
        }
        
        response = client.post(
            "/tools/query_ontology",
            json={"query_type": "at_risk_vip", "params": {}}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "count" in data

    @patch('src.mcp.ontology_server.mcp_tools.check_business_rule')
    def test_check_business_rule_endpoint(self, mock_check, client):
        """Test check business rule endpoint."""
        mock_check.return_value = {
            "valid": True,
            "violations": [],
            "explanation": "Valid"
        }
        
        response = client.post(
            "/tools/check_business_rule",
            json={
                "rule_name": "test_rule",
                "context": {"test": "data"}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "valid" in data

    @patch('src.mcp.ontology_server.mcp_tools.explain_relationship')
    def test_explain_relationship_endpoint(self, mock_explain, client):
        """Test explain relationship endpoint."""
        mock_explain.return_value = {
            "entity_id": 1,
            "entity_type": "Customer",
            "relationships": []
        }
        
        response = client.post(
            "/tools/explain_relationship",
            json={"entity_id": 1, "entity_type": "Customer"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "entity_id" in data

    @patch('src.mcp.ontology_server.mcp_tools.suggest_actions')
    def test_suggest_actions_endpoint(self, mock_suggest, client):
        """Test suggest actions endpoint."""
        mock_suggest.return_value = {
            "entity_id": 1,
            "entity_type": "Shipment",
            "suggestions": [],
            "relationships": []
        }
        
        response = client.post(
            "/tools/suggest_actions",
            json={"entity_id": 1, "entity_type": "Shipment"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "suggestions" in data

    def test_list_tools_endpoint(self, client):
        """Test list tools endpoint."""
        response = client.get("/tools")
        
        assert response.status_code == 200
        data = response.json()
        assert "tools" in data
        assert len(data["tools"]) > 0

    @patch('src.mcp.ontology_server.ontology_agent.get_analytics')
    def test_analytics_endpoint(self, mock_analytics, client):
        """Test analytics endpoint."""
        mock_analytics.return_value = {
            "agent_type": "Ontology-Powered",
            "sparql_queries": 10,
            "llm_calls": 0,
            "total_cost_usd": 0.0
        }
        
        response = client.get("/analytics")
        
        assert response.status_code == 200
        data = response.json()
        assert "agent_type" in data

    def test_query_ontology_invalid_input(self, client):
        """Test query ontology with invalid input."""
        response = client.post(
            "/tools/query_ontology",
            json={"invalid": "data"}
        )
        
        # Should return 422 (validation error) or 500
        assert response.status_code in [422, 500]

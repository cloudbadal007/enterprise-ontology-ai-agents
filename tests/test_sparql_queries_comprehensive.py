"""Comprehensive tests for SPARQL queries."""

import pytest
from src.ontology.sparql_queries import SPARQLQueries


class TestSPARQLQueriesComprehensive:
    """Comprehensive test cases for SPARQL queries."""

    def test_all_queries_return_strings(self):
        """Test that all query methods return strings."""
        queries = [
            SPARQLQueries.find_at_risk_vip_shipments(),
            SPARQLQueries.find_delayed_shipments(),
            SPARQLQueries.find_high_risk_shipments(),
            SPARQLQueries.find_customers_by_tier("VIP"),
            SPARQLQueries.explain_relationship(1, "Customer"),
            SPARQLQueries.validate_business_rule("test_rule", {}),
        ]
        
        for query in queries:
            assert isinstance(query, str)
            assert len(query) > 0

    def test_queries_contain_where_clause(self):
        """Test that all queries contain WHERE clause."""
        queries = [
            SPARQLQueries.find_at_risk_vip_shipments(),
            SPARQLQueries.find_delayed_shipments(),
            SPARQLQueries.find_high_risk_shipments(),
            SPARQLQueries.find_customers_by_tier("VIP"),
        ]
        
        for query in queries:
            assert "WHERE" in query.upper()

    def test_queries_use_correct_namespace(self):
        """Test that queries use correct namespace prefix."""
        query = SPARQLQueries.find_at_risk_vip_shipments()
        
        assert "ent:" in query
        assert "http://yourcompany.com/ontology#" in query or "ent:" in query

    def test_find_at_risk_vip_shipments_complete(self):
        """Test complete structure of find_at_risk_vip_shipments."""
        query = SPARQLQueries.find_at_risk_vip_shipments()
        
        # Should select multiple variables
        assert "SELECT" in query
        assert "DISTINCT" in query or "shipmentId" in query.lower()
        
        # Should filter for VIP and risk
        assert "VIPTier" in query or "VIP" in query
        assert "riskScore" in query or "risk" in query.lower()

    def test_find_delayed_shipments_filters(self):
        """Test delayed shipments query has proper filters."""
        query = SPARQLQueries.find_delayed_shipments(min_delay_hours=24)
        
        assert "Delayed" in query
        assert "delayHours" in query
        assert "24" in query

    def test_find_high_risk_shipments_filters(self):
        """Test high-risk shipments query has proper filters."""
        query = SPARQLQueries.find_high_risk_shipments(min_risk_score=0.7)
        
        assert "HighRiskShipment" in query or "riskScore" in query
        assert "0.7" in query

    def test_customers_by_tier_all_variants(self):
        """Test customers_by_tier for all tier variants."""
        tiers = ["Standard", "Premium", "VIP"]
        
        for tier in tiers:
            query = SPARQLQueries.find_customers_by_tier(tier)
            assert f"{tier}Tier" in query or tier in query

    def test_explain_relationship_structure(self):
        """Test explain_relationship query structure."""
        query = SPARQLQueries.explain_relationship(1, "Customer")
        
        assert "SELECT" in query
        assert "relationship" in query.lower()
        assert "1" in query

    def test_validate_business_rule_structure(self):
        """Test validate_business_rule query structure."""
        query = SPARQLQueries.validate_business_rule("test_rule", {})
        
        assert "SELECT" in query
        # Should have some structure even if rule-specific

    def test_queries_are_valid_sparql_syntax(self):
        """Test that queries have basic SPARQL syntax elements."""
        queries = [
            SPARQLQueries.find_at_risk_vip_shipments(),
            SPARQLQueries.find_delayed_shipments(),
        ]
        
        for query in queries:
            # Basic SPARQL structure checks
            assert "SELECT" in query.upper()
            assert "WHERE" in query.upper() or "{" in query
            assert "}" in query

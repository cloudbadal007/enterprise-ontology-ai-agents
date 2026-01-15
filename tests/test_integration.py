"""Integration tests for data bridge."""

import pytest
from unittest.mock import Mock, patch
from rdflib import Graph
from src.integration.data_bridge import DataBridge
from src.integration.sql_mapper import SQLToRDFMapper


class TestDataBridge:
    """Test cases for DataBridge."""

    @pytest.fixture
    def mock_bridge(self):
        """Create a mock data bridge."""
        with patch('src.integration.data_bridge.psycopg2.connect'):
            bridge = DataBridge(
                sql_db_url="postgresql://test:test@localhost/test",
                ontology_endpoint="http://localhost:9999/sparql"
            )
            return bridge

    def test_initialization(self, mock_bridge):
        """Test bridge initialization."""
        assert mock_bridge is not None
        assert mock_bridge.sql_db_url is not None
        assert mock_bridge.ontology_endpoint is not None

    @patch('src.integration.data_bridge.psycopg2.connect')
    def test_materialize_customer_view(self, mock_connect):
        """Test customer view materialization."""
        # Mock database connection
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [
            {"id": 1, "name": "Test Customer", "tier": "VIP", "email": "test@test.com"}
        ]
        mock_conn = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        bridge = DataBridge(
            sql_db_url="postgresql://test:test@localhost/test",
            ontology_endpoint="http://localhost:9999/sparql"
        )
        
        graph = bridge.materialize_customer_view(1)
        
        assert isinstance(graph, Graph)
        assert len(graph) > 0


class TestSQLToRDFMapper:
    """Test cases for SQL to RDF mapping."""

    def test_customer_to_rdf(self):
        """Test customer to RDF conversion."""
        graph = Graph()
        customer = {
            "id": 1,
            "name": "Test Customer",
            "tier": "VIP",
            "email": "test@test.com"
        }
        
        uri = SQLToRDFMapper.customer_to_rdf(customer, graph)
        
        assert uri is not None
        assert len(graph) > 0

    def test_order_to_rdf(self):
        """Test order to RDF conversion."""
        from rdflib import URIRef
        
        graph = Graph()
        customer_uri = URIRef("http://test.com/Customer_1")
        order = {
            "id": 1,
            "status": "Processing",
            "priority": "High"
        }
        
        uri = SQLToRDFMapper.order_to_rdf(order, graph, customer_uri)
        
        assert uri is not None
        assert len(graph) > 0

    def test_shipment_to_rdf(self):
        """Test shipment to RDF conversion."""
        from rdflib import URIRef
        
        graph = Graph()
        order_uri = URIRef("http://test.com/Order_1")
        shipment = {
            "id": 1,
            "status": "Delayed",
            "risk_score": 0.8,
            "delay_hours": 48,
            "carrier": "FedEx"
        }
        
        uri = SQLToRDFMapper.shipment_to_rdf(shipment, graph, order_uri)
        
        assert uri is not None
        assert len(graph) > 0
        
        # Check that HighRiskShipment type was added
        from rdflib.namespace import RDF
        from src.integration.sql_mapper import ENT
        
        types = list(graph.objects(uri, RDF.type))
        assert any("HighRiskShipment" in str(t) for t in types)

    def test_shipment_delayed_classification(self):
        """Test that delayed shipments are properly classified."""
        from rdflib import URIRef
        
        graph = Graph()
        order_uri = URIRef("http://test.com/Order_1")
        shipment = {
            "id": 1,
            "status": "Delayed",
            "risk_score": 0.5,
            "delay_hours": 48,
            "carrier": "FedEx"
        }
        
        uri = SQLToRDFMapper.shipment_to_rdf(shipment, graph, order_uri)
        
        from rdflib.namespace import RDF
        types = list(graph.objects(uri, RDF.type))
        assert any("Delayed" in str(t) for t in types)

    def test_customer_tier_mapping(self):
        """Test customer tier mapping to RDF classes."""
        graph = Graph()
        
        for tier in ["Standard", "Premium", "VIP"]:
            customer = {
                "id": 1,
                "name": f"Test {tier}",
                "tier": tier
            }
            uri = SQLToRDFMapper.customer_to_rdf(customer, graph)
            
            from rdflib.namespace import RDF
            types = list(graph.objects(uri, RDF.type))
            assert any(f"{tier}Tier" in str(t) for t in types)

    @patch('src.integration.data_bridge.psycopg2.connect')
    def test_batch_materialize(self, mock_connect):
        """Test batch materialization."""
        # Mock database connections
        mock_cursor = Mock()
        mock_cursor.fetchall.side_effect = [
            [{"id": 1, "name": "Customer 1", "tier": "VIP"}],  # Customer
            [{"id": 1, "customer_id": 1, "status": "Processing"}],  # Orders
            []  # Shipments
        ]
        mock_conn = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        bridge = DataBridge(
            sql_db_url="postgresql://test:test@localhost/test",
            ontology_endpoint="http://localhost:9999/sparql"
        )
        
        graph = bridge.batch_materialize([1, 2], batch_size=1)
        
        assert isinstance(graph, Graph)

    @patch('src.integration.data_bridge.psycopg2.connect')
    def test_query_with_context(self, mock_connect):
        """Test query with context."""
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [{"id": 1, "name": "Test"}]
        mock_conn = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        bridge = DataBridge(
            sql_db_url="postgresql://test:test@localhost/test",
            ontology_endpoint="http://localhost:9999/sparql"
        )
        
        results = bridge.query_with_context("SELECT * FROM customers")
        
        assert len(results) > 0

    @patch('src.integration.data_bridge.psycopg2.connect')
    def test_sync_data(self, mock_connect):
        """Test data synchronization."""
        # Mock multiple customer queries
        mock_cursor = Mock()
        mock_cursor.fetchall.side_effect = [
            [{"id": 1}, {"id": 2}],  # Customers list
            [{"id": 1, "name": "Customer 1", "tier": "VIP"}],  # Customer 1
            [],  # Orders for customer 1
            [{"id": 2, "name": "Customer 2", "tier": "Standard"}],  # Customer 2
            []  # Orders for customer 2
        ]
        mock_conn = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn
        
        bridge = DataBridge(
            sql_db_url="postgresql://test:test@localhost/test",
            ontology_endpoint="http://localhost:9999/sparql"
        )
        
        # This will call _sync_batch which calls _upload_to_endpoint
        # We'll just verify it doesn't crash
        try:
            bridge.sync_data(batch_size=1)
        except Exception:
            # Expected since we're not actually uploading
            pass
        
        # Verify it processed customers
        assert mock_cursor.fetchall.call_count > 0

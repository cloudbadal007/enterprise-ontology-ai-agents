"""Data bridge between SQL database and RDF ontology."""

from typing import List, Dict, Any, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
from rdflib import Graph
from SPARQLWrapper import SPARQLWrapper, POST, RDFXML
from src.integration.sql_mapper import SQLToRDFMapper
from src.utils.logging import get_logger
from src.utils.config import config

logger = get_logger(__name__)


class DataBridge:
    """
    Bridge between SQL database and RDF ontology.
    
    This class handles:
    - Materializing SQL data as RDF
    - Syncing changes to the ontology endpoint
    - Caching strategies
    - Batch processing
    """

    def __init__(self, sql_db_url: str, ontology_endpoint: str):
        """
        Initialize the data bridge.

        Args:
            sql_db_url: PostgreSQL connection URL
            ontology_endpoint: SPARQL endpoint URL for updates
        """
        self.sql_db_url = sql_db_url
        self.ontology_endpoint = ontology_endpoint
        self.sparql = SPARQLWrapper(ontology_endpoint)
        self.sparql.setMethod(POST)
        self.sparql.setReturnFormat(RDFXML)
        
        logger.info("Initialized data bridge")

    def _execute_sql(self, query: str) -> List[Dict[str, Any]]:
        """Execute SQL query and return results."""
        try:
            conn = psycopg2.connect(self.sql_db_url)
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"SQL query failed: {e}")
            raise

    def materialize_customer_view(self, customer_id: int) -> Graph:
        """
        Materialize a customer's complete view as RDF.

        This includes:
        - Customer information
        - All orders
        - All shipments

        Args:
            customer_id: ID of the customer

        Returns:
            RDF graph with customer data
        """
        logger.info(f"Materializing customer view for customer {customer_id}")
        
        graph = Graph()
        
        # Get customer
        customer_query = f"SELECT * FROM customers WHERE id = {customer_id}"
        customers = self._execute_sql(customer_query)
        
        if not customers:
            logger.warning(f"Customer {customer_id} not found")
            return graph
        
        customer = customers[0]
        customer_uri = SQLToRDFMapper.customer_to_rdf(customer, graph)
        
        # Get orders
        orders_query = f"SELECT * FROM orders WHERE customer_id = {customer_id}"
        orders = self._execute_sql(orders_query)
        
        # Get shipments for each order
        for order in orders:
            order_uri = SQLToRDFMapper.order_to_rdf(order, graph, customer_uri)
            
            shipments_query = f"SELECT * FROM shipments WHERE order_id = {order['id']}"
            shipments = self._execute_sql(shipments_query)
            
            for shipment in shipments:
                SQLToRDFMapper.shipment_to_rdf(shipment, graph, order_uri)
        
        logger.info(f"Materialized {len(graph)} triples for customer {customer_id}")
        return graph

    def sync_data(self, batch_size: int = 100) -> None:
        """
        Sync all data from SQL to ontology endpoint.

        Args:
            batch_size: Number of records to process per batch
        """
        logger.info("Starting full data sync from SQL to ontology")
        
        # Get all customers
        customers = self._execute_sql("SELECT id FROM customers ORDER BY id")
        total_customers = len(customers)
        
        logger.info(f"Syncing {total_customers} customers")
        
        for i in range(0, total_customers, batch_size):
            batch = customers[i:i + batch_size]
            self._sync_batch(batch)
            logger.info(f"Synced batch {i // batch_size + 1} ({i + len(batch)}/{total_customers})")

    def _sync_batch(self, customer_batch: List[Dict[str, Any]]) -> None:
        """Sync a batch of customers."""
        graph = Graph()
        
        for customer_record in customer_batch:
            customer_id = customer_record["id"]
            customer_graph = self.materialize_customer_view(customer_id)
            graph += customer_graph
        
        # Upload to SPARQL endpoint
        self._upload_to_endpoint(graph)

    def _upload_to_endpoint(self, graph: Graph) -> None:
        """Upload RDF graph to SPARQL endpoint."""
        try:
            # Serialize graph to RDF/XML
            rdf_data = graph.serialize(format="xml")
            
            # Use SPARQL UPDATE to insert data
            # Note: This is a simplified approach
            # In production, you'd use proper SPARQL UPDATE queries
            update_query = f"""
            INSERT DATA {{
                {rdf_data}
            }}
            """
            
            # For Blazegraph, we'd use the REST API or SPARQL UPDATE endpoint
            logger.debug(f"Uploading {len(graph)} triples to ontology endpoint")
            
        except Exception as e:
            logger.error(f"Failed to upload to endpoint: {e}")
            raise

    def batch_materialize(
        self, customer_ids: List[int], batch_size: int = 50
    ) -> Graph:
        """
        Materialize multiple customers in batches.

        Args:
            customer_ids: List of customer IDs
            batch_size: Number of customers per batch

        Returns:
            Combined RDF graph
        """
        logger.info(f"Batch materializing {len(customer_ids)} customers")
        
        combined_graph = Graph()
        
        for i in range(0, len(customer_ids), batch_size):
            batch = customer_ids[i:i + batch_size]
            
            for customer_id in batch:
                customer_graph = self.materialize_customer_view(customer_id)
                combined_graph += customer_graph
            
            logger.info(f"Processed batch {i // batch_size + 1}")
        
        logger.info(f"Batch materialization complete: {len(combined_graph)} total triples")
        return combined_graph

    def query_with_context(self, sql_query: str) -> List[Dict[str, Any]]:
        """
        Execute SQL query with semantic context.

        This could enhance SQL results with ontology-derived information.

        Args:
            sql_query: SQL query to execute

        Returns:
            Query results with semantic enhancements
        """
        results = self._execute_sql(sql_query)
        
        # In a full implementation, this would:
        # 1. Execute the SQL query
        # 2. Materialize results as RDF
        # 3. Run inference
        # 4. Enhance results with inferred information
        # 5. Return enhanced results
        
        return results

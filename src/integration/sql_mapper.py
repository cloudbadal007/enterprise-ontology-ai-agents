"""SQL to RDF mapping utilities."""

from typing import Dict, Any, List
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD
from src.utils.logging import get_logger

logger = get_logger(__name__)

# Define namespace
ENT = Namespace("http://yourcompany.com/ontology#")


class SQLToRDFMapper:
    """Maps SQL database records to RDF triples."""

    @staticmethod
    def customer_to_rdf(customer: Dict[str, Any], graph: Graph) -> URIRef:
        """
        Convert a customer record to RDF.

        Args:
            customer: Customer dictionary from SQL
            graph: RDF graph to add triples to

        Returns:
            Customer URI
        """
        customer_id = customer["id"]
        customer_uri = URIRef(f"http://yourcompany.com/ontology#Customer_{customer_id}")
        
        # Add type
        tier = customer.get("tier", "Standard")
        tier_class = URIRef(f"http://yourcompany.com/ontology#{tier}Tier")
        graph.add((customer_uri, RDF.type, tier_class))
        graph.add((customer_uri, RDF.type, ENT.Customer))
        
        # Add properties
        graph.add((customer_uri, ENT.customerId, Literal(customer_id, datatype=XSD.integer)))
        graph.add((customer_uri, RDFS.label, Literal(customer.get("name", ""), datatype=XSD.string)))
        graph.add((customer_uri, ENT.hasTier, Literal(tier, datatype=XSD.string)))
        
        if customer.get("email"):
            graph.add((customer_uri, ENT.hasEmail, Literal(customer["email"], datatype=XSD.string)))
        if customer.get("phone"):
            graph.add((customer_uri, ENT.hasPhone, Literal(customer["phone"], datatype=XSD.string)))
        if customer.get("total_orders"):
            graph.add((customer_uri, ENT.totalOrders, Literal(customer["total_orders"], datatype=XSD.integer)))
        if customer.get("lifetime_value"):
            graph.add((customer_uri, ENT.lifetimeValue, Literal(customer["lifetime_value"], datatype=XSD.decimal)))
        
        return customer_uri

    @staticmethod
    def order_to_rdf(order: Dict[str, Any], graph: Graph, customer_uri: URIRef) -> URIRef:
        """
        Convert an order record to RDF.

        Args:
            order: Order dictionary from SQL
            graph: RDF graph to add triples to
            customer_uri: URI of the customer who placed the order

        Returns:
            Order URI
        """
        order_id = order["id"]
        order_uri = URIRef(f"http://yourcompany.com/ontology#Order_{order_id}")
        
        # Add type
        graph.add((order_uri, RDF.type, ENT.Order))
        
        # Add properties
        graph.add((order_uri, ENT.orderId, Literal(order_id, datatype=XSD.integer)))
        graph.add((order_uri, ENT.orderStatus, Literal(order.get("status", ""), datatype=XSD.string)))
        graph.add((order_uri, ENT.hasPriority, Literal(order.get("priority", "Normal"), datatype=XSD.string)))
        
        # Link to customer
        graph.add((order_uri, ENT.placedBy, customer_uri))
        graph.add((customer_uri, ENT.hasOrder, order_uri))
        
        return order_uri

    @staticmethod
    def shipment_to_rdf(shipment: Dict[str, Any], graph: Graph, order_uri: URIRef) -> URIRef:
        """
        Convert a shipment record to RDF.

        Args:
            shipment: Shipment dictionary from SQL
            graph: RDF graph to add triples to
            order_uri: URI of the order this shipment belongs to

        Returns:
            Shipment URI
        """
        shipment_id = shipment["id"]
        shipment_uri = URIRef(f"http://yourcompany.com/ontology#Shipment_{shipment_id}")
        
        # Add type
        graph.add((shipment_uri, RDF.type, ENT.Shipment))
        
        # Add status-based type (for inference)
        status = shipment.get("status", "InTransit")
        status_class_map = {
            "InTransit": ENT.InTransit,
            "Delayed": ENT.Delayed,
            "Delivered": ENT.Delivered,
            "Cancelled": ENT.Cancelled
        }
        if status in status_class_map:
            graph.add((shipment_uri, RDF.type, status_class_map[status]))
        
        # Add high-risk classification if applicable
        risk_score = float(shipment.get("risk_score", 0.0))
        if risk_score > 0.7:
            graph.add((shipment_uri, RDF.type, ENT.HighRiskShipment))
        
        # Add properties
        graph.add((shipment_uri, ENT.shipmentId, Literal(shipment_id, datatype=XSD.integer)))
        graph.add((shipment_uri, ENT.hasStatus, Literal(status, datatype=XSD.string)))
        graph.add((shipment_uri, ENT.hasRiskScore, Literal(risk_score, datatype=XSD.decimal)))
        graph.add((shipment_uri, ENT.delayHours, Literal(shipment.get("delay_hours", 0), datatype=XSD.integer)))
        
        if shipment.get("carrier"):
            graph.add((shipment_uri, ENT.carrier, Literal(shipment["carrier"], datatype=XSD.string)))
        
        # Link to order
        graph.add((shipment_uri, ENT.partOfOrder, order_uri))
        
        return shipment_uri

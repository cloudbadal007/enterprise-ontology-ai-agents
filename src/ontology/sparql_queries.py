"""SPARQL query templates for ontology-powered agent."""

from typing import Dict, Any, Optional


class SPARQLQueries:
    """Collection of SPARQL queries for common business scenarios."""

    PREFIXES = """
        PREFIX ent: <http://yourcompany.com/ontology#>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
    """

    @staticmethod
    def find_at_risk_vip_shipments() -> str:
        """
        Find VIP customer shipments that are at risk.
        
        This single query replaces multiple LLM calls in the RAG approach!
        It uses semantic reasoning to:
        1. Find VIP customers
        2. Find their orders
        3. Find shipments with high risk or delays
        4. All in one deterministic query
        
        Returns:
            SPARQL query string
        """
        return f"""
        {SPARQLQueries.PREFIXES}
        
        SELECT DISTINCT ?shipmentId ?orderId ?customerId ?customerName ?tier
               ?carrier ?status ?riskScore ?delayHours ?estimatedDelivery
        WHERE {{
            # Find VIP customers
            ?customer rdf:type ent:VIPTier ;
                     ent:customerId ?customerId ;
                     rdfs:label ?customerName ;
                     ent:hasTier ?tier .
            
            # Find their orders
            ?order ent:placedBy ?customer ;
                   ent:orderId ?orderId .
            
            # Find shipments for those orders
            ?shipment ent:partOfOrder ?order ;
                     ent:shipmentId ?shipmentId ;
                     ent:hasStatus ?status ;
                     ent:hasRiskScore ?riskScore ;
                     ent:delayHours ?delayHours .
            
            # Optional: get carrier and delivery info
            OPTIONAL {{ ?shipment ent:carrier ?carrier . }}
            OPTIONAL {{ ?shipment ent:estimatedDelivery ?estimatedDelivery . }}
            
            # Filter for high-risk or delayed shipments
            # Risk score > 0.7 OR delay > 24 hours
            FILTER (
                (?riskScore > 0.7) || 
                (?delayHours > 24)
            )
        }}
        ORDER BY DESC(?riskScore) DESC(?delayHours)
        """

    @staticmethod
    def find_customers_by_tier(tier: str) -> str:
        """
        Find all customers of a specific tier.

        Args:
            tier: Customer tier (Standard, Premium, VIP)

        Returns:
            SPARQL query string
        """
        tier_class = f"ent:{tier}Tier"
        return f"""
        {SPARQLQueries.PREFIXES}
        
        SELECT ?customerId ?customerName ?tier ?email ?phone
        WHERE {{
            ?customer rdf:type {tier_class} ;
                     ent:customerId ?customerId ;
                     rdfs:label ?customerName ;
                     ent:hasTier ?tier .
            
            OPTIONAL {{ ?customer ent:hasEmail ?email . }}
            OPTIONAL {{ ?customer ent:hasPhone ?phone . }}
        }}
        ORDER BY ?customerName
        """

    @staticmethod
    def find_delayed_shipments(min_delay_hours: int = 24) -> str:
        """
        Find all delayed shipments using inference.

        Args:
            min_delay_hours: Minimum delay in hours

        Returns:
            SPARQL query string
        """
        return f"""
        {SPARQLQueries.PREFIXES}
        
        SELECT ?shipmentId ?orderId ?customerId ?customerName ?tier
               ?delayHours ?status ?riskScore
        WHERE {{
            # Use inference: Delayed class is automatically inferred
            ?shipment rdf:type ent:Delayed ;
                     ent:shipmentId ?shipmentId ;
                     ent:delayHours ?delayHours ;
                     ent:hasStatus ?status ;
                     ent:hasRiskScore ?riskScore ;
                     ent:partOfOrder ?order .
            
            ?order ent:orderId ?orderId ;
                   ent:placedBy ?customer .
            
            ?customer ent:customerId ?customerId ;
                     rdfs:label ?customerName ;
                     ent:hasTier ?tier .
            
            FILTER (?delayHours > {min_delay_hours})
        }}
        ORDER BY DESC(?delayHours)
        """

    @staticmethod
    def find_high_risk_shipments(min_risk_score: float = 0.7) -> str:
        """
        Find high-risk shipments using inference.

        Args:
            min_risk_score: Minimum risk score

        Returns:
            SPARQL query string
        """
        return f"""
        {SPARQLQueries.PREFIXES}
        
        SELECT ?shipmentId ?orderId ?customerId ?customerName ?tier
               ?riskScore ?status ?delayHours
        WHERE {{
            # Use inference: HighRiskShipment class is automatically inferred
            ?shipment rdf:type ent:HighRiskShipment ;
                     ent:shipmentId ?shipmentId ;
                     ent:hasRiskScore ?riskScore ;
                     ent:hasStatus ?status ;
                     ent:delayHours ?delayHours ;
                     ent:partOfOrder ?order .
            
            ?order ent:orderId ?orderId ;
                   ent:placedBy ?customer .
            
            ?customer ent:customerId ?customerId ;
                     rdfs:label ?customerName ;
                     ent:hasTier ?tier .
            
            FILTER (?riskScore > {min_risk_score})
        }}
        ORDER BY DESC(?riskScore)
        """

    @staticmethod
    def explain_relationship(entity_id: int, entity_type: str) -> str:
        """
        Explain relationships for an entity.

        Args:
            entity_id: ID of the entity
            entity_type: Type of entity (Customer, Order, Shipment)

        Returns:
            SPARQL query string
        """
        entity_prop = f"ent:{entity_type.lower()}Id"
        return f"""
        {SPARQLQueries.PREFIXES}
        
        SELECT ?relationship ?relatedEntity ?relatedType
        WHERE {{
            ?entity {entity_prop} {entity_id} .
            
            {{
                ?entity ?relationship ?relatedEntity .
                ?relatedEntity rdf:type ?relatedType .
            }}
            UNION
            {{
                ?relatedEntity ?relationship ?entity .
                ?relatedEntity rdf:type ?relatedType .
            }}
        }}
        """

    @staticmethod
    def validate_business_rule(rule_name: str, context: Dict[str, Any]) -> str:
        """
        Validate a business rule using ontology constraints.

        Args:
            rule_name: Name of the rule to validate
            context: Context data for validation

        Returns:
            SPARQL query string
        """
        # Example: Validate that VIP customers can't have more than 5 delayed shipments
        if rule_name == "vip_delayed_shipment_limit":
            return f"""
            {SPARQLQueries.PREFIXES}
            
            SELECT ?customerId ?customerName (COUNT(?shipment) as ?delayedCount)
            WHERE {{
                ?customer rdf:type ent:VIPTier ;
                         ent:customerId ?customerId ;
                         rdfs:label ?customerName .
                
                ?order ent:placedBy ?customer .
                ?shipment ent:partOfOrder ?order ;
                         rdf:type ent:Delayed .
            }}
            GROUP BY ?customerId ?customerName
            HAVING (COUNT(?shipment) > 5)
            """
        
        # Default validation query
        return f"""
        {SPARQLQueries.PREFIXES}
        
        SELECT ?entity ?violation
        WHERE {{
            # Add rule-specific validation logic here
        }}
        """

# Ontology Guide

## Understanding the Enterprise Ontology

The enterprise ontology (`ontologies/enterprise_ontology.ttl`) defines the semantic structure of your business domain using RDF/OWL.

## Core Concepts

### Classes

Classes represent types of entities in your domain:

- **Customer**: Base class for all customers
  - **StandardTier**: Standard tier customers
  - **PremiumTier**: Premium tier customers
  - **VIPTier**: VIP tier customers

- **Order**: Orders placed by customers

- **Shipment**: Shipments associated with orders
  - **InTransit**: Shipments currently in transit
  - **Delayed**: Shipments that are delayed
  - **Delivered**: Shipments that have been delivered
  - **Cancelled**: Cancelled shipments
  - **HighRiskShipment**: Shipments with high risk scores

- **RiskEvent**: Events indicating potential risk
- **Alert**: Alerts triggered by risk events

### Properties

#### Object Properties (Relationships)

- `hasOrder`: Customer → Order
- `partOfOrder`: Shipment → Order
- `placedBy`: Order → Customer (inverse of hasOrder)
- `affectedBy`: Shipment → RiskEvent
- `triggersAlert`: RiskEvent → Alert

#### Data Properties (Attributes)

- `hasTier`: Customer → string (tier level)
- `hasStatus`: Shipment → string (status)
- `estimatedDelivery`: Shipment → dateTime
- `hasRiskScore`: Shipment → decimal (0.0 to 1.0)
- `delayHours`: Shipment → integer
- `hasPriority`: Order → string
- `orderStatus`: Order → string

### Inference Rules

The ontology includes automatic inference rules:

#### Rule 1: High Risk Classification

```turtle
ent:HighRiskShipment rdfs:subClassOf [
    rdf:type owl:Restriction ;
    owl:onProperty ent:hasRiskScore ;
    owl:someValuesFrom [
        rdf:type rdfs:Datatype ;
        owl:onDatatype xsd:decimal ;
        owl:withRestrictions (
            [ xsd:minExclusive "0.7"^^xsd:decimal ]
        )
    ]
] .
```

**Effect**: Any shipment with `risk_score > 0.7` is automatically classified as `HighRiskShipment`.

#### Rule 2: Delayed Classification

```turtle
ent:Delayed rdfs:subClassOf [
    rdf:type owl:Restriction ;
    owl:onProperty ent:delayHours ;
    owl:someValuesFrom [
        rdf:type rdfs:Datatype ;
        owl:onDatatype xsd:integer ;
        owl:withRestrictions (
            [ xsd:minExclusive "24"^^xsd:integer ]
        )
    ]
] .
```

**Effect**: Any shipment with `delay_hours > 24` is automatically classified as `Delayed`.

## Extending the Ontology

### Adding a New Class

```turtle
ent:Product rdf:type owl:Class ;
    rdfs:label "Product" ;
    rdfs:comment "A product in the catalog" .
```

### Adding a New Property

```turtle
ent:hasProduct rdf:type owl:ObjectProperty ;
    rdfs:domain ent:Order ;
    rdfs:range ent:Product ;
    rdfs:label "has product" .
```

### Adding a New Inference Rule

```turtle
ent:UrgentOrder rdf:type owl:Class ;
    rdfs:subClassOf ent:Order ;
    rdfs:label "Urgent Order" .

ent:UrgentOrder rdfs:subClassOf [
    rdf:type owl:Restriction ;
    owl:onProperty ent:hasPriority ;
    owl:hasValue "Urgent"
] .
```

**Effect**: Orders with `priority = "Urgent"` are automatically classified as `UrgentOrder`.

## SPARQL Query Patterns

### Finding Entities by Type

```sparql
SELECT ?customer ?name
WHERE {
    ?customer rdf:type ent:VIPTier ;
             rdfs:label ?name .
}
```

### Traversing Relationships

```sparql
SELECT ?customer ?order ?shipment
WHERE {
    ?customer ent:hasOrder ?order .
    ?shipment ent:partOfOrder ?order .
}
```

### Using Inference

```sparql
SELECT ?shipment ?riskScore
WHERE {
    ?shipment rdf:type ent:HighRiskShipment ;
              ent:hasRiskScore ?riskScore .
}
```

This query automatically finds all shipments with `risk_score > 0.7` because of the inference rule.

### Filtering with Constraints

```sparql
SELECT ?shipment ?customer
WHERE {
    ?customer rdf:type ent:VIPTier .
    ?order ent:placedBy ?customer .
    ?shipment ent:partOfOrder ?order ;
              rdf:type ent:HighRiskShipment .
    FILTER (?riskScore > 0.8)
}
```

## Best Practices

### 1. Use Hierarchical Classes

Create subclasses for common patterns:

```turtle
ent:HighValueCustomer rdfs:subClassOf ent:VIPTier .
```

### 2. Define Clear Property Domains and Ranges

```turtle
ent:hasOrder rdfs:domain ent:Customer ;
             rdfs:range ent:Order .
```

### 3. Use Inference for Automatic Classification

Instead of manually classifying entities, use OWL restrictions:

```turtle
ent:PriorityCustomer rdfs:subClassOf [
    rdf:type owl:Restriction ;
    owl:onProperty ent:lifetimeValue ;
    owl:someValuesFrom [
        owl:onDatatype xsd:decimal ;
        owl:withRestrictions (
            [ xsd:minInclusive "100000"^^xsd:decimal ]
        )
    ]
] .
```

### 4. Document Your Ontology

Always include labels and comments:

```turtle
ent:Customer rdfs:label "Customer" ;
             rdfs:comment "A customer entity in the enterprise system" .
```

### 5. Validate with Protégé

Use Protégé (https://protege.stanford.edu/) to:
- Visualize your ontology
- Check for inconsistencies
- Test inference rules
- Generate documentation

## Common Patterns

### Pattern 1: Status Hierarchy

```turtle
ent:ActiveOrder rdfs:subClassOf ent:Order .
ent:CompletedOrder rdfs:subClassOf ent:Order .
ent:CancelledOrder rdfs:subClassOf ent:Order .
```

### Pattern 2: Risk Levels

```turtle
ent:LowRisk rdfs:subClassOf ent:RiskEvent .
ent:MediumRisk rdfs:subClassOf ent:RiskEvent .
ent:HighRisk rdfs:subClassOf ent:RiskEvent .
```

### Pattern 3: Temporal Relationships

```turtle
ent:createdAt rdf:type owl:DatatypeProperty ;
    rdfs:domain ent:Order ;
    rdfs:range xsd:dateTime .
```

## Troubleshooting

### Inference Not Working

1. Check that OWL reasoning is enabled in your SPARQL endpoint
2. Verify restriction syntax is correct
3. Ensure data properties have correct data types
4. Check that inference engine is materializing triples

### Queries Returning No Results

1. Verify data is materialized from SQL
2. Check property names match exactly (case-sensitive)
3. Verify namespace prefixes are correct
4. Test with simple queries first

### Performance Issues

1. Add indexes on frequently queried properties
2. Use specific classes instead of generic ones
3. Limit result sets with LIMIT
4. Use FILTER early in query execution

## Resources

- [OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)
- [SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/)
- [Protégé Documentation](https://protegeproject.github.io/protege/)
- [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/)

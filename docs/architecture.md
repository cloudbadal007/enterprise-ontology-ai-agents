# Architecture Documentation

## System Overview

This project demonstrates an ontology-powered AI agent architecture that replaces traditional RAG approaches with semantic reasoning using RDF/OWL ontologies.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    AI Agent Layer                           │
│  (Claude, GPT-4, etc. via MCP Protocol)                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  MCP Server (FastAPI)                       │
│  - query_ontology                                           │
│  - check_business_rule                                      │
│  - explain_relationship                                     │
│  - suggest_actions                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Ontology Agent (Semantic Reasoning)            │
│  - SPARQL Query Execution                                   │
│  - OWL Inference Engine                                     │
│  - Rule-based Validation                                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              RDF/OWL Ontology (Blazegraph)                   │
│  - Enterprise Ontology                                      │
│  - Inference Rules                                          │
│  - Business Constraints                                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Data Bridge (SQL → RDF)                         │
│  - Materialization                                          │
│  - Synchronization                                          │
│  - Batch Processing                                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              PostgreSQL Database                             │
│  - Customers                                                │
│  - Orders                                                   │
│  - Shipments                                                │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. PostgreSQL Database

Stores operational data:
- `customers`: Customer information with tiers
- `orders`: Order records
- `shipments`: Shipment tracking with risk scores

### 2. Data Bridge

**Purpose**: Synchronize SQL data to RDF ontology

**Key Functions**:
- `materialize_customer_view()`: Convert SQL records to RDF triples
- `sync_data()`: Full database synchronization
- `batch_materialize()`: Efficient bulk processing

**Mapping Strategy**:
- SQL tables → RDF classes
- SQL rows → RDF individuals
- SQL foreign keys → RDF object properties
- SQL columns → RDF data properties

### 3. RDF/OWL Ontology

**Location**: `ontologies/enterprise_ontology.ttl`

**Components**:
- **Classes**: Customer, Order, Shipment, RiskEvent, Alert
- **Properties**: hasOrder, partOfOrder, placedBy, affectedBy
- **Inference Rules**: Automatic classification (e.g., HighRiskShipment)
- **Constraints**: Cardinality restrictions, domain/range constraints

**Inference Examples**:
- Shipment with `risk_score > 0.7` → automatically classified as `HighRiskShipment`
- Shipment with `delay_hours > 24` → automatically classified as `Delayed`
- VIP customer with high-risk shipment → triggers alert

### 4. Ontology Agent

**Purpose**: Execute semantic queries and reasoning

**Key Features**:
- Single SPARQL query replaces multiple LLM calls
- Deterministic results (no hallucinations)
- Automatic inference using OWL rules
- Full audit trail

**Query Example**:
```sparql
SELECT ?shipmentId ?customerName ?riskScore
WHERE {
    ?customer rdf:type ent:VIPTier .
    ?order ent:placedBy ?customer .
    ?shipment ent:partOfOrder ?order ;
              rdf:type ent:HighRiskShipment ;
              ent:hasRiskScore ?riskScore .
}
```

### 5. MCP Server

**Purpose**: Expose ontology capabilities to AI agents via Model Context Protocol

**Endpoints**:
- `POST /tools/query_ontology`: Execute semantic queries
- `POST /tools/check_business_rule`: Validate business rules
- `POST /tools/explain_relationship`: Explain entity relationships
- `POST /tools/suggest_actions`: Get rule-based action suggestions

### 6. AI Agent Layer

AI agents (Claude, GPT-4) connect via MCP protocol to:
- Query the ontology for business information
- Validate actions against business rules
- Understand entity relationships
- Get recommendations based on rules

## Data Flow

### Query Flow

1. **AI Agent** sends query via MCP protocol
2. **MCP Server** receives request and calls appropriate tool
3. **Ontology Agent** constructs SPARQL query
4. **SPARQL Endpoint** (Blazegraph) executes query with inference
5. **Results** returned through the chain
6. **AI Agent** receives deterministic, auditable results

### Data Synchronization Flow

1. **SQL Database** changes detected (or scheduled sync)
2. **Data Bridge** queries SQL for changed records
3. **SQL to RDF** mapping converts records to triples
4. **RDF Graph** materialized with all relationships
5. **SPARQL Update** uploads triples to Blazegraph
6. **Inference Engine** materializes inferred triples
7. **Ontology** now reflects latest SQL state

## Comparison with RAG

### Traditional RAG Approach

```
Query → Vector Search → LLM Call #1 → SQL Query → 
LLM Call #2 → Vector Search → LLM Call #3 → 
Format Results → LLM Call #4 → Final Results
```

**Issues**:
- Multiple LLM calls (high cost)
- High latency
- Non-deterministic results
- No semantic reasoning
- No audit trail

### Ontology Approach

```
Query → SPARQL Query → Results (with inference)
```

**Benefits**:
- Single query (low cost)
- Fast execution
- Deterministic results
- Semantic reasoning built-in
- Full audit trail

## Scalability Considerations

### Horizontal Scaling

- **Blazegraph**: Can be clustered for high availability
- **PostgreSQL**: Standard replication and sharding
- **MCP Server**: Stateless, can be load-balanced

### Performance Optimization

- **Materialization**: Pre-compute inferred triples
- **Caching**: Cache frequent SPARQL queries
- **Batch Processing**: Efficient bulk synchronization
- **Indexing**: Proper SPARQL endpoint indexing

## Security

- **API Keys**: Stored in environment variables
- **Database**: Connection strings in config
- **SPARQL Endpoint**: Access control via Blazegraph
- **MCP Server**: CORS and authentication (add as needed)

## Monitoring

- **Cost Tracking**: Built into agents
- **Query Performance**: SPARQL query timing
- **Data Sync**: Synchronization status and errors
- **Inference**: Number of inferred triples

## Future Enhancements

1. **Real-time Sync**: Event-driven data synchronization
2. **Multi-tenant**: Support multiple enterprise ontologies
3. **Query Optimization**: SPARQL query caching and optimization
4. **Advanced Inference**: Custom rule engines
5. **Visualization**: Graph visualization of ontology
6. **Versioning**: Ontology version management

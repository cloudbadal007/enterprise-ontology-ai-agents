# MCP Integration Guide

## Overview

The Model Context Protocol (MCP) server exposes ontology capabilities to AI agents, allowing them to query semantic data, validate business rules, and understand entity relationships.

## MCP Server Endpoints

### Base URL

```
http://localhost:8000
```

### Available Tools

#### 1. Query Ontology

**Endpoint**: `POST /tools/query_ontology`

**Description**: Execute a semantic query on the ontology.

**Request Body**:
```json
{
  "query_type": "at_risk_vip",
  "params": {
    "min_risk_score": 0.7
  }
}
```

**Query Types**:
- `at_risk_vip`: Find at-risk VIP shipments
- `delayed_shipments`: Find delayed shipments
- `high_risk_shipments`: Find high-risk shipments
- `customers_by_tier`: Find customers by tier

**Response**:
```json
{
  "results": [
    {
      "shipmentId": "1",
      "customerName": "Acme Corp",
      "riskScore": "0.85",
      "delayHours": "48"
    }
  ],
  "count": 1,
  "explanation": "Found 1 results using semantic reasoning..."
}
```

#### 2. Check Business Rule

**Endpoint**: `POST /tools/check_business_rule`

**Description**: Validate a business rule using ontology constraints.

**Request Body**:
```json
{
  "rule_name": "vip_delayed_shipment_limit",
  "context": {
    "max_delayed": 5
  }
}
```

**Response**:
```json
{
  "valid": false,
  "violations": [
    {
      "customerId": "1",
      "customerName": "Acme Corp",
      "delayedCount": "7"
    }
  ],
  "explanation": "Customer has 7 delayed shipments, exceeding limit of 5"
}
```

#### 3. Explain Relationship

**Endpoint**: `POST /tools/explain_relationship`

**Description**: Explain relationships for an entity.

**Request Body**:
```json
{
  "entity_id": 1,
  "entity_type": "Shipment"
}
```

**Response**:
```json
{
  "entity_id": 1,
  "entity_type": "Shipment",
  "relationships": [
    {
      "relationship": "http://yourcompany.com/ontology#partOfOrder",
      "relatedEntity": "http://yourcompany.com/ontology#Order_1",
      "relatedType": "http://yourcompany.com/ontology#Order"
    }
  ]
}
```

#### 4. Suggest Actions

**Endpoint**: `POST /tools/suggest_actions`

**Description**: Suggest actions based on ontology rules and entity state.

**Request Body**:
```json
{
  "entity_id": 1,
  "entity_type": "Shipment",
  "scenario": "high_risk"
}
```

**Response**:
```json
{
  "entity_id": 1,
  "entity_type": "Shipment",
  "suggestions": [
    {
      "action": "Escalate to customer service",
      "priority": "High",
      "reason": "High-risk shipment detected"
    }
  ],
  "relationships": [...]
}
```

## Connecting AI Agents

### Claude (Anthropic)

Claude can connect to MCP servers via the Anthropic API. Configure the MCP server URL in your Claude API client.

### GPT-4 (OpenAI)

OpenAI's Assistants API can be configured to call external tools. Set up the MCP server as a custom tool.

### Example: Python Client

```python
import requests

# Query ontology
response = requests.post(
    "http://localhost:8000/tools/query_ontology",
    json={
        "query_type": "at_risk_vip",
        "params": {}
    }
)

results = response.json()
print(f"Found {results['count']} at-risk VIP shipments")
```

### Example: cURL

```bash
curl -X POST http://localhost:8000/tools/query_ontology \
  -H "Content-Type: application/json" \
  -d '{
    "query_type": "at_risk_vip",
    "params": {}
  }'
```

## Integration Patterns

### Pattern 1: Query Before Action

```python
# 1. Query for relevant entities
response = requests.post(
    "http://localhost:8000/tools/query_ontology",
    json={"query_type": "high_risk_shipments"}
)

# 2. For each result, suggest actions
for shipment in response.json()["results"]:
    action_response = requests.post(
        "http://localhost:8000/tools/suggest_actions",
        json={
            "entity_id": shipment["shipmentId"],
            "entity_type": "Shipment"
        }
    )
    print(action_response.json()["suggestions"])
```

### Pattern 2: Validate Before Update

```python
# 1. Check business rule before making changes
validation = requests.post(
    "http://localhost:8000/tools/check_business_rule",
    json={
        "rule_name": "vip_delayed_shipment_limit",
        "context": {"customer_id": 1}
    }
)

# 2. Only proceed if valid
if validation.json()["valid"]:
    # Make update
    pass
else:
    print("Business rule violation:", validation.json()["violations"])
```

### Pattern 3: Explain Relationships

```python
# Understand entity context
relationships = requests.post(
    "http://localhost:8000/tools/explain_relationship",
    json={
        "entity_id": 1,
        "entity_type": "Shipment"
    }
)

# Use relationships to make informed decisions
for rel in relationships.json()["relationships"]:
    print(f"Related to {rel['relatedEntity']} via {rel['relationship']}")
```

## Error Handling

The MCP server returns standard HTTP status codes:

- `200 OK`: Success
- `400 Bad Request`: Invalid input
- `500 Internal Server Error`: Server error

Error response format:

```json
{
  "detail": "Error message here"
}
```

## Authentication

Currently, the MCP server has no authentication. For production:

1. Add API key authentication
2. Use OAuth 2.0
3. Implement rate limiting
4. Add request logging

## Monitoring

### Health Check

```bash
curl http://localhost:8000/health
```

### Analytics

```bash
curl http://localhost:8000/analytics
```

Returns:
```json
{
  "agent_type": "Ontology-Powered",
  "sparql_queries": 42,
  "llm_calls": 0,
  "total_cost_usd": 0.0
}
```

## Best Practices

1. **Cache Results**: Cache frequent queries to reduce SPARQL load
2. **Batch Requests**: Combine multiple queries when possible
3. **Error Handling**: Always handle errors gracefully
4. **Logging**: Log all tool calls for audit purposes
5. **Rate Limiting**: Implement rate limiting on client side

## Troubleshooting

### Connection Refused

- Verify MCP server is running: `docker-compose ps mcp-server`
- Check port: `curl http://localhost:8000/health`
- Review logs: `docker-compose logs mcp-server`

### Query Timeouts

- Check Blazegraph is running
- Verify ontology data is loaded
- Review SPARQL query complexity

### Invalid Results

- Verify data is materialized from SQL
- Check ontology inference is working
- Review SPARQL query syntax

## Next Steps

1. **Extend Tools**: Add custom tools for your domain
2. **Add Authentication**: Secure the API
3. **Implement Caching**: Improve performance
4. **Add Monitoring**: Track usage and performance
5. **Create Client Libraries**: Simplify integration

# Getting Started Guide

## Prerequisites

- Python 3.9 or higher
- Docker and Docker Compose
- (Optional) OpenAI API key for RAG comparison
- (Optional) Anthropic API key for AI agent integration

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ontology-ai-agents
```

### 2. Set Up Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configuration
# At minimum, set DATABASE_URL and ONTOLOGY_ENDPOINT
```

### 3. Start Services with Docker

```bash
# Start PostgreSQL and Blazegraph
docker-compose up -d postgres blazegraph

# Wait for services to be ready (about 30 seconds)
docker-compose ps
```

### 4. Load Sample Data

```bash
# The database schema and seed data are automatically loaded
# via the docker-compose volume mount

# Verify data is loaded
docker-compose exec postgres psql -U admin -d enterprise -c "SELECT COUNT(*) FROM customers;"
```

### 5. Install Python Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 6. Materialize Data to Ontology

```python
from src.integration.data_bridge import DataBridge
from src.utils.config import config

# Initialize data bridge
bridge = DataBridge(
    sql_db_url=config.DATABASE_URL,
    ontology_endpoint=config.ONTOLOGY_ENDPOINT
)

# Sync all data
bridge.sync_data()
```

### 7. Run Example

```bash
# Basic usage example
python examples/basic_usage.py

# Advanced queries
python examples/advanced_queries.py

# Comparison
python examples/agent_comparison.py
```

## Detailed Setup

### Database Setup

The PostgreSQL database is automatically initialized with:
- Schema: `data/sample_data.sql`
- Seed data: `data/seed_customers.csv`, `data/seed_orders.csv`, `data/seed_shipments.csv`

To manually set up:

```bash
# Connect to database
docker-compose exec postgres psql -U admin -d enterprise

# Run schema
\i /path/to/data/sample_data.sql

# Load seed data (if not using CSV)
COPY customers FROM '/path/to/seed_customers.csv' WITH CSV HEADER;
```

### Blazegraph Setup

Blazegraph is automatically started via Docker. The SPARQL endpoint is available at:
- `http://localhost:9999/bigdata/sparql`

To verify it's working:

```bash
curl http://localhost:9999/bigdata/status
```

### Loading Ontology

The ontology files are in `ontologies/`:
- `enterprise_ontology.ttl`: Main ontology
- `customer_schema.ttl`: Extended customer schema
- `inference_rules.ttl`: Additional inference rules

To load into Blazegraph:

```python
from rdflib import Graph
from SPARQLWrapper import SPARQLWrapper, POST

# Load ontology
graph = Graph()
graph.parse("ontologies/enterprise_ontology.ttl", format="turtle")
graph.parse("ontologies/customer_schema.ttl", format="turtle")
graph.parse("ontologies/inference_rules.ttl", format="turtle")

# Upload to Blazegraph
# (Use Blazegraph REST API or SPARQL UPDATE)
```

### MCP Server

Start the MCP server:

```bash
# Using Docker Compose
docker-compose up mcp-server

# Or directly
python -m src.mcp.ontology_server
```

The server will be available at `http://localhost:8000`

## Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_ontology_agent.py
```

## Jupyter Notebooks

Start Jupyter:

```bash
jupyter notebook notebooks/
```

Notebooks available:
1. `01_rag_vs_ontology.ipynb`: Side-by-side comparison
2. `02_building_ontology.ipynb`: Ontology creation guide
3. `03_semantic_queries.ipynb`: SPARQL query examples
4. `04_mcp_integration.ipynb`: MCP server usage
5. `05_cost_comparison.ipynb`: Detailed cost analysis

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Test connection
docker-compose exec postgres psql -U admin -d enterprise -c "SELECT 1;"
```

### Blazegraph Issues

```bash
# Check if Blazegraph is running
docker-compose ps blazegraph

# Check logs
docker-compose logs blazegraph

# Test endpoint
curl http://localhost:9999/bigdata/status
```

### Python Import Errors

```bash
# Make sure you're in the project root
pwd

# Verify Python path
python -c "import sys; print(sys.path)"

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Ontology Query Errors

- Verify ontology is loaded into Blazegraph
- Check SPARQL query syntax
- Verify data is materialized from SQL
- Check Blazegraph logs for errors

## Next Steps

1. **Read the Architecture**: See `docs/architecture.md`
2. **Explore Examples**: Run `examples/` scripts
3. **Try Notebooks**: Open Jupyter notebooks
4. **Extend Ontology**: Add your own classes and rules
5. **Integrate AI Agents**: Connect via MCP protocol

## Getting Help

- Check documentation in `docs/`
- Review example code in `examples/`
- See test cases in `tests/`
- Open an issue on GitHub

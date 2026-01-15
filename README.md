# Enterprise Ontology-Powered AI Agents

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![GitHub](https://img.shields.io/badge/GitHub-cloudbadal007-blue)](https://github.com/cloudbadal007/enterprise-ontology-ai-agents)

A complete reference implementation demonstrating how to use ontologies (RDF/OWL) as a semantic backbone for AI agents, replacing traditional RAG approaches with semantic reasoning.

## 📝 Related Article

This repository is the companion code for the Medium article:
**"The Enterprise Problem: Why Your AI Agents Are Flying Blind"**

The article explains the theory and motivation behind this architecture. This repo provides the practical implementation you can use in production.

## 🚀 Quick Installation

**Want to get started fast?** See [QUICK_START.md](QUICK_START.md) for a 5-minute setup guide.

**Need detailed instructions?** See [INSTALLATION.md](INSTALLATION.md) for complete step-by-step guide.

## 🎯 Project Overview

This project showcases an architecture where:

- **Traditional RAG**: Requires multiple LLM calls, vector similarity searches, and has high costs
- **Ontology-Powered**: Uses a single SPARQL query with semantic reasoning, deterministic results, and lower costs

### Key Benefits

✅ **Cost Reduction**: Eliminate LLM calls for structured business queries  
✅ **Deterministic Results**: No hallucinations, full audit trail  
✅ **Semantic Reasoning**: Automatic inference based on business rules  
✅ **Faster Execution**: Single query vs multiple LLM calls  
✅ **Scalable**: Better performance as data grows  

## 🏗️ Architecture

```
AI Agent (Claude/GPT-4) 
    ↓ (MCP Protocol)
MCP Server (FastAPI)
    ↓
Ontology Agent (SPARQL + Inference)
    ↓
RDF/OWL Ontology (Blazegraph)
    ↓
Data Bridge (SQL → RDF)
    ↓
PostgreSQL Database
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Docker and Docker Compose
- Git
- (Optional) OpenAI API key for RAG comparison

### Step-by-Step Installation

#### 1. Clone the Repository

```bash
git clone https://github.com/cloudbadal007/enterprise-ontology-ai-agents.git
cd enterprise-ontology-ai-agents
```

#### 2. Set Up Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env file with your configuration
# On Windows, use: copy .env.example .env
# Then edit .env with a text editor
```

**Minimum required configuration in `.env`:**
```env
DATABASE_URL=postgresql://admin:password@localhost:5432/enterprise
ONTOLOGY_ENDPOINT=http://localhost:9999/bigdata/sparql
```

**Optional (for RAG comparison):**
```env
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
```

#### 3. Start Docker Services

```bash
# Start PostgreSQL and Blazegraph
docker-compose up -d postgres blazegraph

# Wait for services to be ready (about 30 seconds)
# Check status:
docker-compose ps
```

**Verify services are running:**
```bash
# Check PostgreSQL
docker-compose exec postgres psql -U admin -d enterprise -c "SELECT 1;"

# Check Blazegraph (should return status)
curl http://localhost:9999/bigdata/status
```

#### 4. Install Python Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 5. Load Sample Data

The database schema is automatically loaded via Docker volume mount. To verify:

```bash
# Check customers table
docker-compose exec postgres psql -U admin -d enterprise -c "SELECT COUNT(*) FROM customers;"
```

If you need to manually load data:

```bash
# Run the data loading script
python scripts/load_data.py
```

#### 6. Materialize Data to Ontology

```python
# Run Python script to sync SQL data to RDF ontology
python -c "
from src.integration.data_bridge import DataBridge
from src.utils.config import config

bridge = DataBridge(
    sql_db_url=config.DATABASE_URL,
    ontology_endpoint=config.ONTOLOGY_ENDPOINT
)
bridge.sync_data()
print('Data materialization complete!')
"
```

#### 7. Run Your First Example

```bash
# Basic usage example
python examples/basic_usage.py

# Advanced queries
python examples/advanced_queries.py

# Compare RAG vs Ontology
python examples/agent_comparison.py
```

#### 8. Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_ontology_agent.py -v
```

#### 9. Start MCP Server (Optional)

```bash
# Using Docker Compose
docker-compose up mcp-server

# Or directly with Python
python -m src.mcp.ontology_server
```

The MCP server will be available at `http://localhost:8000`

#### 10. Open Jupyter Notebooks

```bash
# Start Jupyter
jupyter notebook notebooks/

# Open 01_rag_vs_ontology.ipynb to see the comparison
```

## 🐛 Troubleshooting

### Docker Issues

**Services won't start:**
```bash
# Check Docker is running
docker ps

# View logs
docker-compose logs postgres
docker-compose logs blazegraph

# Restart services
docker-compose restart
```

**Port already in use:**
```bash
# Change ports in docker-compose.yml or stop conflicting services
# PostgreSQL default: 5432
# Blazegraph default: 9999
```

### Python Import Errors

```bash
# Make sure you're in the project root directory
pwd

# Verify virtual environment is activated
which python  # Should show venv path

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Database Connection Issues

```bash
# Verify PostgreSQL is running
docker-compose ps postgres

# Test connection
docker-compose exec postgres psql -U admin -d enterprise -c "SELECT 1;"

# Check connection string in .env file
cat .env | grep DATABASE_URL
```

### Blazegraph Issues

```bash
# Check if Blazegraph is running
curl http://localhost:9999/bigdata/status

# View logs
docker-compose logs blazegraph

# Restart Blazegraph
docker-compose restart blazegraph
```

### Ontology Query Errors

- Verify ontology files are in `ontologies/` directory
- Check that data has been materialized from SQL
- Verify SPARQL endpoint URL in `.env` file
- Check Blazegraph logs for query errors

See [Getting Started Guide](docs/getting-started.md) for detailed instructions.

## 📊 Cost Comparison

### Example Query: "Find VIP customer shipments that are at risk"

| Metric | Traditional RAG | Ontology-Powered | Improvement |
|--------|----------------|------------------|-------------|
| **LLM Calls** | 4+ calls | 0 calls | 100% reduction |
| **Execution Time** | ~5-10 seconds | ~0.5 seconds | 90% faster |
| **Cost per Query** | ~$0.05-0.10 | ~$0.00 | 100% reduction |
| **Determinism** | Non-deterministic | Deterministic | ✅ |
| **Audit Trail** | Limited | Full | ✅ |

### Scaling to 1000 Queries

- **RAG Approach**: ~$50-100 in LLM costs
- **Ontology Approach**: ~$0 (no LLM calls)
- **Savings**: $50-100 per 1000 queries

## 📁 Project Structure

```
ontology-ai-agents/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── docker-compose.yml        # Docker services
├── ontologies/               # RDF/OWL ontology files
│   ├── enterprise_ontology.ttl
│   ├── customer_schema.ttl
│   └── inference_rules.ttl
├── src/
│   ├── traditional/          # RAG agent (for comparison)
│   │   ├── rag_agent.py
│   │   └── vector_store.py
│   ├── ontology/             # Ontology-powered agent
│   │   ├── ontology_agent.py
│   │   ├── sparql_queries.py
│   │   └── inference_engine.py
│   ├── integration/          # Data bridge
│   │   ├── data_bridge.py
│   │   └── sql_mapper.py
│   ├── mcp/                  # MCP server
│   │   ├── ontology_server.py
│   │   └── tools.py
│   └── utils/                # Utilities
│       ├── config.py
│       └── logging.py
├── data/                     # Database schema and seed data
│   ├── sample_data.sql
│   └── seed_*.csv
├── examples/                 # Example scripts
│   ├── basic_usage.py
│   ├── advanced_queries.py
│   └── agent_comparison.py
├── notebooks/                # Jupyter notebooks
│   └── 01_rag_vs_ontology.ipynb
├── tests/                    # Test suite
│   ├── test_ontology_agent.py
│   ├── test_rag_agent.py
│   └── test_integration.py
└── docs/                     # Documentation
    ├── architecture.md
    ├── getting-started.md
    ├── ontology-guide.md
    └── mcp-integration.md
```

## 🔧 Core Components

### 1. Enterprise Ontology

RDF/OWL ontology defining:
- **Classes**: Customer, Order, Shipment, RiskEvent, Alert
- **Properties**: Relationships and attributes
- **Inference Rules**: Automatic classification (e.g., HighRiskShipment)
- **Constraints**: Business rule validation

See [Ontology Guide](docs/ontology-guide.md) for details.

### 2. Ontology Agent

Semantic reasoning agent that:
- Executes SPARQL queries
- Performs OWL inference
- Validates business rules
- Provides deterministic results

### 3. Data Bridge

Synchronizes SQL database to RDF ontology:
- Materializes SQL records as RDF triples
- Maintains relationships
- Supports batch processing

### 4. MCP Server

Model Context Protocol server exposing:
- `query_ontology`: Execute semantic queries
- `check_business_rule`: Validate actions
- `explain_relationship`: Understand connections
- `suggest_actions`: Rule-based recommendations

See [MCP Integration Guide](docs/mcp-integration.md) for details.

## 📚 Usage Examples

### Basic Query

```python
from src.ontology.ontology_agent import OntologyAgent

agent = OntologyAgent()
results = agent.find_at_risk_vip_shipments()

for shipment in results:
    print(f"Shipment {shipment['shipmentId']}: "
          f"Risk {shipment['riskScore']}, "
          f"Customer {shipment['customerName']}")
```

### Advanced Queries

```python
# Find delayed shipments (using inference)
results = agent.semantic_query("delayed_shipments", {"min_delay_hours": 24})

# Find high-risk shipments
results = agent.semantic_query("high_risk_shipments", {"min_risk_score": 0.7})

# Validate business rule
validation = agent.validate_action("vip_delayed_shipment_limit", {"max_delayed": 5})
```

### MCP Integration

```python
import requests

# Query via MCP server
response = requests.post(
    "http://localhost:8000/tools/query_ontology",
    json={"query_type": "at_risk_vip", "params": {}}
)

results = response.json()
```

See [examples/](examples/) for more examples.

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test
pytest tests/test_ontology_agent.py
```

## 📖 Documentation

- [Architecture](docs/architecture.md): System design and data flow
- [Getting Started](docs/getting-started.md): Installation and setup
- [Ontology Guide](docs/ontology-guide.md): Understanding and extending the ontology
- [MCP Integration](docs/mcp-integration.md): Connecting AI agents

## 🎓 Jupyter Notebooks

Interactive walkthroughs:

1. **01_rag_vs_ontology.ipynb**: Side-by-side comparison
2. More notebooks coming soon...

Start Jupyter:
```bash
jupyter notebook notebooks/
```

## 🔍 Key Features

### Semantic Reasoning

The ontology automatically infers:
- `HighRiskShipment` from `risk_score > 0.7`
- `Delayed` from `delay_hours > 24`
- Business rule violations

### Single Query Resolution

Instead of multiple LLM calls:
```python
# RAG: 4+ LLM calls
# 1. Find VIP customers
# 2. Find their orders  
# 3. Find high-risk shipments
# 4. Format results

# Ontology: 1 SPARQL query
results = agent.find_at_risk_vip_shipments()  # Single query!
```

### Deterministic Results

- No hallucinations
- Consistent results
- Full audit trail
- Reproducible queries

## 🛠️ Development

### Adding New Queries

1. Add SPARQL query to `src/ontology/sparql_queries.py`
2. Add method to `OntologyAgent`
3. Add MCP tool if needed

### Extending Ontology

1. Edit `ontologies/enterprise_ontology.ttl`
2. Add classes, properties, or rules
3. Reload into Blazegraph
4. Update data bridge mapping

### Running Services

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- Built for the Medium article on ontology-powered AI agents
- Uses [rdflib](https://github.com/RDFLib/rdflib) for RDF processing
- Uses [Blazegraph](https://github.com/blazegraph/database) as SPARQL endpoint
- Inspired by semantic web best practices

## 📞 Support

- **GitHub Repository**: https://github.com/cloudbadal007/enterprise-ontology-ai-agents
- **Documentation**: See [docs/](docs/)
- **Issues**: Open an issue on [GitHub Issues](https://github.com/cloudbadal007/enterprise-ontology-ai-agents/issues)
- **Questions**: Check examples in [examples/](examples/)
- **Installation Help**: See [INSTALLATION.md](INSTALLATION.md) or [QUICK_START.md](QUICK_START.md)

## 🎯 Roadmap

- [ ] Real-time data synchronization
- [ ] Additional inference rules
- [ ] Graph visualization
- [ ] Multi-tenant support
- [ ] Performance benchmarks
- [ ] More Jupyter notebooks

---

**Built with ❤️ to demonstrate the power of semantic reasoning for AI agents**

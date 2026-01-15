# How to Download and Test This Project

This guide is for anyone who wants to download and test the Enterprise Ontology-Powered AI Agents project.

## Repository

**GitHub URL:** https://github.com/cloudbadal007/enterprise-ontology-ai-agents

## Quick Start (5 Minutes)

### Step 1: Clone the Repository

```bash
git clone https://github.com/cloudbadal007/enterprise-ontology-ai-agents.git
cd enterprise-ontology-ai-agents
```

### Step 2: Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file - set at minimum:
# DATABASE_URL=postgresql://admin:password@localhost:5432/enterprise
# ONTOLOGY_ENDPOINT=http://localhost:9999/bigdata/sparql
```

### Step 4: Start Docker Services

```bash
# Start PostgreSQL and Blazegraph
docker-compose up -d

# Wait 30 seconds for services to start
```

### Step 5: Setup and Run

```bash
# Materialize data to ontology
python setup_ontology.py

# Run example
python examples/basic_usage.py
```

## Detailed Instructions

For complete setup, see:
- **[QUICK_START.md](QUICK_START.md)** - Quick 5-minute guide
- **[INSTALLATION.md](INSTALLATION.md)** - Complete step-by-step instructions
- **[README.md](README.md)** - Full project documentation

## What You'll Need

- **Python 3.9+** - Download from https://www.python.org/downloads/
- **Docker Desktop** - Download from https://www.docker.com/products/docker-desktop
- **Git** - Usually pre-installed, or download from https://git-scm.com/

## Testing the Project

### Run Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_ontology_agent.py -v

# With coverage report
pytest --cov=src --cov-report=html
```

### Run Examples

```bash
# Basic usage
python examples/basic_usage.py

# Advanced queries
python examples/advanced_queries.py

# Compare RAG vs Ontology
python examples/agent_comparison.py
```

### Try Jupyter Notebooks

```bash
jupyter notebook notebooks/
```

## Expected Results

After running `python examples/basic_usage.py`, you should see:

```
============================================================
EXAMPLE: Ontology-Powered Agent
============================================================

Executing Ontology query...

Found X at-risk VIP shipments
Execution Time: 0.XXs
SPARQL Queries: 1
LLM Calls: 0
Total Cost: $0.0000
```

## Troubleshooting

### "Module not found" errors

```bash
# Make sure virtual environment is activated
which python  # Should show venv path

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Docker services won't start

```bash
# Check Docker is running
docker ps

# View logs
docker-compose logs

# Restart services
docker-compose restart
```

### Database connection errors

```bash
# Verify PostgreSQL is running
docker-compose ps postgres

# Test connection
docker-compose exec postgres psql -U admin -d enterprise -c "SELECT 1;"
```

### More Help

- Check [INSTALLATION.md](INSTALLATION.md) for detailed troubleshooting
- See [docs/getting-started.md](docs/getting-started.md) for setup help
- Open an issue on GitHub if you encounter problems

## Project Structure

```
enterprise-ontology-ai-agents/
├── README.md              # Main documentation
├── QUICK_START.md         # 5-minute setup guide
├── INSTALLATION.md        # Complete installation guide
├── ontologies/            # RDF/OWL ontology files
├── src/                   # Source code
├── examples/              # Example scripts
├── tests/                 # Test suite
├── notebooks/             # Jupyter notebooks
├── docs/                  # Documentation
└── docker-compose.yml     # Docker configuration
```

## What This Project Demonstrates

1. **Ontology-Powered Queries** - Single SPARQL query replaces multiple LLM calls
2. **Semantic Reasoning** - Automatic inference based on business rules
3. **Cost Savings** - Eliminates LLM costs for structured queries
4. **Deterministic Results** - No hallucinations, full audit trail
5. **MCP Integration** - Connect AI agents via Model Context Protocol

## Learn More

- **Architecture:** [docs/architecture.md](docs/architecture.md)
- **Ontology Guide:** [docs/ontology-guide.md](docs/ontology-guide.md)
- **MCP Integration:** [docs/mcp-integration.md](docs/mcp-integration.md)

## Support

- **GitHub Issues:** https://github.com/cloudbadal007/enterprise-ontology-ai-agents/issues
- **Documentation:** See `docs/` directory
- **Examples:** See `examples/` directory

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

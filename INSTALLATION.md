# Complete Installation Guide

This guide provides detailed step-by-step instructions for setting up the Enterprise Ontology-Powered AI Agents project from scratch.

## System Requirements

- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 20.04+)
- **Python**: 3.9 or higher
- **Docker**: 20.10 or higher
- **Docker Compose**: 1.29 or higher
- **RAM**: Minimum 4GB (8GB recommended)
- **Disk Space**: At least 2GB free space

## Installation Steps

### Step 1: Install Prerequisites

#### Install Python

**Windows:**
1. Download Python from https://www.python.org/downloads/
2. Run installer, check "Add Python to PATH"
3. Verify: `python --version`

**macOS:**
```bash
# Using Homebrew
brew install python@3.11

# Verify
python3 --version
```

**Linux (Ubuntu):**
```bash
sudo apt update
sudo apt install python3.9 python3-pip python3-venv
python3 --version
```

#### Install Docker

**Windows/macOS:**
- Download Docker Desktop from https://www.docker.com/products/docker-desktop
- Install and start Docker Desktop
- Verify: `docker --version`

**Linux:**
```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
# Log out and back in, then verify:
docker --version
```

#### Install Git

**Windows:** Download from https://git-scm.com/download/win
**macOS:** `brew install git`
**Linux:** `sudo apt install git`

### Step 2: Clone the Repository

```bash
# Clone the repository
git clone https://github.com/cloudbadal007/enterprise-ontology-ai-agents.git

# Navigate to project directory
cd enterprise-ontology-ai-agents

# Verify files are present
ls -la
```

### Step 3: Set Up Python Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Verify activation (should show venv path)
which python
```

### Step 4: Install Python Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Verify key packages
python -c "import rdflib; print('rdflib:', rdflib.__version__)"
python -c "import fastapi; print('fastapi:', fastapi.__version__)"
```

### Step 5: Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file
# Windows: notepad .env
# Linux/macOS: nano .env or vim .env
```

**Minimum `.env` configuration:**
```env
DATABASE_URL=postgresql://admin:password@localhost:5432/enterprise
ONTOLOGY_ENDPOINT=http://localhost:9999/bigdata/sparql
MCP_SERVER_PORT=8000
LOG_LEVEL=INFO
```

### Step 6: Start Docker Services

```bash
# Start PostgreSQL and Blazegraph
docker-compose up -d postgres blazegraph

# Wait 30 seconds for services to initialize
sleep 30

# Check service status
docker-compose ps

# View logs if needed
docker-compose logs postgres
docker-compose logs blazegraph
```

**Verify services:**
```bash
# Test PostgreSQL
docker-compose exec postgres psql -U admin -d enterprise -c "SELECT version();"

# Test Blazegraph
curl http://localhost:9999/bigdata/status
```

### Step 7: Load Sample Data

The database schema is automatically loaded. Verify:

```bash
# Check customers table exists
docker-compose exec postgres psql -U admin -d enterprise -c "\dt"

# Check data count
docker-compose exec postgres psql -U admin -d enterprise -c "SELECT COUNT(*) FROM customers;"
```

If tables are empty, load data:

```bash
python scripts/load_data.py
```

### Step 8: Materialize Data to Ontology

Create a Python script `setup_ontology.py`:

```python
#!/usr/bin/env python3
"""Setup script to materialize SQL data to RDF ontology."""

from src.integration.data_bridge import DataBridge
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)

def main():
    """Main setup function."""
    logger.info("Starting data materialization...")
    
    bridge = DataBridge(
        sql_db_url=config.DATABASE_URL,
        ontology_endpoint=config.ONTOLOGY_ENDPOINT
    )
    
    logger.info("Syncing data from SQL to ontology...")
    bridge.sync_data()
    
    logger.info("Setup complete! Data has been materialized to ontology.")

if __name__ == "__main__":
    main()
```

Run it:
```bash
python setup_ontology.py
```

### Step 9: Verify Installation

```bash
# Run basic test
python -c "
from src.ontology.ontology_agent import OntologyAgent
agent = OntologyAgent()
print('Ontology agent initialized successfully!')
"

# Run example
python examples/basic_usage.py

# Run tests
pytest tests/test_ontology_agent.py -v
```

### Step 10: Start MCP Server (Optional)

```bash
# Option 1: Using Docker Compose
docker-compose up mcp-server

# Option 2: Direct Python
python -m src.mcp.ontology_server

# Server will be at http://localhost:8000
# Test: curl http://localhost:8000/health
```

## Verification Checklist

- [ ] Python 3.9+ installed and accessible
- [ ] Docker and Docker Compose installed and running
- [ ] Repository cloned successfully
- [ ] Virtual environment created and activated
- [ ] All Python dependencies installed
- [ ] `.env` file configured
- [ ] PostgreSQL container running
- [ ] Blazegraph container running
- [ ] Database schema loaded
- [ ] Sample data loaded
- [ ] Data materialized to ontology
- [ ] Basic example runs successfully
- [ ] Tests pass

## Common Issues and Solutions

### Issue: "ModuleNotFoundError: No module named 'rdflib'"

**Solution:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Connection refused" to PostgreSQL

**Solution:**
```bash
# Check if container is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Restart container
docker-compose restart postgres
```

### Issue: "Port 5432 already in use"

**Solution:**
```bash
# Find process using port
# Windows:
netstat -ano | findstr :5432
# Linux/macOS:
lsof -i :5432

# Stop conflicting service or change port in docker-compose.yml
```

### Issue: "SPARQL query failed"

**Solution:**
1. Verify Blazegraph is running: `curl http://localhost:9999/bigdata/status`
2. Check ontology endpoint URL in `.env`
3. Verify data has been materialized
4. Check Blazegraph logs: `docker-compose logs blazegraph`

## Next Steps

After installation:

1. **Read the Documentation:**
   - [Architecture Guide](docs/architecture.md)
   - [Ontology Guide](docs/ontology-guide.md)
   - [MCP Integration Guide](docs/mcp-integration.md)

2. **Try the Examples:**
   ```bash
   python examples/basic_usage.py
   python examples/advanced_queries.py
   python examples/agent_comparison.py
   ```

3. **Explore Jupyter Notebooks:**
   ```bash
   jupyter notebook notebooks/
   ```

4. **Run the Test Suite:**
   ```bash
   pytest -v
   ```

5. **Start Building:**
   - Extend the ontology with your own classes
   - Add new SPARQL queries
   - Integrate with your AI agents via MCP

## Getting Help

- **Documentation**: Check `docs/` directory
- **Examples**: See `examples/` directory
- **Issues**: Open an issue on GitHub
- **Questions**: Check the README or documentation

## Uninstallation

To completely remove the project:

```bash
# Stop and remove Docker containers
docker-compose down -v

# Remove virtual environment
deactivate
rm -rf venv  # or rmdir /s venv on Windows

# Remove project directory
cd ..
rm -rf enterprise-ontology-ai-agents
```

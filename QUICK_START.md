# Quick Start Guide - 5 Minutes to Running

Get the project up and running in 5 minutes!

## Prerequisites Check

```bash
# Check Python (need 3.9+)
python --version

# Check Docker
docker --version
docker-compose --version

# Check Git
git --version
```

## Fast Setup (5 Steps)

### 1. Clone and Enter

```bash
git clone https://github.com/cloudbadal007/enterprise-ontology-ai-agents.git
cd enterprise-ontology-ai-agents
```

### 2. Setup Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure

```bash
# Copy and edit .env
cp .env.example .env
# Edit .env - at minimum set DATABASE_URL and ONTOLOGY_ENDPOINT
```

### 4. Start Services

```bash
# Start Docker services
docker-compose up -d

# Wait 30 seconds
sleep 30  # or just wait manually
```

### 5. Run Example

```bash
# Materialize data (one-time setup)
python -c "from src.integration.data_bridge import DataBridge; from src.utils.config import config; bridge = DataBridge(config.DATABASE_URL, config.ONTOLOGY_ENDPOINT); bridge.sync_data()"

# Run example
python examples/basic_usage.py
```

## That's It! 🎉

You should see output showing the ontology agent finding at-risk VIP shipments.

## Next Steps

- Try `python examples/advanced_queries.py`
- Open `jupyter notebook notebooks/` for interactive exploration
- Read `README.md` for full documentation

## Troubleshooting

**Services not starting?**
```bash
docker-compose logs
docker-compose restart
```

**Import errors?**
```bash
# Make sure venv is activated
which python  # should show venv path
pip install -r requirements.txt
```

**Database connection errors?**
```bash
# Check services are running
docker-compose ps
# Check .env file has correct DATABASE_URL
```

For detailed help, see [INSTALLATION.md](INSTALLATION.md)

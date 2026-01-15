#!/usr/bin/env python3
"""Setup script to materialize SQL data to RDF ontology."""

from src.integration.data_bridge import DataBridge
from src.utils.config import config
from src.utils.logging import get_logger

logger = get_logger(__name__)


def main():
    """Main setup function."""
    logger.info("Starting data materialization...")
    
    try:
        bridge = DataBridge(
            sql_db_url=config.DATABASE_URL,
            ontology_endpoint=config.ONTOLOGY_ENDPOINT
        )
        
        logger.info("Syncing data from SQL to ontology...")
        bridge.sync_data()
        
        logger.info("✓ Setup complete! Data has been materialized to ontology.")
        print("\n" + "="*60)
        print("SUCCESS: Data materialization complete!")
        print("="*60)
        print("\nYou can now:")
        print("  - Run examples: python examples/basic_usage.py")
        print("  - Start MCP server: docker-compose up mcp-server")
        print("  - Open notebooks: jupyter notebook notebooks/")
        print()
        
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        print(f"\nERROR: Setup failed - {e}")
        print("\nTroubleshooting:")
        print("  1. Check Docker services are running: docker-compose ps")
        print("  2. Verify .env file has correct DATABASE_URL and ONTOLOGY_ENDPOINT")
        print("  3. Check service logs: docker-compose logs postgres blazegraph")
        raise


if __name__ == "__main__":
    main()

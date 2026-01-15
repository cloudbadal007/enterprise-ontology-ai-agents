"""MCP server for ontology access."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from src.mcp.tools import (
    MCPTools,
    QueryOntologyInput,
    CheckBusinessRuleInput,
    ExplainRelationshipInput,
    SuggestActionsInput
)
from src.ontology.ontology_agent import OntologyAgent
from src.utils.logging import get_logger
from src.utils.config import config

logger = get_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Ontology MCP Server",
    description="Model Context Protocol server for ontology-powered AI agents",
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ontology agent and tools
ontology_agent = OntologyAgent()
mcp_tools = MCPTools(ontology_agent)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "Ontology MCP Server",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/tools/query_ontology")
async def query_ontology(input_data: QueryOntologyInput) -> Dict[str, Any]:
    """
    Execute a semantic query on the ontology.

    This is the main tool for AI agents to query the ontology.
    """
    try:
        result = mcp_tools.query_ontology(input_data)
        return result
    except Exception as e:
        logger.error(f"Query ontology failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/tools/check_business_rule")
async def check_business_rule(input_data: CheckBusinessRuleInput) -> Dict[str, Any]:
    """
    Validate a business rule using ontology constraints.
    """
    try:
        result = mcp_tools.check_business_rule(input_data)
        return result
    except Exception as e:
        logger.error(f"Check business rule failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/tools/explain_relationship")
async def explain_relationship(input_data: ExplainRelationshipInput) -> Dict[str, Any]:
    """
    Explain relationships for an entity.
    """
    try:
        result = mcp_tools.explain_relationship(input_data)
        return result
    except Exception as e:
        logger.error(f"Explain relationship failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/tools/suggest_actions")
async def suggest_actions(input_data: SuggestActionsInput) -> Dict[str, Any]:
    """
    Suggest actions based on ontology rules and entity state.
    """
    try:
        result = mcp_tools.suggest_actions(input_data)
        return result
    except Exception as e:
        logger.error(f"Suggest actions failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tools")
async def list_tools() -> Dict[str, Any]:
    """List all available tools."""
    return {
        "tools": [
            {
                "name": "query_ontology",
                "description": "Execute a semantic query on the ontology",
                "endpoint": "/tools/query_ontology",
                "input_schema": QueryOntologyInput.model_json_schema()
            },
            {
                "name": "check_business_rule",
                "description": "Validate a business rule using ontology constraints",
                "endpoint": "/tools/check_business_rule",
                "input_schema": CheckBusinessRuleInput.model_json_schema()
            },
            {
                "name": "explain_relationship",
                "description": "Explain relationships for an entity",
                "endpoint": "/tools/explain_relationship",
                "input_schema": ExplainRelationshipInput.model_json_schema()
            },
            {
                "name": "suggest_actions",
                "description": "Suggest actions based on ontology rules",
                "endpoint": "/tools/suggest_actions",
                "input_schema": SuggestActionsInput.model_json_schema()
            }
        ]
    }


@app.get("/analytics")
async def get_analytics() -> Dict[str, Any]:
    """Get analytics from the ontology agent."""
    return ontology_agent.get_analytics()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.mcp.ontology_server:app",
        host=config.MCP_SERVER_HOST,
        port=config.MCP_SERVER_PORT,
        reload=True
    )

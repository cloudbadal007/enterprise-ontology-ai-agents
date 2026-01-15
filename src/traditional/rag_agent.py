"""Traditional RAG agent implementation for comparison."""

from typing import List, Dict, Any, Optional
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from src.traditional.vector_store import VectorStore
from src.utils.logging import get_logger
from src.utils.config import config

logger = get_logger(__name__)


class RAGAgent:
    """
    Traditional RAG agent that uses vector similarity search and multiple LLM calls.
    
    This approach is inefficient because it requires:
    1. Multiple similarity searches
    2. Multiple LLM calls to piece together information
    3. No semantic reasoning or inference
    4. Higher costs due to repeated API calls
    """

    def __init__(self, vector_db: VectorStore, sql_db_url: str):
        """
        Initialize the RAG agent.

        Args:
            vector_db: Vector store instance
            sql_db_url: PostgreSQL connection URL
        """
        if not config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required for RAG agent")

        self.vector_db = vector_db
        self.sql_db_url = sql_db_url
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0,
            openai_api_key=config.OPENAI_API_KEY
        )
        
        # Cost tracking
        self.cost_tracker = {
            "total_calls": 0,
            "total_tokens": 0,
            "total_cost": 0.0,
            "calls_by_type": {}
        }
        
        logger.info("Initialized traditional RAG agent")

    def _execute_sql(self, query: str) -> List[Dict[str, Any]]:
        """Execute SQL query and return results."""
        try:
            conn = psycopg2.connect(self.sql_db_url)
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"SQL query failed: {e}")
            raise

    def _track_cost(self, call_type: str, tokens: int, cost: float) -> None:
        """Track API costs."""
        self.cost_tracker["total_calls"] += 1
        self.cost_tracker["total_tokens"] += tokens
        self.cost_tracker["total_cost"] += cost
        self.cost_tracker["calls_by_type"][call_type] = (
            self.cost_tracker["calls_by_type"].get(call_type, 0) + 1
        )

    def find_at_risk_vip_shipments(self) -> List[Dict[str, Any]]:
        """
        Find VIP customer shipments that are at risk.
        
        This is the INEFFICIENT approach that requires multiple steps:
        1. Search for VIP customers
        2. Search for their orders
        3. Search for shipments with high risk
        4. Combine results with LLM reasoning
        
        Compare this with the ontology agent's single-query approach!
        """
        logger.info("Finding at-risk VIP shipments (RAG approach)")
        
        # Step 1: Find VIP customers (LLM call #1)
        vip_query = "Find all VIP tier customers"
        vip_docs = self.vector_db.similarity_search(vip_query, k=10)
        
        vip_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a data analyst. Extract customer IDs from the following documents."),
            ("user", "Extract all VIP customer IDs from: {documents}")
        ])
        
        vip_chain = vip_prompt | self.llm
        vip_response = vip_chain.invoke({"documents": str(vip_docs)})
        
        # Estimate cost for this call
        self._track_cost("find_vip_customers", 500, 0.015)  # Approximate
        
        # Step 2: Query SQL for VIP customer IDs (we'll parse the response)
        # In reality, this would require another LLM call to convert to SQL
        sql_query = """
            SELECT DISTINCT c.id as customer_id, c.name, c.tier
            FROM customers c
            WHERE c.tier = 'VIP'
        """
        vip_customers = self._execute_sql(sql_query)
        vip_customer_ids = [c["customer_id"] for c in vip_customers]
        
        # Step 3: Find orders for VIP customers (LLM call #2)
        orders_query = f"Find all orders for customer IDs: {vip_customer_ids}"
        order_docs = self.vector_db.similarity_search(orders_query, k=20)
        
        order_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a data analyst. Extract order information."),
            ("user", "Find orders for VIP customers: {customer_ids}\n\nDocuments: {documents}")
        ])
        
        order_chain = order_prompt | self.llm
        order_response = order_chain.invoke({
            "customer_ids": vip_customer_ids,
            "documents": str(order_docs)
        })
        
        self._track_cost("find_vip_orders", 800, 0.024)
        
        # Step 4: Query SQL for orders
        order_ids_placeholder = ",".join([str(cid) for cid in vip_customer_ids])
        orders_sql = f"""
            SELECT o.id as order_id, o.customer_id, o.status, o.priority
            FROM orders o
            WHERE o.customer_id IN ({order_ids_placeholder})
        """
        orders = self._execute_sql(orders_sql)
        order_ids = [o["order_id"] for o in orders]
        
        # Step 5: Find high-risk shipments (LLM call #3)
        risk_query = "Find shipments with high risk scores or delays"
        risk_docs = self.vector_db.similarity_search(risk_query, k=15)
        
        risk_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a data analyst. Identify high-risk shipments."),
            ("user", "Find shipments with risk_score > 0.7 or delay_hours > 24 for orders: {order_ids}\n\nDocuments: {documents}")
        ])
        
        risk_chain = risk_prompt | self.llm
        risk_response = risk_chain.invoke({
            "order_ids": order_ids,
            "documents": str(risk_docs)
        })
        
        self._track_cost("find_high_risk_shipments", 700, 0.021)
        
        # Step 6: Final SQL query to get actual results
        if order_ids:
            order_ids_str = ",".join([str(oid) for oid in order_ids])
            final_sql = f"""
                SELECT 
                    s.id as shipment_id,
                    s.order_id,
                    s.carrier,
                    s.status,
                    s.risk_score,
                    s.delay_hours,
                    s.estimated_delivery,
                    o.customer_id,
                    c.name as customer_name,
                    c.tier
                FROM shipments s
                JOIN orders o ON s.order_id = o.id
                JOIN customers c ON o.customer_id = c.id
                WHERE o.customer_id IN ({order_ids_placeholder})
                  AND (s.risk_score > 0.7 OR s.delay_hours > 24)
                  AND c.tier = 'VIP'
                ORDER BY s.risk_score DESC, s.delay_hours DESC
            """
        else:
            return []
        
        results = self._execute_sql(final_sql)
        
        # Step 7: Final LLM call to format and explain results (LLM call #4)
        format_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a data analyst. Format and explain the results."),
            ("user", "Format these at-risk VIP shipments: {results}")
        ])
        
        format_chain = format_prompt | self.llm
        format_response = format_chain.invoke({"results": str(results)})
        
        self._track_cost("format_results", 600, 0.018)
        
        logger.info(f"Found {len(results)} at-risk VIP shipments using RAG approach")
        logger.warning(f"Required {self.cost_tracker['calls_by_type'].get('find_vip_customers', 0) + len(self.cost_tracker['calls_by_type'])} LLM calls")
        
        return results

    def track_costs(self) -> Dict[str, Any]:
        """
        Get cost tracking information.

        Returns:
            Dictionary with cost metrics
        """
        return {
            "total_calls": self.cost_tracker["total_calls"],
            "total_tokens": self.cost_tracker["total_tokens"],
            "total_cost_usd": round(self.cost_tracker["total_cost"], 4),
            "calls_by_type": self.cost_tracker["calls_by_type"],
            "average_cost_per_call": round(
                self.cost_tracker["total_cost"] / max(self.cost_tracker["total_calls"], 1),
                4
            )
        }

    def get_analytics(self) -> Dict[str, Any]:
        """
        Get comprehensive analytics including costs and performance.

        Returns:
            Dictionary with analytics data
        """
        return {
            "agent_type": "Traditional RAG",
            "costs": self.track_costs(),
            "approach": "Multiple LLM calls with vector similarity search",
            "limitations": [
                "No semantic reasoning",
                "Requires multiple API calls",
                "Higher latency",
                "Higher costs",
                "No inference rules"
            ]
        }

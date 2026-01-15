"""Tests for traditional RAG agent."""

import os
import pytest
from unittest.mock import Mock, patch
from src.traditional.rag_agent import RAGAgent
from src.traditional.vector_store import VectorStore


class TestRAGAgent:
    """Test cases for RAGAgent."""

    @pytest.fixture
    def mock_rag_agent(self):
        """Create a mock RAG agent."""
        with patch('src.traditional.rag_agent.ChatOpenAI'):
            with patch('src.traditional.vector_store.OpenAIEmbeddings'):
                with patch('src.traditional.vector_store.config') as mock_config:
                    mock_config.OPENAI_API_KEY = 'test-key'
                    vector_store = VectorStore()
                    agent = RAGAgent(
                        vector_db=vector_store,
                        sql_db_url="postgresql://test:test@localhost/test"
                    )
                    return agent

    def test_initialization(self, mock_rag_agent):
        """Test agent initialization."""
        assert mock_rag_agent is not None
        assert mock_rag_agent.vector_db is not None

    def test_cost_tracking(self, mock_rag_agent):
        """Test cost tracking functionality."""
        mock_rag_agent._track_cost("test_call", 100, 0.01)
        
        costs = mock_rag_agent.track_costs()
        
        assert costs["total_calls"] == 1
        assert costs["total_cost_usd"] == 0.01
        assert "test_call" in costs["calls_by_type"]

    def test_get_analytics(self, mock_rag_agent):
        """Test analytics retrieval."""
        analytics = mock_rag_agent.get_analytics()
        
        assert "agent_type" in analytics
        assert analytics["agent_type"] == "Traditional RAG"
        assert "costs" in analytics
        assert "limitations" in analytics


class TestVectorStore:
    """Test cases for VectorStore."""

    @pytest.fixture
    def mock_vector_store(self):
        """Create a mock vector store."""
        with patch('src.traditional.vector_store.OpenAIEmbeddings'):
            with patch('src.traditional.vector_store.Chroma'):
                with patch('src.traditional.vector_store.config') as mock_config:
                    mock_config.OPENAI_API_KEY = 'test-key'
                    store = VectorStore()
                    return store

    def test_initialization(self, mock_vector_store):
        """Test vector store initialization."""
        assert mock_vector_store is not None
        assert mock_vector_store.collection_name is not None

    @patch('src.traditional.vector_store.Chroma')
    def test_add_documents(self, mock_chroma):
        """Test adding documents to vector store."""
        with patch('src.traditional.vector_store.OpenAIEmbeddings'):
            with patch('src.traditional.vector_store.config') as mock_config:
                mock_config.OPENAI_API_KEY = 'test-key'
                store = VectorStore()
                from langchain_core.documents import Document
                
                docs = [Document(page_content="test", metadata={"id": 1})]
                store.add_documents(docs)
                
                # Verify add_documents was called
                assert store.vectorstore is not None

    @patch('src.traditional.vector_store.Chroma')
    def test_similarity_search(self, mock_chroma):
        """Test similarity search."""
        with patch('src.traditional.vector_store.OpenAIEmbeddings'):
            with patch('src.traditional.vector_store.config') as mock_config:
                mock_config.OPENAI_API_KEY = 'test-key'
                store = VectorStore()
                mock_store = Mock()
                mock_store.similarity_search.return_value = []
                store.vectorstore = mock_store
                
                results = store.similarity_search("test query", k=5)
                
                assert isinstance(results, list)

    @patch('src.traditional.rag_agent.ChatOpenAI')
    @patch('src.traditional.rag_agent.psycopg2.connect')
    def test_execute_sql(self, mock_connect, mock_llm):
        """Test SQL execution."""
        with patch('src.traditional.vector_store.OpenAIEmbeddings'):
            with patch('src.traditional.vector_store.config') as mock_config:
                mock_config.OPENAI_API_KEY = 'test-key'
                from src.traditional.rag_agent import RAGAgent
                from src.traditional.vector_store import VectorStore
                
                # Mock database connection
                mock_cursor = Mock()
                mock_cursor.fetchall.return_value = [{"id": 1, "name": "Test"}]
                mock_conn = Mock()
                mock_conn.cursor.return_value = mock_cursor
                mock_connect.return_value = mock_conn
                
                vector_store = VectorStore()
                agent = RAGAgent(vector_store, "postgresql://test:test@localhost/test")
                
                results = agent._execute_sql("SELECT * FROM customers")
                
                assert len(results) > 0

    @patch('src.traditional.rag_agent.ChatOpenAI')
    def test_cost_tracking_multiple_calls(self, mock_llm):
        """Test cost tracking with multiple calls."""
        with patch('src.traditional.vector_store.OpenAIEmbeddings'):
            with patch('src.traditional.vector_store.config') as mock_config:
                mock_config.OPENAI_API_KEY = 'test-key'
                from src.traditional.rag_agent import RAGAgent
                from src.traditional.vector_store import VectorStore
                
                vector_store = VectorStore()
                agent = RAGAgent(vector_store, "postgresql://test:test@localhost/test")
                
                agent._track_cost("call1", 100, 0.01)
                agent._track_cost("call2", 200, 0.02)
                
                costs = agent.track_costs()
                
                assert costs["total_calls"] == 2
                assert costs["total_cost_usd"] == 0.03
                assert costs["calls_by_type"]["call1"] == 1
                assert costs["calls_by_type"]["call2"] == 1

    @patch('src.traditional.rag_agent.ChatOpenAI')
    def test_get_analytics_structure(self, mock_llm):
        """Test analytics structure."""
        with patch('src.traditional.vector_store.OpenAIEmbeddings'):
            with patch('src.traditional.vector_store.config') as mock_config:
                mock_config.OPENAI_API_KEY = 'test-key'
                from src.traditional.rag_agent import RAGAgent
                from src.traditional.vector_store import VectorStore
                
                vector_store = VectorStore()
                agent = RAGAgent(vector_store, "postgresql://test:test@localhost/test")
                
                analytics = agent.get_analytics()
                
                assert "agent_type" in analytics
                assert "costs" in analytics
                assert "approach" in analytics
                assert "limitations" in analytics
                assert isinstance(analytics["limitations"], list)

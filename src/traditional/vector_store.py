"""Vector store implementation for traditional RAG approach."""

from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from src.utils.logging import get_logger
from src.utils.config import config

logger = get_logger(__name__)


class VectorStore:
    """
    Vector store for storing and retrieving documents using similarity search.
    
    This is the traditional RAG approach that requires multiple LLM calls
    and lacks semantic reasoning capabilities.
    """

    def __init__(self, collection_name: str = "enterprise_data"):
        """
        Initialize the vector store.

        Args:
            collection_name: Name of the ChromaDB collection
        """
        if not config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required for vector store")

        self.collection_name = collection_name
        self.embeddings = OpenAIEmbeddings(openai_api_key=config.OPENAI_API_KEY)
        
        # Initialize ChromaDB
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory="./chroma_db"
        ))
        
        self.vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            client=self.client
        )
        
        logger.info(f"Initialized vector store with collection: {collection_name}")

    def add_documents(self, documents: List[Document]) -> None:
        """
        Add documents to the vector store.

        Args:
            documents: List of Document objects to add
        """
        self.vectorstore.add_documents(documents)
        logger.info(f"Added {len(documents)} documents to vector store")

    def similarity_search(
        self, query: str, k: int = 5, filter: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        Perform similarity search.

        Args:
            query: Search query
            k: Number of results to return
            filter: Optional metadata filter

        Returns:
            List of similar documents
        """
        results = self.vectorstore.similarity_search(query, k=k, filter=filter)
        logger.debug(f"Similarity search for '{query}' returned {len(results)} results")
        return results

    def similarity_search_with_score(
        self, query: str, k: int = 5
    ) -> List[tuple[Document, float]]:
        """
        Perform similarity search with relevance scores.

        Args:
            query: Search query
            k: Number of results to return

        Returns:
            List of tuples (document, score)
        """
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        logger.debug(f"Similarity search with scores returned {len(results)} results")
        return results

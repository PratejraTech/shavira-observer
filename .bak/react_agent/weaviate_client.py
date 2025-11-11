"""Weaviate client for retrieval operations in the RAG pipeline.

This module provides a lightweight HTTP client for querying Weaviate to retrieve
relevant context for RAG operations. It supports both vector similarity search
and hybrid search (combining vector and keyword search).
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Sequence

import requests
from dotenv import load_dotenv

load_dotenv()


class WeaviateRetrievalClient:
    """Lightweight HTTP client for Weaviate retrieval operations."""

    def __init__(self, base_url: Optional[str] = None, api_key: Optional[str] = None, timeout: int = 30):
        """Initialize the Weaviate client.
        
        Args:
            base_url: Weaviate base URL (defaults to WEAVIATE_URL env var)
            api_key: Weaviate API key (defaults to WEAVIATE_API_KEY env var)
            timeout: Request timeout in seconds
        """
        self.base_url = (base_url or os.getenv("WEAVIATE_URL", "")).rstrip("/")
        if not self.base_url:
            raise RuntimeError("WEAVIATE_URL environment variable is required.")
        
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        
        api_key = api_key or os.getenv("WEAVIATE_API_KEY")
        if api_key:
            self.session.headers["Authorization"] = f"Bearer {api_key}"
        
        self.timeout = timeout
        self.class_name = os.getenv("WEAVIATE_CLASS_NAME", "CompilarCollection")

    def search(
        self,
        query: str,
        limit: int = 5,
        search_type: str = "hybrid",
        alpha: float = 0.5,
        properties: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Search Weaviate for relevant documents.
        
        Args:
            query: Search query text
            limit: Maximum number of results to return
            search_type: Type of search ("bm25", "nearText", "hybrid")
            alpha: Weight for hybrid search (0.0 = pure keyword, 1.0 = pure vector)
            properties: Properties to include in results
            
        Returns:
            List of matching documents with relevance scores
        """
        if search_type not in ["bm25", "nearText", "hybrid"]:
            raise ValueError(f"Unsupported search type: {search_type}")
        
        if not properties:
            properties = ["theme", "question", "answer", "context", "source_docs"]
        
        # Build the GraphQL query based on search type
        if search_type == "bm25":
            query_str = self._build_bm25_query(query, limit, properties)
        elif search_type == "nearText":
            query_str = self._build_near_text_query(query, limit, properties)
        else:  # hybrid
            query_str = self._build_hybrid_query(query, limit, alpha, properties)
        
        response = self.session.post(
            f"{self.base_url}/v1/graphql",
            json={"query": query_str},
            timeout=self.timeout,
        )
        
        if response.status_code != 200:
            raise RuntimeError(f"Weaviate query failed: {response.status_code} {response.text}")
        
        result = response.json()
        
        if "errors" in result:
            # Handle errors gracefully - some search types might not be available
            if "nearText" in str(result["errors"]) or "hybrid" in str(result["errors"]):
                # Fall back to BM25 search if vector search is not available
                return self.search(query, limit, "bm25", properties=properties)
            else:
                raise RuntimeError(f"Weaviate query errors: {result['errors']}")
        
        # Extract and format results
        objects = result.get("data", {}).get("Get", {}).get(self.class_name, [])
        return self._format_results(objects)

    def _build_bm25_query(self, query: str, limit: int, properties: List[str]) -> str:
        """Build BM25 keyword search query."""
        props_str = "\n          ".join(properties)
        return f"""
        {{
          Get {{
            {self.class_name}(
              limit: {limit}
              bm25: {{
                query: "{query}"
                properties: {json.dumps(properties)}
              }}
            ) {{
              {props_str}
              _additional {{
                score
              }}
            }}
          }}
        }}
        """

    def _build_near_text_query(self, query: str, limit: int, properties: List[str]) -> str:
        """Build nearText vector similarity search query."""
        props_str = "\n          ".join(properties)
        return f"""
        {{
          Get {{
            {self.class_name}(
              limit: {limit}
              nearText: {{
                concepts: ["{query}"]
              }}
            ) {{
              {props_str}
              _additional {{
                distance
              }}
            }}
          }}
        }}
        """

    def _build_hybrid_query(self, query: str, limit: int, alpha: float, properties: List[str]) -> str:
        """Build hybrid search query combining vector and keyword search."""
        props_str = "\n          ".join(properties)
        return f"""
        {{
          Get {{
            {self.class_name}(
              limit: {limit}
              hybrid: {{
                query: "{query}"
                alpha: {alpha}
                properties: {json.dumps(properties)}
              }}
            ) {{
              {props_str}
              _additional {{
                score
              }}
            }}
          }}
        }}
        """

    def _format_results(self, objects: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format search results for consistent output."""
        formatted_results = []
        
        for obj in objects:
            # Extract additional metadata (score, distance, etc.)
            additional = obj.get("_additional", {})
            score = additional.get("score") or additional.get("distance")
            
            # Remove the _additional field and add formatted score
            formatted_obj = {k: v for k, v in obj.items() if k != "_additional"}
            formatted_obj["relevance_score"] = score
            
            # Combine text fields for easier processing
            text_parts = []
            for field in ["question", "context", "answer"]:
                if field in formatted_obj and formatted_obj[field]:
                    text_parts.append(formatted_obj[field])
            
            formatted_obj["combined_text"] = " ".join(text_parts)
            formatted_results.append(formatted_obj)
        
        return formatted_results

    def get_context_for_query(
        self,
        query: str,
        max_context_length: int = 2000,
        search_type: str = "hybrid",
    ) -> str:
        """Get formatted context for a query suitable for RAG.
        
        Args:
            query: The query to search for
            max_context_length: Maximum length of context to return
            search_type: Type of search to perform
            
        Returns:
            Formatted context string for RAG
        """
        results = self.search(query, limit=10, search_type=search_type)
        
        if not results:
            return "No relevant context found."
        
        context_parts = []
        current_length = 0
        
        for i, result in enumerate(results, 1):
            # Format each result
            source = result.get("source_docs", "Unknown source")
            theme = result.get("theme", "Unknown theme")
            combined_text = result.get("combined_text", "")
            relevance_score = result.get("relevance_score", 0)
            
            # Truncate if too long
            if len(combined_text) > 300:
                combined_text = combined_text[:300] + "..."
            
            context_entry = f"[{i}] Source: {source} | Theme: {theme}\n{combined_text}\n"
            
            # Check if adding this entry would exceed the limit
            if current_length + len(context_entry) > max_context_length:
                break
                
            context_parts.append(context_entry)
            current_length += len(context_entry)
        
        return "\n".join(context_parts)


# Global client instance for easy access
_client_instance: Optional[WeaviateRetrievalClient] = None


def get_weaviate_client() -> WeaviateRetrievalClient:
    """Get or create the global Weaviate client instance."""
    global _client_instance
    if _client_instance is None:
        _client_instance = WeaviateRetrievalClient()
    return _client_instance

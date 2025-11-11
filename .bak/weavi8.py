"""Utility script to upsert the PILAR RAG dataset into Weaviate."""

from __future__ import annotations

import json
import os
from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import NAMESPACE_URL, UUID, uuid5

import requests
from dotenv import load_dotenv

load_dotenv()

WEAVIATE_URL = os.environ["WEAVIATE_URL"]
WEAVIATE_API_KEY = os.environ.get("WEAVIATE_API_KEY")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
DATA_PATH = Path(
    os.getenv(
        "WEAVIATE_BATCH_PATH",
        Path(__file__).resolve().parent / "weaviate_batch_pilar_rag_flattened.json",
    )
)

VECTORIZER = os.getenv("WEAVIATE_VECTORIZER", "none")
CLASS_NAME = os.getenv("WEAVIATE_CLASS_NAME", "PILARRAG")
EMBED_MODEL = os.getenv("WEAVIATE_EMBED_MODEL", "text-embedding-3-large")
EMBED_BATCH_SIZE = int(os.getenv("WEAVIATE_EMBED_BATCH_SIZE", "32"))

# ======================
# SCHEMA (nested object)
# ======================
CLASS_SCHEMA = {
    "class": CLASS_NAME,
    "description": "PILAR/EUCRM RAG corpus for collaboration knowledge.",
    "vectorizer": VECTORIZER,
    "moduleConfig": (
        {"text2vec-openai": {"model": EMBED_MODEL, "type": "text"}}
        if VECTORIZER == "text2vec-openai"
        else {}
    ),
    "replicationConfig": {"factor": 1},
    "invertedIndexConfig": {
        "bm25": {"k1": 1.2, "b": 0.75},
        "stopwords": {"preset": "en"},
    },
    "properties": [
        {
            "name": "id_alias",
            "dataType": ["text"],
            "indexSearchable": False,
            "indexFilterable": True,
        },
        {
            "name": "theme",
            "dataType": ["text"],
            "indexSearchable": True,
            "indexFilterable": True,
        },
        {
            "name": "question",
            "dataType": ["text"],
            "indexSearchable": True,
            "indexFilterable": False,
        },
        {
            "name": "answer",
            "dataType": ["text"],
            "indexSearchable": True,
            "indexFilterable": False,
        },
        {
            "name": "context",
            "dataType": ["text"],
            "indexSearchable": True,
            "indexFilterable": False,
        },
        {
            "name": "source_docs",
            "dataType": ["text"],
            "indexSearchable": True,
            "indexFilterable": True,
        },
        {
            "name": "citations",
            "dataType": ["text[]"],
            "indexSearchable": False,
            "indexFilterable": False,
        },
        {
            "name": "created_at",
            "dataType": ["text"],
            "indexSearchable": False,
            "indexFilterable": True,
        },
        {
            "name": "split",
            "dataType": ["text"],
            "indexSearchable": False,
            "indexFilterable": True,
        },
        {
            "name": "metadata",
            "dataType": ["object"],
            "description": "Nested metadata object exactly as provided.",
            "nestedProperties": [
                {"name": "doc_type", "dataType": ["text"], "indexFilterable": True},
                {
                    "name": "embedding_model",
                    "dataType": ["text"],
                    "indexFilterable": True,
                },
                {"name": "token_estimate", "dataType": ["int"], "indexFilterable": True},
                {"name": "difficulty", "dataType": ["text"], "indexFilterable": True},
                {
                    "name": "relevance_score",
                    "dataType": ["number"],
                    "indexFilterable": True,
                },
                {
                    "name": "retrieval_chunk_id",
                    "dataType": ["text"],
                    "indexFilterable": True,
                },
                {
                    "name": "pipeline_version",
                    "dataType": ["text"],
                    "indexFilterable": True,
                },
                {
                    "name": "export_timestamp",
                    "dataType": ["text"],
                    "indexFilterable": True,
                },
            ],
        },
    ],
}


class WeaviateHttpClient:
    """Lightweight HTTP client for talking to the Weaviate REST API."""

    def __init__(self, base_url: str, api_key: Optional[str] = None, timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        if api_key:
            self.session.headers["Authorization"] = f"Bearer {api_key}"
        self.timeout = timeout

    def get_schema(self) -> Dict[str, Any]:
        response = self.session.get(
            f"{self.base_url}/v1/schema", timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()

    def create_class(self, schema: Dict[str, Any]) -> None:
        response = self.session.post(
            f"{self.base_url}/v1/schema", json=schema, timeout=self.timeout
        )
        response.raise_for_status()

    def upsert_object(
        self,
        class_name: str,
        uuid: UUID,
        properties: Dict[str, Any],
        vector: Optional[Sequence[float]] = None,
    ) -> None:
        payload: Dict[str, Any] = {
            "class": class_name,
            "id": str(uuid),
            "properties": properties,
        }
        if vector is not None:
            payload["vector"] = vector

        response = self.session.put(
            f"{self.base_url}/v1/objects/{class_name}/{uuid}",
            json=payload,
            timeout=self.timeout,
        )
        if response.status_code not in (200, 201):
            raise RuntimeError(
                f"Failed to upsert object {uuid}: {response.status_code} {response.text}"
            )

    def graphql(self, query: str) -> Dict[str, Any]:
        response = self.session.post(
            f"{self.base_url}/v1/graphql",
            json={"query": query},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()


def ensure_class(client: WeaviateHttpClient) -> None:
    """Create the target class if it is missing."""
    schema = client.get_schema()
    names = {c["class"] for c in schema.get("classes", [])}
    if CLASS_NAME in names:
        return
    client.create_class(CLASS_SCHEMA)


def iter_objects(batch_file: Path) -> Iterator[Dict[str, Any]]:
    """Yield each object from the batch file."""
    with batch_file.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if isinstance(payload, dict) and "objects" in payload:
        items: Iterable[Dict[str, Any]] = payload["objects"]
    elif isinstance(payload, list):
        items = payload
    else:
        raise ValueError("Unsupported JSON structure in batch payload.")

    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Batch item must be a JSON object.")
        yield item


def deterministic_uuid(alias: str) -> UUID:
    """Generate a deterministic UUID for Weaviate based on the source identifier."""
    return uuid5(NAMESPACE_URL, f"{CLASS_NAME}:{alias}")


def build_properties(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize the raw payload into a Weaviate properties dictionary."""
    metadata = raw.get("metadata") or {}
    properties: Dict[str, Any] = {
        "id_alias": raw.get("id"),
        "theme": raw.get("theme"),
        "question": raw.get("question"),
        "answer": raw.get("answer"),
        "context": raw.get("context"),
        "source_docs": raw.get("source_docs"),
        # Optional properties omitted from the source payload.
        "citations": raw.get("citations"),
        "created_at": raw.get("created_at"),
        "split": raw.get("split"),
        "metadata": metadata if metadata else None,
    }
    # Remove empty/null entries so Weaviate is not sent unset values.
    return {k: v for k, v in properties.items() if v not in (None, [], {})}


def _text_to_embed(props: Dict[str, Any]) -> str:
    """Concatenate key fields to form the embedding text."""
    parts = [
        props.get("question") or "",
        props.get("context") or "",
        props.get("answer") or "",
    ]
    return "\n\n".join([part for part in parts if part])


def generate_embeddings(texts: Sequence[str]) -> List[List[float]]:
    """Generate embeddings for the supplied texts using the OpenAI API."""
    if not OPENAI_API_KEY:
        raise RuntimeError("Set OPENAI_API_KEY to generate external embeddings.")

    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    vectors: List[List[float]] = []
    for start in range(0, len(texts), EMBED_BATCH_SIZE):
        chunk = list(texts[start : start + EMBED_BATCH_SIZE])
        response = client.embeddings.create(model=EMBED_MODEL, input=chunk)
        chunk_vectors: List[Optional[List[float]]] = [None] * len(chunk)
        for item in response.data:
            chunk_vectors[item.index] = item.embedding
        if any(vector is None for vector in chunk_vectors):
            raise RuntimeError("Embedding response contained missing vector entries.")
        vectors.extend(chunk_vectors)  # type: ignore[arg-type]
    return vectors


def batch_upsert(client: WeaviateHttpClient, batch_file: Path) -> None:
    """Upsert each object from the batch JSON into Weaviate."""
    objects = list(iter_objects(batch_file))
    if not objects:
        print("No objects found in payload; nothing to upsert.")
        return

    vectors: List[Optional[Sequence[float]]]
    if VECTORIZER == "none":
        texts = [_text_to_embed(obj) for obj in objects]
        embeddings = generate_embeddings(texts)
        vectors = list(embeddings)
    else:
        vectors = [None] * len(objects)

    for idx, raw_obj in enumerate(objects):
        if "id" not in raw_obj:
            raise ValueError("Each object requires an 'id' field to derive a UUID.")
        identifier = str(raw_obj["id"])
        uuid_value = deterministic_uuid(identifier)
        properties = build_properties(raw_obj)
        vector = vectors[idx] if idx < len(vectors) else None
        client.upsert_object(CLASS_NAME, uuid_value, properties, vector=vector)
        if (idx + 1) % 50 == 0 or idx == len(objects) - 1:
            print(f"Upserted {idx + 1}/{len(objects)} objects")


def verify_bm25(client: WeaviateHttpClient) -> None:
    """Run a BM25 query to sanity-check ingestion."""
    query = f"""
    {{
      Get {{
        {CLASS_NAME}(
          limit: 3
          bm25: {{
            query: "PILAR model represents collaboration"
            properties: ["question", "context", "answer"]
          }}
        ) {{
          id_alias
          theme
          question
          source_docs
        }}
      }}
    }}
    """
    result = client.graphql(query)
    print("BM25 results:", json.dumps(result, indent=2))


def verify_near_text(client: WeaviateHttpClient) -> None:
    """Run a nearText query if vectors are present."""
    query = f"""
    {{
      Get {{
        {CLASS_NAME}(
          limit: 3
          nearText: {{
            concepts: ["PILAR collaboration model"]
          }}
        ) {{
          id_alias
          theme
          question
          source_docs
        }}
      }}
    }}
    """
    try:
        result = client.graphql(query)
        print("nearText results:", json.dumps(result, indent=2))
    except requests.HTTPError as err:
        print("nearText query skipped/failed:", err)


def verify_hybrid(client: WeaviateHttpClient) -> None:
    """Run a hybrid query when both vector and keyword capabilities are enabled."""
    query = f"""
    {{
      Get {{
        {CLASS_NAME}(
          limit: 3
          hybrid: {{
            query: "what is PILAR collaboration"
            alpha: 0.5
          }}
        ) {{
          id_alias
          theme
          question
          source_docs
        }}
      }}
    }}
    """
    try:
        result = client.graphql(query)
        print("Hybrid results:", json.dumps(result, indent=2))
    except requests.HTTPError as err:
        print("Hybrid query skipped/failed:", err)


def main() -> None:
    """Entry point for the ingest script."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Batch JSON not found at {DATA_PATH}")

    client = WeaviateHttpClient(WEAVIATE_URL, WEAVIATE_API_KEY)
    ensure_class(client)
    batch_upsert(client, DATA_PATH)

    verify_bm25(client)
    verify_near_text(client)
    verify_hybrid(client)
    print("✅ Ingestion complete.")


if __name__ == "__main__":
    main()

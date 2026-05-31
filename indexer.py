import json
import psycopg2
import psycopg2.extras
from langchain_core.documents import Document
from langchain_postgres import PGVector
from config import get_embeddings, DATABASE_URL, VECTOR_COLLECTION


def _asset_to_doc(asset: dict) -> Document:
    tags_str = " ".join(asset.get("tags", []))
    content = f"{asset.get('category', '')} {tags_str} {asset.get('description', '')}".strip()
    return Document(
        page_content=content,
        metadata={
            "asset_id":    asset["asset_id"],
            "image_url":   asset["image_url"],
            "category":    asset.get("category", ""),
            "tags":        json.dumps(asset.get("tags", []), ensure_ascii=False),
            "description": asset.get("description", ""),
        },
    )


def store_asset(asset: dict, database_url: str = None) -> None:
    """Insert asset metadata into media_assets and add embedding to pgvector."""
    url = database_url or DATABASE_URL
    conn = psycopg2.connect(url)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO media_assets
                  (asset_id, image_url, category, tags, description, input_tokens, output_tokens)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (asset_id) DO UPDATE SET
                  category=EXCLUDED.category, tags=EXCLUDED.tags,
                  description=EXCLUDED.description
                """,
                (
                    asset["asset_id"], asset["image_url"],
                    asset.get("category"), asset.get("tags", []),
                    asset.get("description"),
                    asset.get("input_tokens", 0), asset.get("output_tokens", 0),
                ),
            )
        conn.commit()
    finally:
        conn.close()

    vs = PGVector(
        embeddings=get_embeddings(),
        collection_name=VECTOR_COLLECTION,
        connection=url,
        use_jsonb=True,
    )
    vs.add_documents([_asset_to_doc(asset)])


def search_assets(query: str, category: str = "", limit: int = 6,
                  database_url: str = None) -> list[dict]:
    """Semantic search over indexed assets. Returns list with score."""
    url = database_url or DATABASE_URL
    vs = PGVector(
        embeddings=get_embeddings(),
        collection_name=VECTOR_COLLECTION,
        connection=url,
        use_jsonb=True,
    )
    filter_dict = {"category": category} if category else None
    results = vs.similarity_search_with_score(query, k=limit, filter=filter_dict)

    return [
        {
            "asset_id":    doc.metadata["asset_id"],
            "image_url":   doc.metadata["image_url"],
            "category":    doc.metadata.get("category", ""),
            "tags":        json.loads(doc.metadata.get("tags", "[]")),
            "description": doc.metadata.get("description", ""),
            "score":       round(float(score), 4),
        }
        for doc, score in results
    ]


def list_assets(limit: int = 20, database_url: str = None) -> list[dict]:
    """Return recent assets from media_assets table (no vector search)."""
    url = database_url or DATABASE_URL
    conn = psycopg2.connect(url)
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                "SELECT asset_id, image_url, category, tags, description, created_at "
                "FROM media_assets ORDER BY created_at DESC LIMIT %s",
                (limit,),
            )
            return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

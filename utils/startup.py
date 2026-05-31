import psycopg2
from config import DATABASE_URL, VECTOR_COLLECTION

_DDL = """
CREATE TABLE IF NOT EXISTS media_assets (
    id           SERIAL PRIMARY KEY,
    asset_id     VARCHAR(36) UNIQUE NOT NULL DEFAULT gen_random_uuid()::text,
    image_url    TEXT        NOT NULL,
    category     VARCHAR(50),
    tags         TEXT[]      NOT NULL DEFAULT '{}',
    description  TEXT,
    input_tokens  INTEGER    DEFAULT 0,
    output_tokens INTEGER    DEFAULT 0,
    created_at   TIMESTAMPTZ DEFAULT NOW()
);
"""


def _table_exists(conn) -> bool:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT EXISTS(SELECT 1 FROM information_schema.tables "
            "WHERE table_schema='public' AND table_name='media_assets')"
        )
        return cur.fetchone()[0]


def _vectors_exist(conn) -> bool:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT EXISTS(SELECT 1 FROM information_schema.tables "
            "WHERE table_schema='public' AND table_name='langchain_pg_collection')"
        )
        if not cur.fetchone()[0]:
            return False
        cur.execute(
            "SELECT COUNT(*) FROM langchain_pg_embedding e "
            "JOIN langchain_pg_collection c ON e.collection_id = c.uuid "
            "WHERE c.name = %s",
            (VECTOR_COLLECTION,),
        )
        return cur.fetchone()[0] > 0


def check_and_init():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not set.")

    conn = psycopg2.connect(DATABASE_URL)
    try:
        needs_table = not _table_exists(conn)
        needs_seed = not _vectors_exist(conn)
    finally:
        conn.close()

    if needs_table:
        conn2 = psycopg2.connect(DATABASE_URL)
        try:
            with conn2.cursor() as cur:
                cur.execute(_DDL)
            conn2.commit()
            print("[startup] media_assets table created.")
        finally:
            conn2.close()

    if needs_seed:
        print("[startup] Seeding sample assets...")
        from data.seed_assets import seed
        seed()

    if not needs_table and not needs_seed:
        print("[startup] Media library already initialized, skipping.")

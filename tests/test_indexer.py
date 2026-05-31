from unittest.mock import patch, MagicMock


def _make_asset(asset_id="test-001", category="跑步装备",
                tags=None, description="红色专业跑鞋") -> dict:
    return {
        "asset_id": asset_id,
        "image_url": "https://example.com/shoe.jpg",
        "category": category,
        "tags": tags or ["红色", "跑鞋"],
        "description": description,
        "input_tokens": 100,
        "output_tokens": 30,
    }


def test_store_asset_inserts_to_db_and_pgvector():
    from indexer import store_asset
    with patch("indexer.psycopg2.connect") as mock_conn_cls, \
         patch("indexer.PGVector") as mock_vs, \
         patch("indexer.get_embeddings"):
        mock_conn = MagicMock()
        mock_conn.__enter__ = MagicMock(return_value=mock_conn)
        mock_conn.__exit__ = MagicMock(return_value=False)
        mock_conn_cls.return_value = mock_conn
        mock_cur = MagicMock()
        mock_cur.__enter__ = MagicMock(return_value=mock_cur)
        mock_cur.__exit__ = MagicMock(return_value=False)
        mock_conn.cursor.return_value = mock_cur

        store_asset(_make_asset())

    assert mock_conn_cls.called
    assert mock_vs.return_value.add_documents.called


def test_search_assets_returns_results():
    from indexer import search_assets
    mock_doc = MagicMock()
    mock_doc.metadata = {
        "asset_id": "test-001",
        "image_url": "https://example.com/shoe.jpg",
        "category": "跑步装备",
        "tags": '["红色", "跑鞋"]',
        "description": "红色专业跑鞋",
    }
    with patch("indexer.PGVector") as mock_vs, \
         patch("indexer.get_embeddings"):
        mock_vs.return_value.similarity_search_with_score.return_value = [
            (mock_doc, 0.93)
        ]
        results = search_assets("红色跑鞋", limit=3)

    assert len(results) == 1
    assert results[0]["asset_id"] == "test-001"
    assert results[0]["score"] == 0.93


def test_search_assets_with_category_filter():
    from indexer import search_assets
    mock_doc = MagicMock()
    mock_doc.metadata = {
        "asset_id": "test-002",
        "image_url": "https://example.com/tent.jpg",
        "category": "户外露营",
        "tags": '["帐篷", "防水"]',
        "description": "四季防水露营帐篷",
    }
    with patch("indexer.PGVector") as mock_vs, \
         patch("indexer.get_embeddings"):
        mock_vs.return_value.similarity_search_with_score.return_value = [
            (mock_doc, 0.88)
        ]
        results = search_assets("防水帐篷", category="户外露营", limit=3)

    assert len(results) == 1
    assert results[0]["category"] == "户外露营"

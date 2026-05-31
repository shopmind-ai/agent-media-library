import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    with patch("utils.startup.check_and_init"):
        import importlib
        import main as m
        importlib.reload(m)
        yield TestClient(m.app)


def test_upload_action(client):
    mock_tag = {
        "category": "跑步装备", "tags": ["红色", "跑鞋"],
        "description": "红色专业跑鞋", "colors": ["红色"],
        "usage": {"input_tokens": 500, "output_tokens": 80},
    }
    with patch("tagger.tag_image", return_value=mock_tag), \
         patch("indexer.store_asset"):
        resp = client.post("/invoke", json={
            "action": "upload",
            "image_url": "https://example.com/shoe.jpg",
        })
    assert resp.status_code == 200
    body = resp.json()
    assert "asset_id" in body
    assert body["category"] == "跑步装备"
    assert body["usage"]["input_tokens"] == 500


def test_upload_missing_url_returns_error(client):
    resp = client.post("/invoke", json={"action": "upload"})
    assert resp.status_code == 200
    assert "error" in resp.json()


def test_search_action(client):
    mock_results = [{"asset_id": "abc", "image_url": "https://x.com/a.jpg",
                     "category": "跑步装备", "tags": ["红色"], "description": "跑鞋", "score": 0.92}]
    with patch("indexer.search_assets", return_value=mock_results):
        resp = client.post("/invoke", json={"action": "search", "query": "红色跑鞋"})
    assert resp.status_code == 200
    assert len(resp.json()["results"]) == 1
    assert resp.json()["results"][0]["score"] == 0.92


def test_list_action(client):
    mock_assets = [{"asset_id": "abc", "image_url": "https://x.com/a.jpg",
                    "category": "健身器材", "tags": ["哑铃"], "description": "哑铃套装"}]
    with patch("indexer.list_assets", return_value=mock_assets):
        resp = client.post("/invoke", json={"action": "list"})
    assert resp.status_code == 200
    assert len(resp.json()["assets"]) == 1


def test_unknown_action_returns_error(client):
    resp = client.post("/invoke", json={"action": "invalid"})
    assert "error" in resp.json()


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["service"] == "agent-media-library"

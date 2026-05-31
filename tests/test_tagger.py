from unittest.mock import patch, MagicMock
import json


def test_tag_image_returns_structured_result():
    from tagger import tag_image
    mock_resp = MagicMock()
    mock_resp.content = json.dumps({
        "category": "跑步装备",
        "tags": ["红色", "轻量", "碳纤维中底"],
        "description": "一双专业马拉松跑步鞋，红色配色，碳纤维中底，适合长距离路跑。",
        "colors": ["红色", "白色"]
    })
    mock_resp.usage_metadata = {"input_tokens": 512, "output_tokens": 80}

    with patch("tagger.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = tag_image("https://example.com/shoe.jpg")

    assert result["category"] == "跑步装备"
    assert "红色" in result["tags"]
    assert len(result["description"]) > 0
    assert result["usage"]["input_tokens"] == 512


def test_tag_image_with_hint():
    from tagger import tag_image
    mock_resp = MagicMock()
    mock_resp.content = json.dumps({
        "category": "健身器材",
        "tags": ["哑铃", "可调节", "铸铁"],
        "description": "可调节哑铃套装，5-30kg，铸铁材质。",
        "colors": ["黑色", "银色"]
    })
    mock_resp.usage_metadata = {"input_tokens": 520, "output_tokens": 70}

    with patch("tagger.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = tag_image("https://example.com/dumbbell.jpg", product_hint="哑铃")

    assert result["category"] == "健身器材"
    assert result["usage"]["output_tokens"] == 70


def test_tag_image_handles_invalid_json_gracefully():
    from tagger import tag_image
    mock_resp = MagicMock()
    mock_resp.content = "This is not JSON"
    mock_resp.usage_metadata = {"input_tokens": 100, "output_tokens": 10}

    with patch("tagger.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = tag_image("https://example.com/img.jpg")

    assert result["category"] == "其他"
    assert result["tags"] == []
    assert result["description"] == "This is not JSON"


def test_tag_image_handles_partial_json():
    from tagger import tag_image
    mock_resp = MagicMock()
    mock_resp.content = json.dumps({"category": "户外露营"})
    mock_resp.usage_metadata = {"input_tokens": 200, "output_tokens": 20}

    with patch("tagger.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = tag_image("https://example.com/tent.jpg")

    assert result["category"] == "户外露营"
    assert result["tags"] == []
    assert result["description"] == ""

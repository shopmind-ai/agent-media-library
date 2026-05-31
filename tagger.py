import json
from langchain_core.messages import HumanMessage
from config import get_llm
from utils.usage import TokenUsage, accumulate, zero

_PROMPT = """分析这张电商产品图片，提取以下信息并以JSON格式返回（只返回JSON，不要解释）：
{
  "category": "跑步装备|健身器材|户外露营|其他",
  "tags": ["标签1", "标签2", "标签3"],
  "description": "产品描述（30字以内）",
  "colors": ["主色调1", "主色调2"]
}"""

_PROMPT_WITH_HINT = """分析这张电商产品图片（商品名称提示：{hint}），提取以下信息并以JSON格式返回（只返回JSON，不要解释）：
{{
  "category": "跑步装备|健身器材|户外露营|其他",
  "tags": ["标签1", "标签2", "标签3"],
  "description": "产品描述（30字以内）",
  "colors": ["主色调1", "主色调2"]
}}"""


def tag_image(image_url: str, product_hint: str = "") -> dict:
    """Call Claude Vision to analyze an image URL. Returns parsed tags + usage."""
    llm = get_llm()
    prompt_text = _PROMPT_WITH_HINT.format(hint=product_hint) if product_hint else _PROMPT

    message = HumanMessage(content=[
        {"type": "image_url", "image_url": {"url": image_url}},
        {"type": "text", "text": prompt_text},
    ])
    response = llm.invoke([message])
    usage = accumulate(zero(), response)

    try:
        raw = response.content.strip().strip("```json").strip("```").strip()
        data = json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        return {
            "category": "其他",
            "tags": [],
            "description": response.content,
            "colors": [],
            "usage": usage,
        }

    return {
        "category": data.get("category", "其他"),
        "tags": data.get("tags", []),
        "description": data.get("description", ""),
        "colors": data.get("colors", []),
        "usage": usage,
    }

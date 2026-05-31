import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
from utils.startup import check_and_init
from utils.usage import zero


@asynccontextmanager
async def lifespan(app: FastAPI):
    check_and_init()
    yield


app = FastAPI(title="ShopMind Media Library Agent", version="1.0.0", lifespan=lifespan)


class InvokeRequest(BaseModel):
    action: str                # "upload" | "search" | "list"
    image_url: str = ""
    product_hint: str = ""
    query: str = ""
    limit: int = 6
    category: str = ""


@app.post("/invoke")
def invoke(req: InvokeRequest):
    if req.action == "upload":
        if not req.image_url:
            return {"error": "image_url is required for upload action"}

        from tagger import tag_image
        result = tag_image(req.image_url, req.product_hint)
        asset_id = str(uuid.uuid4())

        from indexer import store_asset
        store_asset({
            "asset_id":     asset_id,
            "image_url":    req.image_url,
            "category":     result["category"],
            "tags":         result["tags"],
            "description":  result["description"],
            "input_tokens":  result["usage"]["input_tokens"],
            "output_tokens": result["usage"]["output_tokens"],
        })
        return {
            "asset_id":    asset_id,
            "image_url":   req.image_url,
            "category":    result["category"],
            "tags":        result["tags"],
            "description": result["description"],
            "usage":       result["usage"],
        }

    elif req.action == "search":
        if not req.query:
            return {"error": "query is required for search action"}

        from indexer import search_assets
        results = search_assets(req.query, category=req.category, limit=req.limit)
        return {"results": results, "usage": zero()}

    elif req.action == "list":
        from indexer import list_assets
        assets = list_assets(limit=req.limit or 20)
        return {"assets": assets, "usage": zero()}

    else:
        return {"error": f"Unknown action: {req.action}. Use 'upload', 'search', or 'list'."}


@app.get("/health")
def health():
    return {"status": "ok", "service": "agent-media-library"}

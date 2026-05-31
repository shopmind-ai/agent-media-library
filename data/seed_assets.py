"""
Pre-tagged seed assets using public Unsplash product images.
Bypasses Claude Vision to avoid API cost during initialization.
"""
import os
import sys
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from indexer import store_asset

SAMPLE_ASSETS = [
    {
        "asset_id": str(uuid.uuid5(uuid.NAMESPACE_URL, "shopmind-shoe-red")),
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400",
        "category": "跑步装备",
        "tags": ["红色", "跑鞋", "专业", "轻量"],
        "description": "专业马拉松跑步鞋，红色配色，碳纤维中底，适合长距离路跑",
        "input_tokens": 0, "output_tokens": 0,
    },
    {
        "asset_id": str(uuid.uuid5(uuid.NAMESPACE_URL, "shopmind-yoga-mat")),
        "image_url": "https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=400",
        "category": "健身器材",
        "tags": ["瑜伽垫", "防滑", "TPE", "蓝色"],
        "description": "专业瑜伽垫，TPE材质，双面防滑，蓝色，6mm厚度",
        "input_tokens": 0, "output_tokens": 0,
    },
    {
        "asset_id": str(uuid.uuid5(uuid.NAMESPACE_URL, "shopmind-camping-tent")),
        "image_url": "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?w=400",
        "category": "户外露营",
        "tags": ["帐篷", "露营", "防水", "绿色", "四季"],
        "description": "四季通用露营帐篷，防水指数3000mm，绿色，适合3-4人使用",
        "input_tokens": 0, "output_tokens": 0,
    },
    {
        "asset_id": str(uuid.uuid5(uuid.NAMESPACE_URL, "shopmind-dumbbell")),
        "image_url": "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=400",
        "category": "健身器材",
        "tags": ["哑铃", "可调节", "铸铁", "黑色"],
        "description": "可调节哑铃套装，5-30kg，铸铁材质，黑色，附收纳架",
        "input_tokens": 0, "output_tokens": 0,
    },
    {
        "asset_id": str(uuid.uuid5(uuid.NAMESPACE_URL, "shopmind-backpack")),
        "image_url": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400",
        "category": "户外露营",
        "tags": ["登山包", "背包", "防水", "橙色", "轻量"],
        "description": "轻量登山背包45L，防水材质，橙色，人体工学背负，重量仅1.2kg",
        "input_tokens": 0, "output_tokens": 0,
    },
]


def seed():
    print(f"Seeding {len(SAMPLE_ASSETS)} sample assets...")
    for asset in SAMPLE_ASSETS:
        store_asset(asset)
        print(f"  ✓ {asset['category']}: {asset['description'][:30]}...")
    print("Asset seeding complete.")


if __name__ == "__main__":
    seed()

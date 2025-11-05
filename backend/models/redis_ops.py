import json
from bson import ObjectId
from backend.db_connections import redis_client


def _stringify_objectid(obj):
    if isinstance(obj, ObjectId):
        return str(obj)
    if isinstance(obj, dict):
        return {k: _stringify_objectid(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_stringify_objectid(v) for v in obj]
    return obj


def cache_stock(book_id, stock):
    redis_client.set(f"stock:{book_id}", stock)


def get_cached_stock(book_id):
    val = redis_client.get(f"stock:{book_id}")
    return int(val) if val else None


def cache_book(book_id, book_data, ttl=600):
    safe_data = _stringify_objectid(book_data)
    redis_client.setex(f"book:{book_id}", ttl, json.dumps(safe_data))


def get_cached_book(book_id):
    val = redis_client.get(f"book:{book_id}")
    return json.loads(val) if val else None


def increment_sales(book_id, qty):
    redis_client.zincrby("sales_rank", qty, book_id)


def get_top_sellers(limit=5):
    return redis_client.zrevrange("sales_rank", 0, limit - 1, withscores=True)
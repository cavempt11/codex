"""Normalize third-party product payloads into internal product records."""

from __future__ import annotations

from typing import Any


def safe_float(value: Any, default: float = 0.0) -> float:
    """Convert common API number formats into float values."""

    if value is None:
        return default
    if isinstance(value, (int, float)):
        return float(value)
    try:
        cleaned = str(value).replace(",", "").strip()
        return float(cleaned) if cleaned else default
    except ValueError:
        return default


def safe_int(value: Any, default: int = 0) -> int:
    """Convert common API number formats into integer values."""

    return int(safe_float(value, float(default)))


def normalize_product(raw_item: dict[str, Any]) -> dict[str, Any]:
    """Map provider-specific product fields into the analyzer schema."""

    return {
        "product_id": raw_item.get("id") or raw_item.get("item_id"),
        "title": raw_item.get("title") or raw_item.get("item_name"),
        "price_jpy": raw_item.get("price_jpy") or raw_item.get("price"),
        "weekly_sales": safe_int(raw_item.get("weekly_sales") or raw_item.get("sales_7d")),
        "rating": safe_float(raw_item.get("rating")),
        "weight_g": safe_float(raw_item.get("weight_g")),
        "bad_reviews": raw_item.get("bad_reviews") or [],
    }


def dedupe_products(products: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate products by product ID while preserving order."""

    seen: set[Any] = set()
    deduped: list[dict[str, Any]] = []
    for product in products:
        product_id = product.get("product_id")
        if product_id and product_id in seen:
            continue
        if product_id:
            seen.add(product_id)
        deduped.append(product)
    return deduped

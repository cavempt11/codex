"""Product filtering rules for Japan-market selection."""

from __future__ import annotations

from typing import Any

from .config import Settings


def filter_products(products: list[dict[str, Any]], settings: Settings) -> list[dict[str, Any]]:
    """Filter normalized products by rating, weight, and weekly sales."""

    filtered_list: list[dict[str, Any]] = []
    for product in products:
        rating = product.get("rating", 0.0)
        weight = product.get("weight_g", 0.0)
        weekly_sales = product.get("weekly_sales", 0)

        if not (settings.min_rating <= rating <= settings.max_rating):
            continue
        if weight > settings.max_weight_g:
            continue
        if weekly_sales < settings.min_weekly_sales:
            continue

        filtered_list.append(
            {
                "product_id": product.get("product_id"),
                "title": product.get("title"),
                "price_jpy": product.get("price_jpy"),
                "weekly_sales": weekly_sales,
                "rating": rating,
                "top_bad_reviews": product.get("bad_reviews", [])[:3],
            }
        )
    return filtered_list

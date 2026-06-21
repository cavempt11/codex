"""API client for fetching Temu JP market data from a third-party provider."""

from __future__ import annotations

import time
from typing import Any

import requests

from .config import Settings


RETRY_STATUS_CODES = {429, 500, 502, 503, 504}


def fetch_temu_jp_data(keyword: str, settings: Settings) -> list[dict[str, Any]]:
    """Fetch product data for one keyword with retry and backoff."""

    headers = {
        "Authorization": f"Bearer {settings.temu_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "keyword": keyword,
        "region": settings.target_site,
        "page": 1,
        "page_size": 20,
    }

    for attempt in range(1, 4):
        try:
            response = requests.post(
                settings.temu_api_url,
                json=payload,
                headers=headers,
                timeout=10,
            )
            if response.status_code in {401, 403}:
                print(f"[-] API authentication failed for keyword {keyword}: {response.status_code}")
                return []
            if response.status_code in RETRY_STATUS_CODES and attempt < 3:
                time.sleep(2 ** (attempt - 1))
                continue
            response.raise_for_status()
            data = response.json().get("data", [])
            return data if isinstance(data, list) else []
        except requests.RequestException as exc:
            if attempt == 3:
                print(f"[-] Network request failed for keyword {keyword}: {exc}")
                return []
            time.sleep(2 ** (attempt - 1))
        except ValueError as exc:
            print(f"[-] Invalid JSON response for keyword {keyword}: {exc}")
            return []
    return []

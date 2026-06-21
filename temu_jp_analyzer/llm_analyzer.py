"""LLM-powered product analysis for Temu Japan selection reports."""

from __future__ import annotations

import json
from typing import Any

import requests

from .config import Settings

TOKEN_LIMIT = 8000
OPENAI_CHAT_COMPLETIONS_URL = "https://api.openai.com/v1/chat/completions"


def estimate_tokens(text: str) -> int:
    """Conservative token estimate for mixed Japanese, Chinese, and English text."""

    return max(1, len(text) // 2)


def _build_prompt(filtered_data: list[dict[str, Any]]) -> str:
    return f"""
你是一位精通日本跨境电商（Temu JP 与 Amazon JP）的顶级选品专家兼数据分析师。
以下是已通过轻量化、高频指标初筛出来的 Temu 日本站商品数据：
{json.dumps(filtered_data, ensure_ascii=False, indent=2)}

请根据这些数据进行深度智能化分析，并在最终报告中回复以下内容（请严格使用结构化 Markdown 格式）：

## 1. 爆款潜力诊断
- 找出数据中销售增速最快、最迎合日本“精致/收纳/空间利用”文化的1-2个单品，并说明理由。

## 2. 差评痛点转化（改良机会）
- 分析数据中提供的日本消费者差评（注意日本消费者极度看重：材质异味、说明书是否为地道日语、包装变形、尺寸微小偏差）。
- 告诉我们如何通过供应链改良这些痛点以实现差异化竞争。

## 3. 定价与利润策略
- 结合日本站日元（JPY）售价，给出建议的供货价区间及测款退货率预警。
""".strip()


def _call_openai(prompt: str, settings: Settings) -> str:
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.openai_model,
        "messages": [
            {"role": "system", "content": "你是一个严谨的跨境电商数据分析专家，只基于客观数据做推理。"},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }

    response = requests.post(
        OPENAI_CHAT_COMPLETIONS_URL,
        json=payload,
        headers=headers,
        timeout=60,
    )
    response.raise_for_status()
    body = response.json()
    choices = body.get("choices") or []
    if not choices:
        raise RuntimeError("OpenAI response did not contain any choices")
    return choices[0]["message"]["content"]


def _slice_products(products: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    batches: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    for product in products:
        candidate = current + [product]
        if current and estimate_tokens(_build_prompt(candidate)) > TOKEN_LIMIT:
            batches.append(current)
            current = [product]
        else:
            current = candidate
    if current:
        batches.append(current)
    return batches


def analyze_with_codex(filtered_data: list[dict[str, Any]], settings: Settings) -> str:
    """Analyze filtered product data and return a Markdown report."""

    if not filtered_data:
        return "暂无符合过滤条件的筛选数据。"

    prompt = _build_prompt(filtered_data)
    if estimate_tokens(prompt) <= TOKEN_LIMIT:
        return _call_openai(prompt, settings)

    partial_reports = []
    for index, batch in enumerate(_slice_products(filtered_data), start=1):
        batch_prompt = _build_prompt(batch)
        partial_reports.append(f"## 分批分析 {index}\n\n{_call_openai(batch_prompt, settings)}")

    summary_prompt = """
以下是多个批次的 Temu 日本站商品分析报告。请合并为一份最终 Markdown 报告，保留最佳 1-2 个选品建议、共同差评痛点、供应链改良建议、定价与退货率预警。

{reports}
""".strip().format(reports="\n\n---\n\n".join(partial_reports))
    return _call_openai(summary_prompt, settings)

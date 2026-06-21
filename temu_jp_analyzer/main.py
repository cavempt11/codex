"""Command-line workflow for Temu Japan product analysis."""

from __future__ import annotations

import time

from .api_client import fetch_temu_jp_data
from .config import load_settings
from .filters import filter_products
from .llm_analyzer import analyze_with_codex
from .normalizer import dedupe_products, normalize_product
from .report_writer import save_markdown_report


def main() -> None:
    settings = load_settings()
    print("[*] 启动 Temu 日本站自动化选品监控系统...")
    all_raw_data = []

    for keyword in settings.keywords:
        print(f"[*] 正在抓取日本站关键词: 【{keyword}】 的市场数据...")
        all_raw_data.extend(fetch_temu_jp_data(keyword, settings))
        time.sleep(1.5)

    print(f"[*] 抓取完成，共获得 {len(all_raw_data)} 条原始商品数据。")
    normalized_data = [normalize_product(item) for item in all_raw_data]
    normalized_data = dedupe_products(normalized_data)
    print(f"[*] 去重后剩余 {len(normalized_data)} 条商品数据。")

    print("[*] 正在根据日本仓储物流及评分模型进行数据清洗...")
    clean_data = filter_products(normalized_data, settings)
    print(f"[+] 清洗完毕，锁定潜力目标商品 {len(clean_data)} 款。")

    print("[*] 正在将结构化数据交由 AI 选品专家进行矩阵分析...")
    final_report = analyze_with_codex(clean_data, settings)

    print("\n" + "=" * 20 + " SYSTEM OUTPUT REPORT " + "=" * 20)
    print(final_report)
    print("=" * 60)

    output_path = save_markdown_report(final_report)
    print(f"[+] 报告已保存到: {output_path}")


if __name__ == "__main__":
    main()

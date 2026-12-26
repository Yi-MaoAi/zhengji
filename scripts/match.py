# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""按处境描述对模型卡做关键词粗筛（辅助，不替代智能体核证）。

用法：python scripts/match.py "同事总把活推给我" [--top 3] [--dir references/strategies]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cardlib import load_cards  # noqa: E402


def _tokens(query: str) -> list[str]:
    """把中文查询切成 2 字词，纯标准库实现。"""
    clean = "".join(ch for ch in query if "\u4e00" <= ch <= "\u9fff" or ch.isalnum())
    return list(dict.fromkeys(clean[i:i + 2] for i in range(len(clean) - 1)))


def match(query: str, strategies_dir: Path, top: int = 3) -> list[dict]:
    """返回按相关度降序的候选卡片列表（仅作粗筛，结论须由智能体核证）。"""
    cards = load_cards(strategies_dir)
    tokens = _tokens(query)
    scored = []
    for card in cards:
        haystack = " ".join(
            card[f] for f in ("名称", "白话释义", "核心模型", "适用场景", "不适用场景")
        )
        hits = [t for t in tokens if t in haystack]
        if hits:
            scored.append({
                "编号": card["编号"],
                "名称": card["名称"],
                "score": len(hits),
                "hits": hits,
                "适用场景": card["适用场景"],
            })
    scored.sort(key=lambda x: (-x["score"], int(x["编号"])))
    return scored[:top]


def main() -> int:
    parser = argparse.ArgumentParser(description="模型卡关键词粗筛")
    parser.add_argument("query", help="处境或问题陈述")
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--dir", default=None, help="模型卡目录")
    args = parser.parse_args()
    strategies_dir = Path(args.dir) if args.dir else Path(__file__).resolve().parent.parent / "references" / "strategies"
    for item in match(args.query, strategies_dir, args.top):
        print(f"第{item['编号']}条 {item['名称']} | 命中 {item['score']} | 适用：{item['适用场景']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

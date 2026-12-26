# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""校验模型卡完整性。

用法：python scripts/validate_cards.py [strategies_dir] [--expected N]
默认 strategies_dir = references/strategies
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cardlib import validate_cards  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="校验模型卡字段与编号")
    parser.add_argument("strategies_dir", nargs="?", help="模型卡目录")
    parser.add_argument("--expected", type=int, default=None, help="预期卡片总数")
    args = parser.parse_args(argv)
    base = Path(__file__).resolve().parent.parent
    strategies_dir = Path(args.strategies_dir) if args.strategies_dir else base / "references" / "strategies"
    result = validate_cards(strategies_dir, expected_count=args.expected)
    print(f"卡片数: {result['count']}" + (f" / {args.expected}" if args.expected else ""))
    if result["valid"]:
        print("校验通过：字段完整、编号连续、无占位符")
        return 0
    for err in result["errors"]:
        print("ERROR:", err)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

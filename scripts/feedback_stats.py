# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""统计用户反馈评分（JSONL，每行一条：score 1-5, scene, actionable 0/1, synthetic 可选）。

用法：python scripts/feedback_stats.py <feedback.jsonl>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def stats(path: Path) -> dict:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    valid = [r for r in rows if isinstance(r.get("score"), (int, float)) and 1 <= r["score"] <= 5]
    real = [r for r in valid if not r.get("synthetic")]
    avg = round(sum(r["score"] for r in valid) / len(valid), 2) if valid else None
    return {
        "total": len(rows),
        "valid": len(valid),
        "real_user_count": len(real),
        "avg_score": avg,
        "low_score_count": sum(1 for r in valid if r["score"] <= 3),
        "actionable_rate": round(sum(1 for r in valid if r.get("actionable")) / len(valid), 2) if valid else None,
    }


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print("usage: python scripts/feedback_stats.py <feedback.jsonl>")
        return 2
    print(json.dumps(stats(Path(args[0])), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""关键词粗筛测试。"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from match import match  # noqa: E402

CARD = """# 01 审慎评估
- **编号**：1
- **名称**：审慎评估
- **所属章节**：第一章
- **原文**：「兵者，国之大事。」
- **白话释义**：重大决策前必须审慎
- **核心模型**：重大决策审慎评估
- **适用场景**：不可逆投入、重大博弈
- **不适用场景**：低成本小事
- **风险提醒**：过度评估会错失窗口
- **关联条目**：02
"""


class MatchTest(unittest.TestCase):
    def test_match_returns_candidate(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "01-审慎评估.md").write_text(CARD, encoding="utf-8")
            got = match("重大决策 irreversible 博弈", p, top=3)
            self.assertTrue(got)
            self.assertEqual(got[0]["编号"], "1")

    def test_no_match_returns_empty(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "01-审慎评估.md").write_text(CARD, encoding="utf-8")
            self.assertEqual(match("zzzzzz", p), [])


if __name__ == "__main__":
    unittest.main()

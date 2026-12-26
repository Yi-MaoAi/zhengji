# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""反馈统计测试。"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from feedback_stats import stats  # noqa: E402


class FeedbackStatsTest(unittest.TestCase):
    def test_stats_ignores_invalid_scores(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "fb.jsonl"
            p.write_text(
                '{"score": 5, "actionable": 1, "synthetic": true}\n'
                '{"score": 3, "actionable": 0}\n'
                '{"score": 9}\n',
                encoding="utf-8",
            )
            s = stats(p)
            self.assertEqual(s["total"], 3)
            self.assertEqual(s["valid"], 2)
            self.assertEqual(s["real_user_count"], 1)
            self.assertEqual(s["avg_score"], 4.0)
            self.assertEqual(s["low_score_count"], 1)


if __name__ == "__main__":
    unittest.main()

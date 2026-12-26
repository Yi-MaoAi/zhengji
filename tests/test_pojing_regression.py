# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""《破境》回归基线校验。

CI 环境无本地破境项目时，仅校验本仓库收录的案例与基线记录；
本机存在 J:/破境/pojing 时，额外校验 72 张模型卡与字段完整性。
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from cardlib import validate_cards  # noqa: E402

POJING_FIELDS = (
    "篇号", "篇名", "原文", "白话释义", "核心模型",
    "适用场景", "不适用场景", "风险提醒", "关联篇目",
)
LOCAL_POJING = Path("J:/破境/pojing")


class PojingRegressionTest(unittest.TestCase):
    def test_case_record_contains_baseline(self):
        text = (ROOT / "references/cases/pojing.md").read_text(encoding="utf-8")
        for token in ("72 张", "6 例", "4.75", "待采集", "CODEBUDDY_SESSION_ID"):
            self.assertIn(token, text)

    def test_local_pojing_cards_if_present(self):
        strategies = LOCAL_POJING / "references/strategies"
        if not strategies.is_dir():
            self.skipTest("本机未安装破境项目，跳过 72 卡实测回归")
        result = validate_cards(strategies, required=POJING_FIELDS, expected_count=72)
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["count"], 72)


if __name__ == "__main__":
    unittest.main()

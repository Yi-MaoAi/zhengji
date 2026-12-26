# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""模型卡解析与校验测试。"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from cardlib import REQUIRED_FIELDS, validate_cards  # noqa: E402

CARD = """# 01 示例

- **编号**：1
- **名称**：示例
- **所属章节**：第一章
- **原文**：「示例原文。」
- **白话释义**：示例释义
- **核心模型**：示例模型
- **适用场景**：场景A
- **不适用场景**：场景B
- **风险提醒**：示例风险
- **关联条目**：02

> © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""


class ValidateCardsTest(unittest.TestCase):
    def test_valid_card_is_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "01-示例.md").write_text(CARD, encoding="utf-8")
            result = validate_cards(p, expected_count=1)
            self.assertTrue(result["valid"], result["errors"])
            self.assertEqual(result["count"], 1)

    def test_missing_field_detected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "01-示例.md").write_text(CARD.replace("- **风险提醒**：示例风险\n", ""), encoding="utf-8")
            result = validate_cards(p, expected_count=1)
            self.assertFalse(result["valid"])
            self.assertTrue(any("风险提醒" in e for e in result["errors"]))

    def test_placeholder_detected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "01-示例.md").write_text(CARD + "\nTODO: 补原文\n", encoding="utf-8")
            result = validate_cards(p, expected_count=1)
            self.assertFalse(result["valid"])
            self.assertTrue(any("占位符" in e for e in result["errors"]))

    def test_number_gap_detected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "01-示例.md").write_text(CARD, encoding="utf-8")
            two = CARD.replace("1", "3", 1).replace("# 01 示例", "# 03 示例", 1)
            (p / "03-示例.md").write_text(two, encoding="utf-8")
            result = validate_cards(p, expected_count=3)
            self.assertFalse(result["valid"])
            self.assertTrue(any("缺失编号" in e for e in result["errors"]))

    def test_custom_required_fields(self):
        self.assertIn("核心模型", REQUIRED_FIELDS)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "01-示例.md").write_text(CARD, encoding="utf-8")
            result = validate_cards(p, required=("编号", "名称", "原文"), expected_count=1)
            self.assertTrue(result["valid"], result["errors"])


if __name__ == "__main__":
    unittest.main()

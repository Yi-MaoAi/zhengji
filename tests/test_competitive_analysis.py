# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""G1 同类竞品分析规范与统一确认链路校验（纳入 CI）。"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = "© 2026 KouZiQiang"


class CompetitiveAnalysisTest(unittest.TestCase):
    def test_spec_and_template_exist_with_attribution(self):
        spec = (ROOT / "references/competitive-analysis.md").read_text(encoding="utf-8")
        tmpl = (ROOT / "templates/competitive-analysis.md").read_text(encoding="utf-8")
        self.assertIn(MARKER, spec)
        self.assertIn("{{AUTHOR}}", tmpl)
        for kw in ("3–5", "6 维", "依据 ID", "依据不足", "差异化取舍", "统一确认"):
            self.assertIn(kw, spec, f"规范缺少 {kw}")
        for kw in ("竞品对照表", "结论与依据映射", "差异化取舍", "依据清单", "统一确认"):
            self.assertIn(kw, tmpl, f"模板缺少 {kw}")

    def test_entry_and_onboarding_wire_it_in(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        onboard = (ROOT / "references/onboarding-prompt.md").read_text(encoding="utf-8")
        self.assertIn("同类竞品分析", skill)
        self.assertIn("references/competitive-analysis.md", skill)
        self.assertIn("设计与竞品结论统一确认", skill)
        self.assertIn("自动推导六步法", onboard)
        self.assertIn("依据不足", onboard)
        self.assertIn("禁止无依据的竞品断言", onboard)

    def test_intake_confirmation_is_unified(self):
        text = (ROOT / "references/intake-checklist.md").read_text(encoding="utf-8")
        self.assertIn("同类竞品分析（结论与依据，与设计统一确认）", text)
        self.assertIn("统一确认与下一步", text)
        self.assertIn("判断强度", text)

    def test_agent_and_plugin_version_aligned(self):
        agent = (ROOT / "expert/agents/zhengji.md").read_text(encoding="utf-8")
        self.assertIn("references/competitive-analysis.md", agent)
        self.assertIn("依据不足", agent)
        pj = json.loads((ROOT / "expert/.codebuddy-plugin/plugin.json").read_text(encoding="utf-8"))
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertEqual(pj["version"], "0.1.1")
        self.assertIn(f"version: {pj['version']}", cff)


if __name__ == "__main__":
    unittest.main()

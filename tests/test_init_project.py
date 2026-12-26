# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""一键骨架生成与专家包字段约束测试。"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from init_project import check_plugin_constraints, init_project, render  # noqa: E402


class InitProjectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads((ROOT / "examples/spec-pojing.json").read_text(encoding="utf-8"))

    def test_render_replaces_all_variables(self):
        out = render("Hello {{SLUG}} by {{AUTHOR}}", self.spec)
        self.assertEqual(out, "Hello pojing by KouZiQiang")
        with self.assertRaises(ValueError):
            render("Hello {{MISSING_VAR}}", self.spec)

    def test_init_project_writes_dual_entry(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "pojing"
            files = init_project(self.spec, target)
            self.assertIn("SKILL.md", files)
            self.assertIn("expert/.codebuddy-plugin/plugin.json", files)
            self.assertIn("expert/agents/pojing.md", files)
            self.assertIn(".github/workflows/ci.yml", files)
            self.assertIn("LICENSE", files)
            plugin = json.loads((target / "expert/.codebuddy-plugin/plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(plugin["name"], "pojing")
            self.assertEqual(plugin["defaultInitPrompt"]["zh"], plugin["quickPrompts"][0]["zh"])
            skill = (target / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: pojing", skill)
            self.assertIn("© 2026 KouZiQiang", skill)
            ci = (target / ".github/workflows/ci.yml").read_text(encoding="utf-8")
            self.assertIn('"3.11"', ci)
            self.assertNotIn('"3.9"', ci)

    def test_plugin_constraints(self):
        good = {
            "name": "x", "plugin": "x",
            "displayDescription": {"zh": "以七十二谋略模型拆解真实困境，对话追问看清局面，给出有出处可执行的方案。"},
            "tags": [1, 2, 3], "quickPrompts": [{"zh": "A"}, {"zh": "B"}, {"zh": "C"}],
            "defaultInitPrompt": {"zh": "A"},
        }
        self.assertEqual(check_plugin_constraints(good), [])
        bad = dict(good, tags=[1, 2])
        self.assertTrue(any("tags" in e for e in check_plugin_constraints(bad)))


if __name__ == "__main__":
    unittest.main()

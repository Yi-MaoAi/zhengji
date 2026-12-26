# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""发布自检与 zip 打包测试。"""
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from package_upload import make_zip, self_check  # noqa: E402

MIN_SKILL = "---\nname: demo\n---\n\n> © 2026 KouZiQiang\n"
MIN_PLUGIN = '{"name": "demo", "agentName": "demo", "plugin": "demo"}'


class PackageUploadTest(unittest.TestCase):
    def test_self_check_passes_clean_project(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "demo"
            (root / "expert/.codebuddy-plugin").mkdir(parents=True)
            (root / "expert/agents").mkdir(parents=True)
            (root / "SKILL.md").write_text(MIN_SKILL, encoding="utf-8")
            (root / "expert/.codebuddy-plugin/plugin.json").write_text(MIN_PLUGIN, encoding="utf-8")
            (root / "expert/agents/demo.md").write_text("# demo\n", encoding="utf-8")
            self.assertEqual(self_check(root), [])
            out = make_zip(root, Path(d) / "demo.zip")
            with zipfile.ZipFile(out) as z:
                self.assertIn("SKILL.md", z.namelist())

    def test_self_check_rejects_name_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "demo"
            root.mkdir()
            (root / "SKILL.md").write_text(MIN_SKILL.replace("name: demo", "name: other"), encoding="utf-8")
            errors = self_check(root)
            self.assertTrue(any("三处名称不一致" in e for e in errors))

    def test_self_check_rejects_protected_pdf_and_placeholder(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "demo"
            (root / "references").mkdir(parents=True)
            (root / "SKILL.md").write_text(MIN_SKILL, encoding="utf-8")
            (root / "references/book.pdf").write_bytes(b"%PDF-1.4")
            (root / "references/sop.md").write_text("TODO: 补内容\n", encoding="utf-8")
            errors = self_check(root)
            self.assertTrue(any("受保护" in e for e in errors))
            self.assertTrue(any("占位符" in e for e in errors))


if __name__ == "__main__":
    unittest.main()

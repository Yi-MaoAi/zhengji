# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""逐文件署名加固校验（纳入 CI）。"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUTHOR_MARKER = "© 2026 KouZiQiang"
LICENSE_MARKER = "Zhengji Community License v1.0"


class AttributionTest(unittest.TestCase):
    def _content_files(self):
        files = [
            ROOT / "SKILL.md", ROOT / "README.md",
            ROOT / "expert/agents/zhengji.md", ROOT / "expert/README.md",
        ]
        files += sorted((ROOT / "references").rglob("*.md"))
        files += sorted((ROOT / "examples").glob("*.md"))
        return [p for p in files if p.is_file()]

    def test_content_files_have_attribution(self):
        missing = []
        for p in self._content_files():
            text = p.read_text(encoding="utf-8")
            if AUTHOR_MARKER not in text or LICENSE_MARKER not in text:
                missing.append(str(p.relative_to(ROOT)).replace("\\", "/"))
        self.assertEqual(missing, [], f"缺少署名或许可: {missing}")

    def test_scripts_have_attribution(self):
        missing = [p.name for p in sorted((ROOT / "scripts").glob("*.py"))
                   if AUTHOR_MARKER not in p.read_text(encoding="utf-8")]
        self.assertEqual(missing, [], f"脚本缺少署名: {missing}")

    def test_templates_are_parameterized(self):
        for p in sorted((ROOT / "templates").iterdir()):
            if p.is_file():
                text = p.read_text(encoding="utf-8")
                self.assertIn("{{AUTHOR}}", text, f"{p.name} 缺少作者变量")
                self.assertIn("{{LICENSE_NAME}}", text, f"{p.name} 缺少许可变量")

    def test_legal_files_have_author(self):
        for name in ("LICENSE", "NOTICE", "CITATION.cff"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("KouZiQiang", text)
            self.assertIn("lyxiaokou@126.com", text)


if __name__ == "__main__":
    unittest.main()

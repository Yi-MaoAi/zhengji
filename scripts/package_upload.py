# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""发布自检 + 打包顶层直接含 SKILL.md 的技能 zip。

用法：python scripts/package_upload.py [--root <dir>] [--out <zip>] [--check-only]
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

SKILL_NAME_RE = re.compile(r"^name" + ":" + r"\s*([a-z][a-z0-9-]*)\s*$", re.MULTILINE)
_WIN_PATH = "[A-Za-z]" + ":" + chr(92) * 2
_USER_HOLDER = "<" + "your-" + "username>"
PLACEHOLDER_RE = re.compile(
    r"\{\{[A-Z0-9_]+\}\}|\u3014|" + "TO" + "DO|\u5f85\u586b|" + "YOUR" + "_|" + _USER_HOLDER + "|" + _WIN_PATH
)
STRICT_PLACEHOLDER_RE = re.compile(
    r"\u3014|\u5f85\u586b|" + "YOUR" + "_|" + _USER_HOLDER + "|" + _WIN_PATH
)
PROTECTED_RE = re.compile(r"\.(pdf|epub|mobi)$|ocr[-_]?full|page-\d{3}\.json", re.IGNORECASE)
EXCLUDED_DIRS = {".git", "__pycache__", ".venv"}


def self_check(root: Path) -> list[str]:
    """返回问题列表；空列表表示通过。"""
    errors: list[str] = []
    skill_md = root / "SKILL.md"
    plugin_json = root / "expert/.codebuddy-plugin/plugin.json"
    if not skill_md.is_file():
        return ["缺少根目录 SKILL.md"]
    m = SKILL_NAME_RE.search(skill_md.read_text(encoding="utf-8"))
    if not m:
        errors.append("SKILL.md frontmatter 缺少合法 name")
        skill_name = None
    else:
        skill_name = m.group(1)
    if skill_name and skill_name != root.name:
        errors.append(f"三处名称不一致：目录={root.name}, SKILL.md={skill_name}")
    if plugin_json.is_file():
        import json
        p = json.loads(plugin_json.read_text(encoding="utf-8"))
        if skill_name and p.get("name") != skill_name:
            errors.append(f"plugin.json name={p.get('name')} 与 SKILL.md={skill_name} 不一致")
        if not (root / "expert/agents" / f"{p.get('agentName', 'x')}.md").is_file():
            errors.append(f"缺少 agent 定义文件 expert/agents/{p.get('agentName')}.md")
    for p in root.rglob("*"):
        if not p.is_file() or any(part in EXCLUDED_DIRS for part in p.relative_to(root).parts):
            continue
        rel = p.relative_to(root).as_posix()
        if PROTECTED_RE.search(rel):
            errors.append(f"疑似受保护原书/OCR 文件: {rel}")
        if p.suffix.lower() in (".md", ".py", ".json", ".yml", ".yaml", ".cff"):
            text = p.read_text(encoding="utf-8", errors="ignore")
            if "templates/" in rel and "{{" in text:
                continue  # 模板目录允许变量占位符
            pattern = STRICT_PLACEHOLDER_RE if p.suffix.lower() == ".py" else PLACEHOLDER_RE
            hit = pattern.search(text)
            if hit:
                errors.append(f"占位符或本机路径: {rel} -> {hit.group(0)[:40]}")
    return errors


def make_zip(root: Path, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in __import__("os").walk(root):
            dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS]
            for f in files:
                p = Path(base) / f
                z.write(p, p.relative_to(root).as_posix())
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="发布自检与技能 zip 打包")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--out", default=None)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    errors = self_check(root)
    if errors:
        print("SELF-CHECK FAILED:")
        for e in errors:
            print(" -", e)
        return 1
    print("SELF-CHECK OK: 名称一致、无占位符与本机路径、无受保护文件")
    if not args.check_only:
        out = Path(args.out) if args.out else root.parent / f"{root.name}-skill.zip"
        make_zip(root, out)
        with zipfile.ZipFile(out) as z:
            has_root_skill = "SKILL.md" in z.namelist()
        print(f"ZIP: {out} ({out.stat().st_size} bytes), SKILL.md at root: {has_root_skill}")
        if not has_root_skill:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

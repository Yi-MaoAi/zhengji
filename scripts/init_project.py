# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""从《制作确认单》JSON 一键生成目标项目的双入口骨架与法务文档。

用法：python scripts/init_project.py <spec.json> --out <target_dir>
spec.json 的键即模板变量（SLUG、ZH_NAME、AUTHOR、AUTHOR_EMAIL 等）。
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

VAR_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"

NOTICE_TMPL = """{project_name}
Copyright (c) {year} {author} <{author_email}>
License: {license_name} (Source-Available; 非商用免费，商用需书面授权)

The structured knowledge cards, SOP, prompts, scripts, and documentation are
self-authored by this project. Quotations from the public-domain source text
are limited and attributed. This project does NOT include the source book scan,
its OCR full text, or modern commentary/illustrations, whose rights belong to
their respective copyright holder(s).

Author / 授权联系: {author} <{author_email}>
"""

DISCLAIMER_TMPL = """# 免责声明

本项目仅提供决策与学习思路参考，不承诺结果，不构成法律、税务、财务、医疗或投资持牌意见。
涉及上述专业事项时请咨询具备资质的专业人士。本项目不鼓励违法、欺诈、侵犯隐私或伤害他人的行为。

> © {year} {author} · {license_name} · 非商用免费，商用需书面授权 <{author_email}>
"""

CONTRIBUTING_TMPL = """# 贡献说明

欢迎提交问题与改进建议。提交贡献即表示你确认拥有相应权利，并同意以本项目同样的许可条款授权。
请勿提交受版权保护的原书扫描件、OCR 全文、现代译读或含个人信息的对话记录。

> © {year} {author} · {license_name} · 非商用免费，商用需书面授权 <{author_email}>
"""

SECURITY_TMPL = """# 安全说明

如发现安全问题，请通过 {author_email} 私下反馈，不要在公开 Issue 中披露细节。
本项目不采集、不上传用户的对话内容，也不要求任何敏感权限。

> © {year} {author} · {license_name} · 非商用免费，商用需书面授权 <{author_email}>
"""

README_TMPL = """# {zh_name} · {profession_zh}

> {one_line_position}

## 安装与使用

| 方式 | 操作 |
|---|---|
| WorkBuddy 技能 | 将本仓库打包为顶层直接含 `SKILL.md` 的 zip →「添加技能 → 上传技能」→ 新开会话 |
| WorkBuddy 专家 | 注册 `expert/` 到 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/{slug}` 并重新加载 |

触发词：{triggers}

## 目录结构

```
{slug}/
├── SKILL.md
├── README.md  LICENSE  NOTICE  DISCLAIMER.md  CONTRIBUTING.md  SECURITY.md  CITATION.cff
├── references/          # SOP、输出模板、场景索引、模型卡
├── scripts/  tests/  examples/
└── expert/              # .codebuddy-plugin/plugin.json + agents/ + avatars/
```

## 许可与边界

{license_name}（Source-Available）：非商用免费，商用需书面授权（<{author_email}>）。详见 `LICENSE` 与 `NOTICE`。
本项目不含原书扫描件、OCR 全文与现代译读，相关版权归原权利人所有。

> © {year} {author} · {license_name} · 非商用免费，商用需书面授权 <{author_email}>
"""

CITATION_TMPL = """cff-version: 1.2.0
message: "If you use {zh_name}, please cite it as below."
title: "{zh_name}"
version: 0.1.0
date-released: {date}
authors:
  - name: "{author}"
    email: "{author_email}"
repository-code: "https://github.com/{github_owner}/{slug}"
license: "LicenseRef-{license_suffix}"
"""

REQUIRED_VARS = (
    "SLUG", "BOOK_TITLE", "ZH_NAME", "PROFESSION_ZH", "ONE_LINE_POSITION", "TRIGGERS",
    "AUTHOR", "AUTHOR_EMAIL", "YEAR", "LICENSE_NAME", "LICENSE_IDENTIFIER_SUFFIX",
    "GITHUB_OWNER",
)


def render(text: str, values: dict[str, str]) -> str:
    """替换 {{VAR}}；若仍有未替换变量则报错。"""
    def repl(match: re.Match) -> str:
        key = match.group(1)
        if key not in values or values[key] in (None, ""):
            raise ValueError(f"缺少模板变量: {key}")
        return str(values[key])

    out = VAR_RE.sub(repl, text)
    left = VAR_RE.findall(out)
    if left:
        raise ValueError(f"仍存在未替换变量: {left}")
    return out


def check_plugin_constraints(plugin: dict) -> list[str]:
    """检查 WorkBuddy 专家包展示字段规范。"""
    errors = []
    zh_desc = plugin.get("displayDescription", {}).get("zh", "")
    if not (35 <= len(zh_desc) <= 55):
        errors.append(f"displayDescription.zh 长度 {len(zh_desc)}，建议 40-50 字")
    if len(plugin.get("tags", [])) != 3:
        errors.append("tags 必须固定 3 个")
    if len(plugin.get("quickPrompts", [])) != 3:
        errors.append("quickPrompts 必须固定 3 个")
    if plugin.get("defaultInitPrompt", {}).get("zh") != plugin.get("quickPrompts", [{}])[0].get("zh"):
        errors.append("defaultInitPrompt.zh 须与 quickPrompts[0].zh 一致")
    if plugin.get("plugin") != plugin.get("name"):
        errors.append("plugin 字段须与 name 一致")
    if plugin.get("agentName") not in ("", plugin.get("name")):
        pass  # 允许有业务语义的 agentName
    return errors


def init_project(spec: dict, out_dir: Path) -> list[str]:
    """生成目标项目骨架，返回生成的文件相对路径列表。"""
    missing = [k for k in REQUIRED_VARS if not spec.get(k)]
    if missing:
        raise ValueError(f"制作确认单缺少字段: {missing}")
    slug = spec["SLUG"]
    if not re.fullmatch(r"[a-z][a-z0-9-]*", slug):
        raise ValueError(f"SLUG 须为小写字母+连字符: {slug}")
    out_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("references/strategies", "scripts", "tests", "examples",
                "expert/.codebuddy-plugin", "expert/agents", "expert/avatars", ".github/workflows"):
        (out_dir / sub).mkdir(parents=True, exist_ok=True)

    written: list[str] = []

    def emit(rel: str, content: str) -> None:
        p = out_dir / rel
        p.write_text(content, encoding="utf-8")
        written.append(rel)

    mapping = {
        "skill-md.template.md": "SKILL.md",
        "agent-md.template.md": f"expert/agents/{slug}.md",
        "plugin-json.template.json": "expert/.codebuddy-plugin/plugin.json",
        "ci.yml.template": ".github/workflows/ci.yml",
        "LICENSE.template": "LICENSE",
    }
    for tmpl_name, target in mapping.items():
        emit(target, render((TEMPLATES / tmpl_name).read_text(encoding="utf-8"), spec))
    # G2 验证包模板保留变量，供抽样预览阶段填写，不在骨架生成时渲染
    emit("examples/expected-run-preview.md", (TEMPLATES / "expected-run-preview.md").read_text(encoding="utf-8"))

    plugin = json.loads((out_dir / "expert/.codebuddy-plugin/plugin.json").read_text(encoding="utf-8"))
    errs = check_plugin_constraints(plugin)
    if errs:
        raise ValueError("专家包规范校验失败:\n- " + "\n- ".join(errs))

    s = {**spec, "project_name": f"{spec['ZH_NAME']} · {spec['PROFESSION_ZH']}",
         "date": spec.get("DATE", spec["YEAR"])}
    emit("NOTICE", render(NOTICE_TMPL, s))
    emit("DISCLAIMER.md", render(DISCLAIMER_TMPL, s))
    emit("CONTRIBUTING.md", render(CONTRIBUTING_TMPL, s))
    emit("SECURITY.md", render(SECURITY_TMPL, s))
    emit("README.md", render(README_TMPL, s))
    emit("CITATION.cff", render(CITATION_TMPL, s))
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="从制作确认单生成目标项目骨架")
    parser.add_argument("spec", help="制作确认单 JSON 路径")
    parser.add_argument("--out", required=True, help="目标项目目录")
    args = parser.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    files = init_project(spec, Path(args.out))
    print(f"已生成 {len(files)} 个文件到 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""通用模型卡读写与字段校验（Python 标准库，零第三方依赖）。

每张模型卡为 references/strategies/NN-名称.md，字段可通过 required 参数自定义。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

REQUIRED_FIELDS = (
    "编号", "名称", "所属章节", "原文", "白话释义", "核心模型",
    "适用场景", "不适用场景", "风险提醒", "关联条目",
)
FIELD_RE = re.compile(r"^-\s*\*\*(.+?)\*\*[：:]\s*(.*)$", re.MULTILINE)
PLACEHOLDER_RE = re.compile(
    r"\u3014|T" + "ODO|\u5f85\u586b|" + "YOUR" + "_|<" + "your-" + "username>|[A-Za-z]:\\\\"
)


def parse_card(path: Path, required: tuple[str, ...] = REQUIRED_FIELDS) -> dict:
    """解析单张模型卡为字段字典；缺失字段值为空字符串。"""
    text = path.read_text(encoding="utf-8")
    data = {field: "" for field in required}
    for key, value in FIELD_RE.findall(text):
        if key in data:
            data[key] = value.strip()
    data["_file"] = path.name
    data["_text"] = text
    return data


def load_cards(strategies_dir: Path, required: tuple[str, ...] = REQUIRED_FIELDS) -> list[dict]:
    """加载目录下全部 NN-*.md 模型卡，按编号排序。"""
    paths = sorted(strategies_dir.glob("[0-9][0-9]-*.md"))
    return [parse_card(p, required) for p in paths]


def validate_cards(
    strategies_dir: Path,
    required: tuple[str, ...] = REQUIRED_FIELDS,
    expected_count: int | None = None,
) -> dict:
    """校验卡片完整性与编号连续性，返回可机读结果。"""
    cards = load_cards(strategies_dir, required)
    id_field = "编号" if "编号" in required else required[0]
    errors: list[str] = []
    numbers: list[int] = []
    seen: set[int] = set()
    for card in cards:
        name = card["_file"]
        try:
            num = int(card[id_field])
        except ValueError:
            errors.append(f"{name}: {id_field} 不是整数")
            continue
        numbers.append(num)
        if num in seen:
            errors.append(f"{name}: 编号 {num} 重复")
        seen.add(num)
        for field in required:
            if not card[field]:
                errors.append(f"{name}: 缺少字段 {field}")
        if PLACEHOLDER_RE.search(card["_text"]):
            errors.append(f"{name}: 含占位符或本机路径")
    if expected_count is not None:
        missing = sorted(set(range(1, expected_count + 1)) - seen)
        extra = sorted(seen - set(range(1, expected_count + 1)))
        if missing:
            errors.append("缺失编号: " + ",".join(map(str, missing)))
        if extra:
            errors.append("越界编号: " + ",".join(map(str, extra)))
    elif numbers and numbers != list(range(1, len(numbers) + 1)):
        errors.append("编号不连续或未从 1 开始")
    return {
        "count": len(cards),
        "valid": not errors,
        "errors": errors,
        "numbers": numbers,
    }


def dump_json(obj: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

---
name: zhengji
description: "蒸籍 · 技能制作：上传一本书并说清想达到的目的与使用情境，即可蒸馏为结构化模型卡库，生成可发布的 WorkBuddy 专家包与可上传 GitHub 的 Skill。触发词：蒸籍、把这本书做成专家、书籍蒸馏、制作 skill、制作 WorkBuddy 专家、上传 GitHub 技能。"
---

> © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>

# 蒸籍 · 技能制作

你负责把「一本书」变成「一个能解决真实问题的 WorkBuddy 专家 + 可上传 GitHub 的 Skill」。用户不需要懂 OCR、提示词、插件规范或许可条款，只要给书、说目的、说场景。

## 极简输入卡（用户只需给三样）

| 输入 | 说明 |
|---|---|
| ① 书籍 | PDF / EPUB / TXT / 图文扫描件 |
| ② 目的 | 一句话：「我想让用户 ____」 |
| ③ 场景 | 一句话：「用户会在 ____ 情境下用对话解决问题」 |

收到后**直接按 `references/onboarding-prompt.md` 执行自动推导**，只在信息影响策略时追问 1–2 个关键问题（最多 3 轮），其余一律给默认值并标【AI建议】，严禁把用户拖进配置问卷。

## 核心原则（铁律）

1. **先验证，再开发**：设计出来之后、全量蒸馏之前，必须先出《预期使用验证包》（G2），让用户看到未来用起来的真实样例并确认，才投入全量制作。详见 `references/expected-validation.md`。
2. **竞品有据、统一确认**：G1 必须产出《同类竞品分析》（3–5 个竞品、6 维对照、结论逐条挂依据、差异化取舍），与设计一起写入《制作确认单》请使用者一次确认；无依据不下断言。详见 `references/competitive-analysis.md`。
3. **无出处不蒸馏**：每条模型卡必须标注原书章节/页码或篇名；原文逐字引用，不得改写后加引号；自研释义与原文分离。
4. **版权红线前置**：体检版权页/页脚声明，判断能否公开与公开范围；**绝不上传原书扫描件、OCR 全文或现代译读**，只公开自研模型卡、SOP、模板与脚本。详见 `references/compliance.md`。
5. **双入口共用一套资产**：根目录 `SKILL.md`（可上传技能）+ `expert/`（Agent 型专家包），一套知识资产两处使用。
6. **逐文件署名 + 不假通过**：产出每个文件都带署名与许可行；实测记录如实区分「作者自测」与「外部用户试用」，未采集就写「待采集」。

## 工作流程（G1 → G5）

| 闸门 | 动作 | 产出 | 用户确认 |
|---|---|---|---|
| G1 | 输入卡 → 自动推导 + 同类竞品分析 → 制作确认单 | 名称、定位、触发词、分类、许可、署名、公开范围、蒸馏范围 + **竞品结论与依据、差异化取舍** | 是（设计与竞品结论统一确认） |
| G2 | 抽样 5–10 条核心模型 → 生成《预期使用验证包》 | 抽样卡 + 3–5 个预期对话实例 + 1 个边界反例 + 四维评分方案 | 是（三选一） |
| G3 | 版权体检 → 文本获取（直提/OCR）→ 全量结构化蒸馏 | N 张模型卡 + 场景速查索引 + SOP + 五段式输出模板 | 否 |
| G4 | 生成双入口骨架、法务文档、真样本实测、署名加固、测试 | 可上传 zip + 实测记录 + 10+ 项全绿测试 | 否 |
| G5 | GitHub 建仓推送、Release、CI 核对；WorkBuddy 专家注册重载 | 公开仓库 + 我的专家 | 是 |

## 参考文档索引

| 文档 | 用途 |
|---|---|
| `references/onboarding-prompt.md` | 初次使用增强提示词（核心） |
| `references/intake-checklist.md` | 输入卡、自动推导映射表、制作确认单模板 |
| `references/competitive-analysis.md` | G1 同类竞品分析规范（范围、依据、结论与取舍） |
| `templates/competitive-analysis.md` | 竞品对照表 / 结论与依据 / 差异化取舍模板 |
| `references/expected-validation.md` | G2 预期使用验证包规范与评分标准 |
| `references/ocr-playbook.md` | 扫描件 OCR 实战手册（含反色、镜像、逐页校对） |
| `references/card-schema.md` | 模型卡字段规范 |
| `references/sop-template.md` / `references/report-template.md` | 对话 SOP 与输出模板生成规范 |
| `references/compliance.md` | 版权体检、公开范围、许可与署名规则 |
| `references/publish-playbook.md` | GitHub + WorkBuddy 双入口发布全流程与避坑清单 |
| `references/cases/pojing.md` | 《破境》完整案例与回归基线 |

## 可选脚本增强

`scripts/` 为纯 Python 标准库工具（项目骨架生成、卡片校验、关键词粗筛、反馈统计、zip 打包自检），`ocr_extract.py` 为可选 OCR 增强（需本地 PyMuPDF / Pillow / RapidOCR）。**核心蒸馏与发布能力不依赖脚本**：无脚本执行能力时，按上述参考文档与提示词直接工作。

> © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>

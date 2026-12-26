# 蒸籍 · 技能制作（Zhengji Skill Forge）

> 上传一本书 + 说清想达到的目的与使用情境 → 自动蒸馏为结构化模型卡库，生成可发布的 WorkBuddy 专家包与可上传 GitHub 的 Skill。

「蒸籍」把《破境》从《孙子兵法》72 篇扫描件到验证版的全流程抽象为可复用流水线，并固化两道闸门：**G1 同类竞品分析（结论 + 依据 + 差异化取舍，与设计统一确认）**与**G2 开发前验证**（先看《预期使用验证包》，确认效果后再全量制作）。

## 极简用法

只需给三样东西：

```text
① 上传书籍（PDF / EPUB / TXT / 图文扫描件）
② 一句目的：我想让用户用这本书 ________
③ 一句场景：用户会在 ________ 情境下，通过对话 ________
```

技能自动推导名称、定位、模型卡结构、对话 SOP、输出模板、许可与署名，并产出**同类竞品分析结论与依据、差异化取舍**，一并写入《制作确认单》供你统一确认；确认后先抽样 5–10 条核心模型产出《预期使用验证包》，你确认「按此开发」后才进行全量蒸馏与双入口制作。

## 两种安装方式

| 方式 | 操作 |
|---|---|
| **WorkBuddy 专家模式**（推荐） | 注册 `expert/` 到 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/zhengji`，在【专家中心 → 我的专家】使用 |
| **WorkBuddy 技能** | 打包顶层直接含 `SKILL.md` 的 zip →「添加技能 → 上传技能」→ 新开会话 |

触发词：`蒸籍`、`把这本书做成专家`、`书籍蒸馏`、`制作 skill`、`制作 WorkBuddy 专家`、`上传 GitHub 技能`。

## 目录结构

```
zhengji/
├── SKILL.md                       # 蒸籍入口：极简输入卡 + G1→G5 流程
├── README.md  CITATION.cff
├── LICENSE  NOTICE  DISCLAIMER.md  CONTRIBUTING.md  SECURITY.md
├── references/
│   ├── onboarding-prompt.md       # 初次使用增强提示词（核心）
│   ├── intake-checklist.md        # 输入卡 + 自动推导映射 + 制作确认单模板
│   ├── competitive-analysis.md    # G1 同类竞品分析规范（依据标准与结论格式）
│   ├── expected-validation.md     # G2 预期使用验证包规范
│   ├── ocr-playbook.md            # 扫描件 OCR 实战手册
│   ├── card-schema.md             # 模型卡字段规范
│   ├── sop-template.md / report-template.md
│   ├── compliance.md              # 版权体检、公开范围、许可与署名
│   ├── publish-playbook.md        # GitHub + WorkBuddy 发布全流程与避坑清单
│   └── cases/pojing.md            # 《破境》案例与回归基线
├── templates/                     # 参数化双入口模板（SKILL / agent / plugin.json / CI / LICENSE / 验证包 / 竞品分析）
├── scripts/                       # init_project / ocr_extract / cardlib / validate_cards / match / feedback_stats / package_upload
├── tests/                         # 21 项单元测试 + 破境回归校验 + 署名与竞品分析校验
├── examples/                      # 制作确认单示例、反馈样例
└── expert/                        # 蒸籍自身的 WorkBuddy Agent 型专家包
```

## 本地校验

```bash
python -m unittest discover -s tests -v
python scripts/package_upload.py --check-only
python scripts/init_project.py examples/spec-pojing.json --out <临时目录>
```

## 收录案例：《破境》

`references/cases/pojing.md` 记录首个完整实证：71MB 扫描 PDF → 72 张模型卡 → 6 例脱敏真样本（5 例有效样本四维均分 4.75 / 4.8 / 5.0 / 5.0，出处全可核；外部用户试用**待采集**）→ GitHub `Yi-MaoAi/pojing` + WorkBuddy 专家。**不含源 PDF、OCR 全文与现代解读**。

## 许可与边界

Zhengji Community License v1.0（Source-Available）：源码公开、非商用免费、商用需书面授权（<lyxiaokou@126.com>）。详见 `LICENSE` 与 `NOTICE`。生成的目标项目须自行确认原书版权与授权状态，默认只公开自研模型卡与提示词，不上传原书及 OCR 全文。

> © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>

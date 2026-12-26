# GitHub + WorkBuddy 双入口发布全流程

> 全部命令与坑位均来自《破境》v0.1.0 → v0.1.1 的真实发布过程。

## 一、命名三处一致

`目录名 = SKILL.md frontmatter 的 name = expert/.codebuddy-plugin/plugin.json 的 name = GitHub 仓库名`（小写字母 + 连字符）。发布前用 `scripts/package_upload.py` 自检。

## 二、双入口结构

| 入口 | 载体 | 安装方式 |
|---|---|---|
| WorkBuddy 技能 | 仓库根目录 `SKILL.md`，打包顶层直接含 `SKILL.md` 的 zip | 「添加技能 → 上传技能」→ 新开会话 |
| WorkBuddy 专家 | `expert/` 下的 Agent 型专家包 | 复制到 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/<name>` → 校验 → 注册 |

## 三、专家包规范要点

- 元数据目录必须是 **`.codebuddy-plugin/plugin.json`**（`validate_expert.py` 只认该目录）；
- `displayDescription.zh` 中文 40–50 字；`tags` 固定 3 个；`quickPrompts` 固定 3 个；`defaultInitPrompt.zh` 须与 `quickPrompts[0].zh` 一致；
- `expertType: "agent"`、`agentName` 须有业务语义；`categoryId` 取 `01-*` 至 `12-*` 合法值；
- 头像 512×512 PNG < 500KB，放 `avatars/`；
- `agents/<name>.md` 的 frontmatter 含 `name`、`description`、`displayName`、`profession`。

## 四、注册与重载（关键坑）

```bash
E="$WORKBUDDY_CONFIG_DIR/plugins/marketplaces/my-experts/plugins/<name>"
S="<WorkBuddy>/resources/app.asar.unpacked/resources/plugins/workbuddy-builtin/skills/expert-manager/scripts"
python "$S/validate_expert.py" "$E"
python "$S/register_expert.py" "$E" --session-id "$CODEBUDDY_SESSION_ID"
```

- **必须带 `CODEBUDDY_SESSION_ID`**：否则专家目录缺 `.created-by-session` 标记，脚本会警告「may not appear in My Experts」，Expert Center 里就找不到专家；
- 客户端自动重载时会消费该标记并更新 `marketplace.json` 的 `version`；若用户仍看不到，重新执行注册并让用户重启客户端；
- 修改专家包后需同步复制到安装目录并重新注册（源目录改动不会自动生效）。

## 五、GitHub 发布步骤

```bash
git init -b main
git config user.name "<署名>" && git config user.email "<邮箱>"
git add -A && git commit -m "Initial release: <name> v0.1.0"
git tag -a v0.1.0 -m "<name> v0.1.0"
git remote add origin https://github.com/<owner>/<name>.git
git -c http.sslBackend=openssl push -u origin main
git -c http.sslBackend=openssl push origin v0.1.0
```

1. 用 GitHub API 创建 Public 空仓（`auto_init: false`），再推送；
2. 设置 About 描述、Topics、Release（含能力、实测状态、安装、许可与边界）；
3. 核对以 `git ls-remote` 与 API 为准，**不靠网页报错判断**；
4. CI 用 Python **3.11 / 3.13**（`ubuntu-latest` 无 Python 3.9 安装器，会失败）。

## 六、网络坑位（本机实测）

| 现象 | 处理 |
|---|---|
| `HTTPS_PROXY 127.0.0.1:*` 对 github.com 频繁 502 | `git -c http.sslBackend=openssl push`；必要时 `-c http.proxy= -c https.proxy=` 绕过；或 `env -u HTTPS_PROXY -u HTTP_PROXY` |
| `api.github.com` 经代理失败 | 用 `urllib.request.build_opener(urllib.request.ProxyHandler({}))` 直连，token 从 `git credential fill` 读取 |
| 推送成功但 tag 未上去 | 用 API `POST /repos/<owner>/<repo>/git/refs` 创建 `refs/tags/<tag>` 兜底 |

## 七、发布自检清单

- [ ] `python -m unittest discover -s tests -v` 全绿
- [ ] `python scripts/validate_cards.py` 通过（若有模型卡）
- [ ] `python scripts/package_upload.py` 通过：无占位符、无本机路径、无源书/OCR 文件、zip 顶层含 `SKILL.md`
- [ ] 逐文件署名与许可行齐全
- [ ] `validate_expert.py` + `register_expert.py --session-id` 通过
- [ ] `verify_repo.py <owner>/<name> --tag <tag>` 全绿，CI success

> © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>

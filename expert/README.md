# 蒸籍 · 技能制作专家包

WorkBuddy Agent 型专家包，与仓库根目录 `SKILL.md` 共用同一套知识资产。

## 安装

将本目录复制到：

```
%WORKBUDDY_CONFIG_DIR%/plugins/marketplaces/my-experts/plugins/zhengji
```

然后执行专家校验与注册（须带当前会话 ID，否则「我的专家」不可见）：

```bash
python "<WorkBuddy>/.../expert-manager/scripts/validate_expert.py" <expert-dir>
python "<WorkBuddy>/.../expert-manager/scripts/register_expert.py" <expert-dir> --session-id "$CODEBUDDY_SESSION_ID"
```

重启 WorkBuddy 或在【专家中心 → 我的专家】中查看「蒸籍 · 技能制作师」。

> © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>

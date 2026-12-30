# Skills

我實際在用的 AI 代理技能，這裡是正本。每個資料夾的 `SKILL.md` 是給代理讀的，`README.md` 是給人看的出處和修改紀錄。

## 各自在幹嘛

| 技能 | 用途 | 什麼時候用 |
|---|---|---|
| [design-principles](design-principles/) | 依專案的 `docs/PRINCIPLES.md` 替我做取捨，不必每次都問 | 設計、選型、比較方案、需求互相衝突 |
| [project-goals](project-goals/) | 依專案的 `docs/GOALS.md` 判斷方向對不對、算不算做完 | 訂範圍、排優先順序、回報進度 |
| [empirical-research](empirical-research/) | 先查證、做小型實測，再建議採用、放棄或再查 | 評估新工具、新需求、新想法 |

三個一起用：`empirical-research` 找證據，再對照另外兩個的原則和目標。

## 出處

| 技能 | 原文照搬 | 內文怎麼來的 |
|---|---|---|
| design-principles | 否 | 自寫，之後[改過](design-principles/README.md) |
| project-goals | 否 | 自寫，之後[改過](project-goals/README.md) |
| empirical-research | 否 | 自寫，之後[改過](empirical-research/README.md) |

目前沒有原文照搬的技能。內文都是 Claude 依我的需求用中文寫的，參考了這些來源：

- **[Poteto 的貼文](https://x.com/poteto/status/2137630422595231887)**：「只需要設計原則、專案目標、實證研究三個技能」的分法。貼文只有概念，沒有附技能原文。
- **[Poteto 的 pstack](https://github.com/cursor/plugins/tree/main/pstack)**：檢查與驗證的做法。
- **[Nazar 的過期規則測試](https://x.com/Nazik2053/status/2135318403292319947)**：規則標日期、超過 90 天先查證。
- **[frankchu91/elemental-agent-skills](https://github.com/frankchu91/elemental-agent-skills)**（MIT，Copyright (c) 2026 Haobing Chu）：兩個想法，用自己的話改寫。

## 安裝

把需要的技能資料夾放進代理的技能目錄，例如 `~/.claude/skills/`。

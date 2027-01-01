# Skills

我實際在用的 AI 代理技能，這裡是正本。每個資料夾的 `SKILL.md` 是給代理讀的，`README.md` 是給人看的出處和修改紀錄。

## 各自在幹嘛

| 技能 | 用途 | 什麼時候用 |
|---|---|---|
| [design-principles](design-principles/) | 依專案的 `docs/PRINCIPLES.md` 替我做取捨，不必每次都問 | 設計、選型、比較方案、需求互相衝突 |
| [project-goals](project-goals/) | 依專案的 `docs/GOALS.md` 判斷方向對不對、算不算做完 | 訂範圍、排優先順序、回報進度 |
| [empirical-research](empirical-research/) | 先查證，必要時才實測，再建議採用、放棄或再查 | 評估新工具、新需求、新想法 |
| [ketchup](ketchup/) | 用白話說明你上次發話後發生了什麼、哪些事在等你決定 | 自己輸入 `/ketchup` |
| [bro](bro/) | 把上一則回覆用白話、更短地重講一次 | 自己輸入 `/bro` |
| [correct](correct/) | 找出代理在這個專案一再犯的錯，改成犯不了 | 自己輸入 `/correct` |
| [create-verification-skill](create-verification-skill/) | 替專案做一個驗收技能：啟動程式、像使用者一樣操作、留下證據 | 自己輸入 `/create-verification-skill` |
| [move-project](move-project/) | 搬專案資料夾，連 Orca 登記、Claude 記憶和寫死的路徑一次換好 | 搬專案、改資料夾名稱、Orca 出現重複專案 |
| [frontend-workflow](frontend-workflow/) | 找設計方法、選技能，用 HTML 和 Orca 標註跟我討論後才動手 | 做網頁、App 畫面、改版 |

前三個一起用：`empirical-research` 找證據，再對照另外兩個的原則和目標。

## 出處

| 技能 | 原文照搬 | 內文怎麼來的 |
|---|---|---|
| design-principles | 否 | 自寫，之後[改過](design-principles/README.md) |
| project-goals | 否 | 自寫，之後[改過](project-goals/README.md) |
| empirical-research | 否 | 自寫，之後[改過](empirical-research/README.md) |
| move-project | 否 | [自寫](move-project/README.md) |
| frontend-workflow | 否 | [自寫](frontend-workflow/README.md) |
| bro | **是** | [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/bro)，一字未改 |
| correct | **是** | [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills/correct)，一字未改 |
| ketchup | 大部分 | pstack 原文，[改了 3 處](ketchup/README.md) |
| create-verification-skill | 大部分 | pstack 原文，[改了路徑和結尾](create-verification-skill/README.md) |

bro、correct、ketchup、create-verification-skill 來自 Poteto 的 pstack（MIT，Copyright (c) 2026 Lauren Tan），取自 2026-12-29 的 `af458a9`，各資料夾附有授權檔。2026-12-31 加入試用。

前三個的內文是 Claude 依我的需求用中文寫的，參考了這些來源：

- **[Poteto 的貼文](https://x.com/poteto/status/2137630422595231887)**：「只需要設計原則、專案目標、實證研究三個技能」的分法。貼文只有概念，沒有附技能原文。
- **[Poteto 的 pstack](https://github.com/cursor/plugins/tree/main/pstack)**：檢查與驗證的做法。
- **[Nazar 的過期規則測試](https://x.com/Nazik2053/status/2135318403292319947)**：規則標日期、超過 90 天先查證。
- **[frankchu91/elemental-agent-skills](https://github.com/frankchu91/elemental-agent-skills)**（MIT，Copyright (c) 2026 Haobing Chu）：兩個想法，用自己的話改寫。

## 安裝

把需要的技能資料夾放進代理的技能目錄，例如 `~/.claude/skills/`。

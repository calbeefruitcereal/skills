# frontend-workflow 的出處與修改

**用途**：做前端時，讓代理找到圖書館的設計方法、挑合適的技能，並用 Orca 標註跟我討論。

**原文照搬**：否，自寫。taste-skill 和 Impeccable 直接安裝原版，其他外部技能只放網址，用到才讀最新版。

## 2027-01-01 初版

| 做法 | 依據 |
|---|---|
| 草圖後直接做原型，設計稿只用來選方向 | [Dust 的實例](https://uxdesign.cc/field-study-prototypes-over-mockups-8581f20102ff) |
| 先定設計數值、給參考圖和真實內容 | [OpenAI](https://developers.openai.com/blog/designing-delightful-frontends-with-gpt-5-4) |
| 用 HTML 加 Orca 標註討論，要親手搬版面或多人討論才用 Figma | 我決定的。起初指定 Figma，比較後改掉：HTML 不必轉檔，標註直接指到元素（[Orca 說明](https://www.onorca.dev/docs/browser/design-mode)） |
| 試作不反覆審查，截圖不開我的 Chrome | 我在 dashboard 草稿的對話裡說的 |
| 三個停點、一次 3 個方向、最多 4 題 | Claude 的建議，暫定 |
| 用 Figma 時先當免費版做 | [Figma 的方案限制](https://developers.figma.com/docs/figma-mcp-server/plans-access-and-permissions) |
| 直接裝 taste-skill 和 Impeccable，自寫的只留我的習慣和兩者分工 | 我決定的：先用別人的，不自己重寫 |
| taste-skill 裝官方精簡版 2.6.0；兩個都不掛 hook；關閉 Impeccable 的匿名回傳 | Claude 的選擇。完整版 120 MB，結束 hook 會反覆退回草稿；Impeccable 的 hook 每次改檔都跑，而且不經同意 |
| 指定無視窗瀏覽器 | 兩個預設都會啟動我的 Chrome |

## 更新外部技能

- **Impeccable**：`npx impeccable update`。安裝時會在各瀏覽器的 `NativeMessagingHosts/` 登記 `style.impeccable.browser.json`，讓代理能透過擴充功能操作 Chrome。2027-01-01 已刪掉，重裝後可能再出現，要再刪。
- **taste-skill**：在 `~/dev/ext/taste-skill` 執行 `git pull` 和 `node tools/pack.mjs`，把 `.taste-skill/` 裡的設計 ZIP 解壓縮，換掉 `~/.agents/skills/design-taste-frontend`。

## 還沒驗證

- 兩個技能的檢查程式都在 dashboard 草稿上跑過一次，沒有報問題。還沒用它們做過一個完整頁面，不知道成品會不會比較好。
- 沒有拿真實專案跑過整套流程。
- Orca 標註和 Figma 都還沒實際走過一輪。
- 官方網頁寫免費版每月 20 次，Figma 的 GitHub 說明寫 6 次，以實際為準。

---
name: move-project
description: 把本機專案資料夾搬到新位置或改名，並一次處理好 Orca 登記、Claude 記憶與對話、常駐服務和寫死的路徑。使用者要搬專案、改專案資料夾名稱，或搬完後 Orca 出現重複專案、把專案標成「非 Orca 工作樹」時使用。搬專案裡的個別檔案不用。
---

# 搬專案

只搬資料夾不算搬完。Orca、Claude 和常駐服務都記著舊路徑，要一起換。

以下用 `$OLD`、`$NEW` 代表新舊絕對路徑，結尾不加 `/`。

## 1. 搬之前

先查清楚，再把會動到的東西一次列給使用者：

- `$OLD` 是真的資料夾，不是捷徑；`$NEW` 還不存在。
- 專案規則（`AGENTS.md`、`CLAUDE.md`）沒有禁止搬動。有就停下來問。
- `git status` 和 `git worktree list`：未提交的修改會跟著搬，記下來供搬完核對。有其他工作樹時，搬完要修復連結。
- `orca project setups --json`：記下路徑是 `$OLD` 的那筆 `id`，這是**舊登記**。
- 誰在用 `$OLD`：
  - 執行中的程式：`lsof -d cwd 2>/dev/null | grep -F "$OLD"`
  - launchd、shell 設定、其他專案和設定 repo：用 `grep -rIlF "$OLD"`，只列檔名。`~/` 和 `$HOME/` 開頭的寫法也要各搜一次。跳過 `.env*`、金鑰和憑證檔。
  - 指向舊位置的捷徑：`find <目錄> -type l -lname "$OLD*"`

目前的對話就在 `$OLD` 裡也可以搬，第 4 步會處理。

## 2. 搬

1. 停掉從 `$OLD` 執行的常駐服務。
2. `mv "$OLD" "$NEW"`
3. 有其他工作樹時，在 `$NEW` 執行 `git worktree repair`。

還有對話或終端機在 `$OLD` 執行時，暫時留捷徑：`ln -s "$NEW" "$OLD"`。第 4 步會自動刪掉它。

## 3. 改路徑

- 改第 1 步找到的每個檔案和捷徑。歷史紀錄（日誌、舊報告）不改。
- 虛擬環境、編譯產物會寫死路徑，重新產生，不要手改。
- 重啟第 2 步停掉的服務。

## 4. 換掉 Orca 和 Claude 記的位置

目標是像沒搬過：專案 ID 不變，舊對話、分頁、還原點都留在原專案。Orca 沒有改路徑的功能，所以用 `scripts/relocate-orca.py` 在 Orca 關閉時改它的資料庫。

**不要做這些事**，做了對話會和專案斷開：
- `orca repo add --path "$NEW"`：會多一個同名專案。
- `orca project setup-delete`，或在介面移除舊專案：分頁會消失，對話會沒有所屬專案。
- `orca worktree rm`：會刪除檔案。

步驟：

1. 試跑，只動副本：`python3 <本技能資料夾>/scripts/relocate-orca.py "$OLD" "$NEW"`。沒成功就停下來回報，不要手改資料庫。
2. 其他步驟都做完後，把正式指令交給使用者，在 macOS 的「終端機」App 執行，不能在 Orca 裡跑：
   `python3 <本技能資料夾>/scripts/relocate-orca.py "$OLD" "$NEW" --apply`

   先告訴使用者：Orca 會關閉再重開，進行中的對話會中斷。

正式指令會備份到 `~/orca-backup-<時間>/`、改兩個資料庫、複製 Claude 的對話、記憶和專案設定、刪掉舊捷徑，再重開 Orca。新位置若已被另外登記，會併成一個。舊登記若已被移除，對話會接到新專案，但原本開著的分頁要從對話紀錄重開。

## 5. 檢查一次

交出指令前：
- `git -C "$NEW" status` 和搬之前相同（只多出改路徑的部分）。
- 重搜一次 `$OLD`，只剩歷史紀錄和暫留的捷徑。
- 停過的服務已從新位置執行。

Orca 重開後：
- `orca repo list --json` 只有 `$NEW` 一筆，沒有 `$OLD`。
- 請使用者打開一個舊對話，送一句話，確認能接續。

都過了才能說搬完。

## 補救：已經搬完才發現重複或對話不見

直接做第 4、5 步。

## 還原

完全關閉 Orca，把備份的 `profile-state.db` 放回 `~/Library/Application Support/orca/profiles/local-default/`，`agent-session-domain.db` 放回 `~/Library/Application Support/orca/`，並刪掉這兩個檔案旁邊同名的 `-wal`、`-shm`。備份之後的對話會不見，所以先問使用者。

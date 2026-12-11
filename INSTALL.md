# 從 repo 安裝到 Codex

查核日期：2026-12-11。這份說明的安裝來源採 GitHub，安裝工具採 Codex 內建 `skill-installer`，不需要先學會終端機指令。

## repo 是什麼

repo 是 repository 的簡稱。GitHub 上的 repo 可以理解為有版本紀錄的雲端專案資料夾：你把 Skill 放進去，學員從同一個來源安裝，日後也能管理修改紀錄。[GitHub 說明](https://docs.github.com/en/repositories/creating-and-managing-repositories/about-repositories)

本教材 repo：[hoombossjay/product-video-script](https://github.com/hoombossjay/product-video-script)。課堂版固定為 `v1.0.0`，Skill 位於 `skills/product-video-script/`。

## 講師：repo 與版本的關係

1. `hoombossjay` 是 repo 擁有者，`product-video-script` 是 repo 名稱。
2. 本 repo 為 Public，學員下載教材不需個別取得 GitHub 權限；Codex 本身仍須登入。
3. `main` 是持續維護的分支；`v1.0.0` 是本次課堂版，安裝教學使用固定版本。
4. 要確認教材是否齊全，可在 GitHub 點進 `skills/product-video-script/SKILL.md`，檢查旁邊的 `references`、`assets`、`agents`。
5. repo 頁面用來閱讀說明；交給安裝器的是下面的 Skill 資料夾網址：

```text
https://github.com/hoombossjay/product-video-script/tree/v1.0.0/skills/product-video-script
```

將來新增版本時，更新版本號、建立新標籤並重新測試，再發新安裝文字。不要移動已發給學員的 `v1.0.0` 標籤。

GitHub 建立 repo 的介面步驟可參考 [官方入門](https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories)。若你選的介面提供「上傳檔案」，可直接使用該功能；不用先學 git 指令。

## 學員：在 Codex 貼一段話安裝

課前先確認可以登入 Codex、連線，並選一個可以保存作業的工作資料夾。把下面整段貼進 Codex 對話；這段是給 Codex 的文字，不是貼到 PowerShell 的命令。

```text
請使用 skill-installer，從這個 GitHub 資料夾安裝 product-video-script：
https://github.com/hoombossjay/product-video-script/tree/v1.0.0/skills/product-video-script

完成後請回報實際安裝位置，確認 SKILL.md、agents、assets 和 references 都已安裝。
若已存在同名 Skill，先告訴我版本與位置，不要直接覆蓋。
```

若使用 Codex CLI／IDE，也可以用 `$skill-installer` 明確呼叫安裝器。桌面介面可以直接說出安裝器名稱，或從技能選單選取。安裝器支援從其他 GitHub repo 下載 Skill，官方現行說明可見 [Build skills](https://learn.chatgpt.com/docs/build-skills)。

安裝器依 Codex 版本選擇實際位置，請以回報為準，不要讓學員猜目錄。安裝過程若遇到權限確認，應先看清楚來源與要安裝的內容再處理，不需分享密碼或金鑰給講師。

## 安裝成功怎麼確認

安裝完成後，在下一則訊息輸入：

```text
請讀取 product-video-script 的 SKILL.md，回報版本，以及有哪些內建範例。先不要開始寫稿。
```

本版應能找到 `1.0.0`、推車範例與不同商品賽道示例。如果找不到，先請 Codex 確認安裝位置與檔案；若仍未出現在技能選單，重新開啟 Codex 再試。不要把「下載成功」當成已經可使用。

確認後開始：

```text
請使用 product-video-script，先用課堂推車範例帶我做，一次問一題，最後保存完整腳本與拍攝表。
```

第一次使用應進入推車教學情境；不應先要求串接影音 API、付費配音或雲端資料庫。

## 課堂版本、更新與備援

- 課前請學員實際執行安裝、讀取版本及一次完整寫稿。講師的下載與載入測試不能取代每台學員電腦的登入、網路與權限確認。
- 課堂使用 `v1.0.0` 標籤，讓學員取得同一版本。講師維護新稿時先修改 `main`，驗收後再發下一個版本。
- 修改 GitHub 檔案不代表已安裝的副本會自動更新。更新前比對版本，確認來源，再用安裝器支援的方式更新；不要直接覆蓋學員自行修改的內容。
- 私有 repo 讀不到時，先確認登入帳號與授權；不必為了排除錯誤而改成公開。
- 網路不通時，講師可提供已下載的完整 Skill 資料夾。請 Codex 讀取該資料夾的 `SKILL.md` 並按流程協助，或在允許的本機位置完成安裝；說清楚這次用的是本機備援。
- 安裝同一個 Skill 於多個位置可能造成重複。先檢查既有副本，不要反覆安裝來試運氣。

官方目前把直接 Skill 安裝定位為本機使用方式，較完整的長期分發可再包裝成 plugin。這次先依課堂需求提供單一 Skill 的 repo 安裝流程，不需要為完成腳本練習增加外部服務。

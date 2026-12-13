# 從repo安裝到Codex

repo是有版本紀錄的雲端專案資料夾。本教材：[hoombossjay/product-video-script](https://github.com/hoombossjay/product-video-script)。課堂固定版本v1.2.1，舊v1.0.0保留不移動。

## 現場設定，限時5分鐘
1. 登入Codex，選可保存作業的工作資料夾。
2. 將下列整段貼進Codex對話，不是終端機：

```text
請使用 skill-installer，從以下 GitHub 資料夾安裝 product-video-script：
https://github.com/hoombossjay/product-video-script/tree/v1.2.1/skills/product-video-script

安裝後請確認版本為 1.2.1，且 SKILL.md、agents、assets、references 都完整。
請回報實際安裝位置。若已有同名 Skill，先告訴我位置與版本，不要直接覆蓋。
```

3. 下一則訊息：「請讀取product-video-script的SKILL.md，回報版本和支援模式，先不要寫稿。」應看到1.2.1、一般單支與課堂三腳本。
4. 找不到時確認安裝位置；若仍未載入，重新開啟Codex。下載成功不等於技能已載入。
5. 到16:05切換[免安裝指令](FALLBACK.md)，不再拖延寫稿。帳號卡關與同學共用可用裝置，各自保存成品。

## 已裝舊版
更新repo不會自動更新本機。先查版本與位置，不直接覆蓋自行修改的Skill。課堂先用免安裝指令；課後要升級時，先將原資料夾備份到技能掃描範圍外，再安裝新版並驗證。不要同時在多個掃描位置安裝同名副本。

## 管理者測試用命令
使用Codex內建skill-installer的scripts/install-skill-from-github.py，指定：
```text
--repo hoombossjay/product-video-script --ref v1.2.1 --path skills/product-video-script --dest <全新測試目錄> --method download
```
實際安裝目錄以安裝器回報為準。本機Skill不需另外安裝專家技能或串接影音API。每台學員電腦仍須能登入、連線與存檔。

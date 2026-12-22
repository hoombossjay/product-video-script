# 從repo安裝到Codex

repo是有版本紀錄的雲端專案資料夾。本教材：[hoombossjay/product-video-script](https://github.com/hoombossjay/product-video-script)。課堂固定版本v2.1.0，舊v1.0.0保留不移動。

## 現場設定，限時5分鐘
1. 登入Codex，選可保存作業的工作資料夾。
2. 在 [學員入口](START-HERE.md) 複製安裝指令，貼進 Codex 對話框一次。需要授權時先確認來源與安裝位置。
3. 預期顯示 2.1.0 的商品選單。若只有安裝回報，在新訊息輸入 `$product-video-script`。仍未載入就重開 Codex 再試。
4. 到 16:05 改用 [免安裝版](FALLBACK.md)。帳號卡關可與同學共用裝置，各自另存作業。無網路用預先下載的 [離線工作表](skills/product-video-script/assets/three-scenario-worksheet.md)。

## 已裝舊版
更新repo不會自動更新本機。先查版本與位置，不直接覆蓋自行修改的Skill。課堂先用免安裝指令；課後要升級時，先將原資料夾備份到技能掃描範圍外，再安裝新版並驗證。不要同時在多個掃描位置安裝同名副本。

## 管理者測試用命令
使用Codex內建skill-installer的scripts/install-skill-from-github.py，指定：
```text
--repo hoombossjay/product-video-script --ref v2.1.0 --path skills/product-video-script --dest <全新測試目錄> --method download
```
實際安裝目錄以安裝器回報為準。本機Skill不需另外安裝專家技能或串接影音API。每台學員電腦仍須能登入、連線與存檔。

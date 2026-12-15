# 商品腳本（學員版）

> **12/23 學員請從這裡開始：[學員入口：安裝指令、講義、資料庫截圖、課後快剪下載](START-HERE.md)**
>
> 課堂先做三份腳本；商品快剪 v0.1 是課後體驗，現場不帶操作。

版本 **1.2.1**。使用Codex，從商品資料完成口播、逐段拍攝表與準備清單。支援一般單支模式，以及同一商品三個不同生活情境的課堂三腳本模式。

## 貼進Codex安裝
```text
請使用 skill-installer，從以下 GitHub 資料夾安裝 product-video-script：
https://github.com/hoombossjay/product-video-script/tree/v1.2.1/skills/product-video-script

安裝後請確認版本為 1.2.1，且 SKILL.md、agents、assets、references 都完整。
請回報實際安裝位置。若已有同名 Skill，先告訴我位置與版本，不要直接覆蓋。
```
安裝完成後在下一則訊息使用；如果尚未載入，重新開啟Codex。完整說明見 [INSTALL.md](INSTALL.md)。

## 新版增加什麼
補齊10個電商品類的三情境候選，依買家的使用、選購或保養問題選題；用途單一時也不發明新功能。

[不同商品如何發展三份腳本](skills/product-video-script/references/category-examples.md)

先依資料選問題解決、故事或選購比較寫法；每份稿附逐句續看與購買理由檢查，發現問題先修稿。保留單支模式與課堂三腳本模式，不放專家人名。片長依口播與動作估算，不固定每句幾秒。

[查看寫法與兩道檢查](skills/product-video-script/references/script-review.md)

## 12/23課堂入口
- [學員講義與操作指令](WORKSHOP.md)
- [免安裝備用指令](FALLBACK.md)
- [三份推車完整腳本與拍攝表](skills/product-video-script/references/cart-example.md)
- [離線三情境工作表](skills/product-video-script/assets/three-scenario-worksheet.md)

## 直接演練三份
```text
請使用 product-video-script，進入課堂三腳本模式。
使用內建推車教學範例，廚房晚餐備料、梳妝區早上出門、工作桌週末手作三情境已確認，請直接全部展開。
每份約30秒、四個鏡頭、不露臉，交付完整口播、拍攝表與商品頁承接方式，保存到工作區outputs。
```
一般只想做一支時，說「請使用product-video-script，幫我做一支商品短影音」，仍會先提出候選再選一個。自己的商品請貼用途、規格與可拍素材，不套用教學假設。

## 範圍
推車是教學假設，無真實尺寸、承重、材質、價格或效果。套件不拍攝、配音、剪輯、發布，不保證流量與成交。沒有其他API或影音工具的必要依賴。學員成品另存自己的工作區，不要上傳教材repo。

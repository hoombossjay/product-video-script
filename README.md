# 商品腳本（學員版）

給尚未拍過商品短影音的學員使用。透過 Codex 對話，從商品資料出發，選出一個內容方向，完成口播腳本、逐段拍攝表與拍攝準備清單。

- 技術識別名稱：`product-video-script`
- 版本：`1.0.0`
- 內建推車教學範例，也能使用自己的商品。
- 包含家居、服飾、美妝、食品、3C、寵物、親子、清潔與文具的內容方向示例。
- 套件提供寫稿指引與範例；影片拍攝、配音、剪輯及發布另行完成。
- 不需要額外串接 API、付費影音工具或資料庫才能完成本次寫稿練習。Codex 本身的帳號、方案與使用額度依各人情況。

## 貼進 Codex 安裝

```text
請使用 skill-installer，從以下 GitHub 資料夾安裝 product-video-script：
https://github.com/hoombossjay/product-video-script/tree/v1.0.0/skills/product-video-script

安裝後請確認 SKILL.md、agents、assets、references 都完整，回報實際安裝位置與版本。
若已存在同名 Skill，先回報版本與位置，不要直接覆蓋。
```

這段文字貼進 Codex 對話即可。安裝完成後，在下一則訊息開始使用；如果技能仍未顯示，重新開啟 Codex。完整步驟見 [安裝教學](INSTALL.md)。

## 開始使用

安裝完成後，在 Codex 貼上：

```text
請使用 product-video-script。我還沒拍過商品短影音，先用課堂推車範例帶我做，一次問一題，最後請給我完整口播稿、逐段拍攝表與拍攝準備清單，並保存成檔案。
```

如果想用自己的商品：

```text
請使用 product-video-script，幫我做第一支商品短影音。
我的商品是：〔填商品〕
已知資料：〔貼規格或說明〕
我手上有：〔實品、照片或影片〕
請先補問必要資訊，再讓我選一個方向，最後完成腳本與拍攝表。
```

一般自然語句也可觸發；明確指定名稱有助於確認使用的是這份 Skill。Codex CLI／IDE 可使用 `$product-video-script`，桌面介面也可透過 Skills 選單選取，依目前版本顯示為準。[官方說明](https://learn.chatgpt.com/docs/build-skills)

## 安裝與課堂準備

- 第一次從 repo 安裝：看 [安裝教學](INSTALL.md)。課堂使用固定版本 `v1.0.0`。
- 講師的課前準備與 30 分鐘實作安排：看 [課堂操作說明](WORKSHOP.md)。
- 提供自己的商品資料：可使用 [商品資料卡](skills/product-video-script/assets/product-intake.md)。
- 想先看最後長什麼樣子：看 [推車完整範例](skills/product-video-script/references/cart-example.md)。

推車範例是教學假設，沒有填入真實商品尺寸、承重、價格或效果。正式拍攝前請換成自己的商品資料。

## 套件結構

```text
README.md
INSTALL.md
WORKSHOP.md
skills/
  product-video-script/
    SKILL.md
    agents/openai.yaml
    assets/product-intake.md
    references/cart-example.md
    references/category-examples.md
    references/output-format.md
```

repo 中的 `skills/product-video-script/` 是安裝來源；只把檔案上傳 GitHub 並不會自動安裝。安裝後，Codex 才會依安裝器選定的位置載入。

學員產出的腳本另存於自己的工作區，不要上傳到教材 repo。只修改自己的商品資料與成品，不需要改 Skill 檔案。

"""Validate product-specific ideas and export a portable, offline 5 x 5 x 4 board."""
import argparse
import csv
import html
import json
import re
import unicodedata
from pathlib import Path

ANGLES = ("痛點", "對比", "場景", "教學", "FAQ")
FORMATS = ("真人口播", "第一人稱 POV", "商品實測", "生活情境短劇")
COLUMNS = ("編號", "商品", "買家需求", "切角", "呈現方式", "開場", "關鍵畫面", "拍前確認", "狀態", "優先試拍")


def clean(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("請補齊非空白文字欄位")
    return " ".join(value.split())


def key(value):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", value).casefold())


def register(seen, value, label):
    token = key(value)
    if not token or token in seen:
        raise ValueError(f"{label}空白或重複，請改寫：{value}")
    seen.add(token)


def build(data):
    product = clean(data["product"])
    needs = data["needs"]
    picks = data.get("picks", [])
    if not isinstance(needs, list) or len(needs) != 5:
        raise ValueError("需要五項買家需求")
    if (not isinstance(picks, list) or any(type(i) is not int or not 1 <= i <= 100 for i in picks)
            or len(set(picks)) != len(picks)):
        raise ValueError("優先試拍必須是不重複的 1 到 100 整數")
    names, hooks, shots = set(), set(), set()
    rows = []
    for need in needs:
        name = clean(need["name"])
        register(names, name, "需求")
        angles = need["angles"]
        if not isinstance(angles, dict) or set(angles) != set(ANGLES):
            raise ValueError(f"{name} 必須具備五個指定切角")
        for angle in ANGLES:
            block = angles[angle]
            check = clean(block["check"])
            variants = block["ideas"]
            if not isinstance(variants, dict) or set(variants) != set(FORMATS):
                raise ValueError(f"{name}／{angle} 缺少或多出呈現方式")
            for form in FORMATS:
                idea = variants[form]
                if not isinstance(idea, list) or len(idea) != 2:
                    raise ValueError("每筆請填 [開場, 關鍵畫面]")
                hook, shot = map(clean, idea)
                i = len(rows) + 1
                register(hooks, hook, f"第 {i} 筆開場")
                register(shots, shot, f"第 {i} 筆畫面")
                rows.append([f"T{i:03}", product, name, angle, form, hook, shot,
                             check, "候選・待拍", "是" if i in picks else ""])
    return rows


def cell(value):
    # Prevent pasted product text from being interpreted as a spreadsheet formula.
    return "'" + value if unicodedata.normalize("NFKC", value).startswith(("=", "+", "-", "@")) else value


def export(data, directory):
    rows = build(data)
    name = re.sub(r'[^\w\u4e00-\u9fff-]', '_', rows[0][1])[:52]
    directory.mkdir(parents=True, exist_ok=True)
    template = (Path(__file__).resolve().parents[1] / "assets" / "ideas.html").read_text(encoding="utf-8")
    body = []
    for row in rows:
        escaped = [html.escape(x, quote=True) for x in row]
        ident, _, need, angle, form, hook, shot, check, status, pick = escaped
        body.append(
            f'<article data-pick="{pick}"><header><b>{ident}</b><span>{need}</span>'
            f'<span>{angle}</span><span>{form}</span></header>'
            f'<h2>{hook}</h2><p>{shot}</p><footer>拍前確認　{check}</footer></article>')
    page = template.replace("@@PRODUCT@@", html.escape(rows[0][1])).replace("@@ROWS@@", "\n".join(body))
    for version in range(1, 10001):
        base = f"{name}-100個短影音選題-v{version:02}"
        table, board = (directory / (base + ext) for ext in (".csv", ".html"))
        if table.exists() or board.exists():
            continue
        with table.open("x", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(COLUMNS)
            w.writerows([cell(v) for v in row] for row in rows)
        with board.open("x", encoding="utf-8") as f:
            f.write(page)
        with table.open(encoding="utf-8-sig", newline="") as f:
            saved = list(csv.reader(f))
        if (saved != [list(COLUMNS)] + [[cell(x) for x in row] for row in rows]
                or board.read_text(encoding="utf-8").count("<article ") != 100):
            raise ValueError("輸出讀回不完整")
        return table, board
    raise ValueError("版本已滿，請改用新作業目錄")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        data = json.loads(args.source.read_text(encoding="utf-8-sig"))
        for path in export(data, args.out):
            print(path.resolve())
        print("100 筆候選選題，25 組切角，每組 4 種拍法，已讀回。")
    except (KeyError, TypeError, ValueError, OSError) as exc:
        parser.error(str(exc))

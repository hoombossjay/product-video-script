"""Student bridge. Codex writes per-project text and shot choices; this program only renders them."""
import argparse
import asyncio
import hashlib
import itertools
import json
import math
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import kit_env
import make_video

HOME = Path(__file__).resolve().parents[1]
HZ = 24000
FPS = 30
FRAME = HZ // FPS
DEMO = "皮革隨身鏡（教學）"
STYLE = dict(font_size=65, color="#FFFFFF", highlight_color="#FFDF77",
             outline_color="#251D19", outline_width=4, position_y=1260)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inside(root, relative):
    p = (root / relative).resolve()
    require(p != root and root in p.parents, f"請使用指定資料夾內的檔案：{relative}")
    return p


def save(path, data):
    with path.open("x", encoding="utf8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2, allow_nan=False)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def runner(cmd, **kwargs):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, **kwargs).stdout


def tools():
    env = {key: shutil.which(key) for key in ("ffmpeg", "ffprobe")}
    require(all(env.values()), "請先備妥完整的 FFmpeg 和 ffprobe，或使用舊快剪 runtime/env.json 中的工具目錄。")
    for flag, name in [("-filters", "subtitles"), ("-encoders", "libx264")]:
        require(name.encode() in runner([env["ffmpeg"], "-hide_banner", flag]),
                f"目前 FFmpeg 缺少 {name}，請使用完整版本。")
    return env


def init(product, demo):
    for name in ("影片", "照片", "文案", "配音", "工作單", "成品", "音樂", "_暫存"):
        inside(product, name).mkdir(exist_ok=True, parents=True)
    card = inside(product, "商品資料.md")
    if not card.exists():
        source = "references/mirror-facts.md" if demo else "assets/product-intake.md"
        card.write_bytes((HOME / source).read_bytes())
    if demo:
        sources = list((HOME / "assets/mirror").glob("*.mp4"))
        require(len(sources) == 4, "教學原片不齊，請重新確認安裝來源。")
        for src in sources:
            dest = inside(product, "影片/" + src.name)
            if dest.exists():
                require(digest(src) == digest(dest), f"已有不同內容的同名檔，已保留原檔：{dest}")
            else:
                with src.open("rb") as f, dest.open("xb") as g:
                    shutil.copyfileobj(f, g)
    print(product)
    # These are writing constraints, never a library of scripts.
    options = list(itertools.product(
        ["先問選購問題", "動作開場", "指出容易忽略的細節", "從生活時刻開場", "先看使用結果", "用客人的提問起頭"],
        ["像回覆熟客", "像教朋友使用", "像陪新手挑選", "像拍給趕時間的同事", "像店員實際示範", "像買家核對商品"],
        ["用一個特寫回答", "以操作順序呈現", "透過實際擺放說明", "從不同視角觀察", "保留一次完整動作", "結尾留一個核對方法"]))
    history = inside(product, "文案/創作提示.jsonl")
    used = {tuple(json.loads(line)["choices"]) for line in history.read_text(encoding="utf8").splitlines()} if history.exists() else set()
    choices = secrets.choice([v for v in options if v not in used] or options)
    ident = secrets.token_hex(5)
    with history.open("a", encoding="utf8") as stream:
        stream.write(json.dumps(dict(id=ident, choices=choices), ensure_ascii=False) + "\n")
    print("本輪創作提示（以本人回答優先）", ident, *choices)
    for f in sorted((product / "文案").glob("*.txt")):
        print("已有定稿", f.name)


def scan(product, env):
    count = 0
    for folder, extensions in [("影片", kit_env.VIDEO_EXT), ("照片", kit_env.PHOTO_EXT)]:
        for f in sorted((product / folder).iterdir()):
            if f.suffix.lower() not in extensions or not f.is_file():
                continue
            f = inside(product, f)
            count += 1
            if folder == "照片":
                print("照片", f)
                continue
            t = kit_env.probe_duration(env, f)
            require(t > 0, f"素材無法讀取：{f}")
            print("原片", f, round(t, 3), "秒")
            # At most 12 thumbnails per sheet. Cover long clips in multiple pages.
            step = max(.5, min(5, math.ceil(t / 12 * 2) / 2))
            for page in range(math.ceil(t / (12 * step))):
                start = 12 * page * step
                jpg = inside(product, f"_暫存/{digest_name(f)}-{page}.jpg")
                runner([env["ffmpeg"], "-v", "error", "-y", "-ss", str(start), "-i", str(f),
                        "-vf", f"fps=1/{step}:round=up,scale=160:-2,tile=6x2",
                        "-frames:v", "1", "-update", "1", str(jpg)])
                require(jpg.is_file(), "無法產生縮圖，請檢查影片")
                print("縮圖", jpg, "從", start, "秒起，每格", step, "秒")
    require(count, "還沒有素材，請提供有權使用的影片或照片。")


def digest_name(path):
    return hashlib.sha256(str(path).encode()).hexdigest()[:12]


async def win_voice(lines, tmp, choice):
    from winrt.windows.media.speechsynthesis import SpeechSynthesizer
    from winrt.windows.storage.streams import DataReader
    voices = sorted([v for v in SpeechSynthesizer.all_voices if v.language.startswith("zh-")],
                    key=lambda v: v.language != "zh-TW")
    if not lines:
        for v in voices:
            print(v.display_name, v.language)
        return
    voice = next((v for v in voices if not choice or v.display_name == choice), None)
    require(voice, "未找到對應的本機中文聲音。請選其他語音、自錄或純字幕。")
    synth = SpeechSynthesizer()
    try:
        synth.voice = voice
        for i, line in enumerate(lines):
            stream = await synth.synthesize_text_to_stream_async(line)
            reader = DataReader(stream.get_input_stream_at(0))
            try:
                buf = bytearray(await reader.load_async(stream.size))
                reader.read_bytes(buf)
                (tmp / f"{i}.wav").write_bytes(buf)
            finally:
                reader.close()
                stream.close()
        return voice.display_name
    finally:
        synth.close()


def speak(lines, tmp, choice):
    if sys.platform == "win32":
        return asyncio.run(win_voice(lines, tmp, choice))
    require(sys.platform == "darwin", "此系統請用自錄或純字幕。")
    options = runner(["/usr/bin/say", "-v", "?"]).decode().splitlines()
    chinese = [x for x in options if re.search(r"\bzh_(TW|CN|HK)\b", x)]
    if not lines:
        print("\n".join(chinese))
        return
    require(chinese, "找不到本機中文語音。")
    selected = choice or re.split(r"\s+zh_", next((x for x in chinese if "zh_TW" in x), chinese[0]))[0]
    for i, line in enumerate(lines):
        runner(["/usr/bin/say", "-v", selected, "-o", str(tmp / f"{i}.aiff")], input=line.encode())
    return selected


def prepare(a, product, env):
    require(a.approved, "請先確認審後文案與配音方式。")
    src = inside(product / "文案", a.script)
    require(src.suffix.lower() == ".txt", "請指定一份 UTF-8 定稿文字檔。")
    lines = [x.strip() for x in src.read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    require(1 <= len(lines) <= 120, "定稿需有 1 到 120 行。")
    for line in lines:
        require(0 < len(line.rstrip("，。；、,")) <= 15 and not re.search(r"[{}\\]", line),
                f"字幕太長或含控制符號，請重新斷行：{line}")
    fingerprint = hashlib.sha256(re.sub(r"[\W_]", "", "".join(lines)).encode()).hexdigest()
    for job in (product / "工作單").glob("*/timing.json"):
        previous = read(job)
        if previous["fingerprint"] == fingerprint and not a.retake:
            raise ValueError("本商品已用過這份口播，請換角度重寫；同稿重配可指定 --retake。")
    key = secrets.token_hex(5)
    job = inside(product, "工作單/" + key)
    job.mkdir()
    wav = inside(product, "配音/" + key + ".wav")
    args = [env["ffmpeg"], "-v", "error"]
    fmt = ["-ac", "1", "-ar", str(HZ), "-f", "s16le", "pipe:1"]
    audio = bytearray()
    end = 0
    timeline = []
    recording = None
    if a.record:
        recording = inside(product / "配音", a.record)
        audio.extend(runner(args + ["-i", str(recording)] + fmt))
        require(audio, "錄音無法解碼")
        cuts = [round(float(x) * FPS) for x in a.ends.split(",") if x.strip()]
        require(len(cuts) == len(lines)-1, "自錄需要每行的實際結束秒數，最後一行除外。")
        cuts.append(math.ceil(len(audio) / (FRAME*2)))
        choice = recording.name
    elif a.silent:
        choice = "純字幕"
    with tempfile.TemporaryDirectory(dir=product / "_暫存") as temp:
        tmp = Path(temp)
        if not recording and not a.silent:
            choice = speak(lines, tmp, a.voice)
        for i, line in enumerate(lines):
            start = end
            if recording:
                end = cuts[i]
            elif a.silent:
                end += math.ceil(max(2, .6 + .2*len(line)) * FPS)
            else:
                file = tmp / (str(i) + (".wav" if sys.platform == "win32" else ".aiff"))
                pcm = runner(args + ["-i", str(file), "-af",
                        "areverse,silenceremove=start_periods=1:start_duration=0.02:start_threshold=-58dB:start_silence=0.07,areverse"] + fmt)
                require(len(pcm) > 0, f"第 {i+1} 行沒有有效人聲。")
                audio.extend(pcm)
                gap = .13 if line.endswith(("，","、",",")) else .23
                end = math.ceil(len(audio)/(FRAME*2) + gap*FPS)
                audio.extend(bytes(end*FRAME*2 - len(audio)))
            require(end > start, "時間點必須遞增，且不超過錄音長度。")
            timeline.append({"text":line, "start":start, "end":end})
            print(f"{i+1:02d} {start/FPS:.2f}–{end/FPS:.2f}  {line}")
    if audio:
        with wav.open("xb") as f, wave.open(f, "wb") as w:
            w.setparams((1, 2, HZ, 0, "NONE", "not compressed"))
            w.writeframes(audio)
    total = end + (0 if a.silent else 15)
    info = dict(script=src.name, script_hash=digest(src), voice=choice, fps=FPS, total=total,
                fingerprint=fingerprint, timeline=timeline, audio_hash=digest(wav) if audio else None)
    save(job / "timing.json", info)
    print("工作單", job, "聲音", choice, "影片預計", round(total/FPS, 2), "秒")
    if audio:
        print("配音", wav)

def assemble(a, product, env):
    require(re.fullmatch("[0-9a-f]{10}", a.job), "請使用配音步驟回報的工作單代號。")
    folder = inside(product / "工作單", a.job)
    timing = read(inside(folder, "timing.json"))
    src = inside(product / "文案", timing["script"])
    require(digest(src)==timing["script_hash"], "定稿有變動，請重新確認、產生配音及時間表。")
    voice = None
    if timing["audio_hash"]:
        voice = inside(product / "配音", a.job + ".wav")
        require(digest(voice)==timing["audio_hash"], "配音已變動，請重新計時。")
    lines = timing["timeline"]
    data = read(inside(folder, "clips.json"))
    cuts = data["clips"]
    tracks, subs, files = [], [], {}
    prev, cursor = 0, 0
    for clip in cuts:
        last = clip["through"]
        require(isinstance(last,int) and prev < last <= len(lines), "每段 through 須為遞增的字幕末行編號。")
        stop = timing["total"] if last == len(lines) else lines[last-1]["end"]
        duration = (stop-cursor)/FPS
        file = inside(product, clip["file"])
        isvideo = file.suffix.lower() in kit_env.VIDEO_EXT
        sub = "影片" if isvideo else "照片"
        require(file.parent == product / sub and file.is_file() and
                (isvideo or file.suffix.lower() in kit_env.PHOTO_EXT), f"找不到可用的商品素材：{file.name}")
        start = float(clip.get("start",0))
        require(math.isfinite(start) and start>=0, "來源起點有誤。")
        if isvideo:
            require(start+duration <= kit_env.probe_duration(env,file)+.001, f"{file.name} 原片長度不足，請換鏡頭或補拍。")
        require(runner([env["ffprobe"], "-v","error","-select_streams","v:0","-show_entries","stream=width","-of","csv=p=0",str(file)]).strip(), "沒有影像串流")
        tracks.append(dict(start=cursor/FPS,end=stop/FPS,source=str(file),**{"in":start}))
        files[str(file)] = digest(file)
        print(f"{cursor/FPS:.2f}–{stop/FPS:.2f} 秒　字幕 {prev+1}–{last}　{file.name} {start:.2f}–{start+duration:.2f}")
        prev, cursor = last,stop
    require(prev==len(lines), "尚有字幕未安排畫面。")
    for line in lines:
        text = line["text"].rstrip("，。；、,")
        require(0 < len(text)<=15, f"單行請調整在 15 字內：{text}")
        highlights=[x for x in data.get("highlights",[]) if x and x in text]
        subs.append(dict(start=line["start"]/FPS,end=line["end"]/FPS,text=text,highlight=highlights))
    bgm = None
    if data.get("music"):
        bgm = inside(product / "音樂", data["music"])
        files[str(bgm)] = digest(bgm)
    summary = dict(files=files,plan=digest(folder/"clips.json"),timing=digest(folder/"timing.json"))
    stamp = inside(folder,"checked.json")
    print("時長",round(cursor/FPS,2),"秒", "配音", timing["voice"],"配樂",bgm or "無")
    if cursor < FPS*15:
        print("提醒：短於 15 秒，請確認是否符合目標。")
    if a.action=="check":
        stamp.write_text(json.dumps(summary,ensure_ascii=False),encoding="utf8")
        return
    require(a.approved and stamp.exists() and read(stamp)==summary,"請先檢查最新版鏡頭表並確認畫面。")
    dest = inside(product/"成品", src.stem+"-"+a.job+".mp4")
    require(not dest.exists(), "這支已存在，另做版本請重配，不覆蓋成品。")
    with tempfile.TemporaryDirectory(dir=product/"_暫存") as td:
        tmp = Path(td)/"result.mp4"
        spec = dict(output=str(tmp), video_segments=tracks, subtitle_segments=subs, voice_audio=voice,
                    background_music=bgm, background_music_volume=.1 if voice else .45,photo_motion="zoom")
        make_video.render(spec, env, {"subtitle":STYLE,"tmp":td})
        duration = kit_env.probe_duration(env,tmp)
        require(abs(duration-cursor/FPS)<.04,"片長與規劃不符，請檢查來源影片。")
        details=json.loads(runner([env["ffprobe"],"-v","error","-show_streams","-of","json",str(tmp)]))
        streams={s["codec_type"]:s for s in details["streams"]}
        v=streams["video"]
        require((v["width"],v["height"],v["codec_name"])==(1080,1920,"h264") and streams["audio"]["codec_name"]=="aac","輸出格式錯誤")
        runner([env["ffmpeg"],"-xerror","-v","error","-i",str(tmp),"-f","null","-"])
        with dest.open("xb") as output, tmp.open("rb") as inp:
            shutil.copyfileobj(inp,output)
    print("[OK]", dest, f"{duration:.2f} 秒")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--product",required=True)
    cmd=parser.add_subparsers(dest="action",required=True)
    cmd.add_parser("init").add_argument("--mirror",action="store_true")
    cmd.add_parser("scan")
    cmd.add_parser("voices")
    v=cmd.add_parser("voice")
    v.add_argument("--script",required=True)
    v.add_argument("--approved",action="store_true")
    v.add_argument("--retake",action="store_true")
    modes=v.add_mutually_exclusive_group()
    modes.add_argument("--voice")
    modes.add_argument("--silent",action="store_true")
    modes.add_argument("--record")
    v.add_argument("--ends",default="")
    for name in ["check","render"]:
        c=cmd.add_parser(name)
        c.add_argument("--job",required=True)
        c.add_argument("--approved",action="store_true")
    a=parser.parse_args()
    root=a.root.resolve()
    require(root!=HOME and HOME not in root.parents, "請選自己的作業資料夾。")
    require(a.product.strip(" .")==a.product and a.product and not re.search(r'[\\/:*?"<>|\x00-\x1f]',a.product),"品名含路徑字元，請改用簡稱。")
    product=inside(root, "workspace/商品/"+a.product)
    require(product.parent==root / "workspace" / "商品", "商品目錄不應為其他目錄的連結。")
    if a.action=="init":
        require(a.mirror==(a.product==DEMO), "教學原片請獨立使用「皮革隨身鏡（教學）」和 --mirror。")
        return init(product,a.mirror)
    if a.action=="voices":
        return speak([],None,None)
    require(product.is_dir(),"請先建立商品資料夾。")
    for name in ("影片","照片","配音","文案","工作單","成品","_暫存","音樂"):
        require(inside(product,name)==product/name,"請使用商品下的實體子資料夾。")
    env=tools()
    if a.action=="scan":
        return scan(product,env)
    if a.action=="voice":
        return prepare(a,product,env)
    return assemble(a,product,env)


if __name__=="__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf8")
    try:
        main()
    except ImportError as exc:
        sys.exit("缺少中文配音元件，請依影片流程完成本機設定或改用自錄。"+str(exc))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError) as exc:
        sys.exit("未完成："+str(exc))

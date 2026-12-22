#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_video.py — 把一份時間軸組成 1080x1920 直式影片（剪接、字幕、配音、配樂）。

由 quickcut.py 呼叫 render(spec, env, cfg)，不需要單獨執行。

spec:
{
  "voice_audio": "配音.mp3",
  "output": "成品.mp4",
  "background_music": "音樂.mp3" 或 None,
  "color_grade": "none" / "bright" / "warm",
  "photo_motion": None / "zoom" / "slide",       # 只影響照片段
  "video_segments": [{"start": 0.0, "end": 3.0, "source": "a.mov", "in": 2.0}, ...],
  "subtitle_segments": [{"start": 0.0, "end": 3.5, "text": "…", "highlight": ["詞"]}, ...]
}
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import kit_env

TARGET_W = 1080
TARGET_H = 1920
FPS = 30
VENC = "@VENC@"  # 指令裡的佔位符，執行時才換成實際的編碼器參數

_state = {"encoder": "libx264", "ffmpeg": "ffmpeg"}


def _venc(quality=20):
    e = _state["encoder"]
    if e == "h264_nvenc":
        return ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", str(quality), "-b:v", "0"]
    if e == "h264_videotoolbox":
        return ["-c:v", "h264_videotoolbox", "-b:v", "10M"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(quality)]


def _expand(cmd):
    out = []
    for a in cmd:
        if a == VENC:
            out.extend(_venc())
        else:
            out.append(a)
    return out


def run(cmd, **kwargs):
    """執行 ffmpeg。硬體編碼器失敗時改用 CPU 重跑一次，之後整批都用 CPU。"""
    r = subprocess.run(_expand(cmd), capture_output=True, **kwargs)
    if r.returncode != 0 and VENC in cmd and _state["encoder"] != "libx264":
        print("  [注意] 顯示卡編碼失敗，這批改用 CPU 編碼。", file=sys.stderr)
        _state["encoder"] = "libx264"
        r = subprocess.run(_expand(cmd), capture_output=True, **kwargs)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg 執行失敗：\n" + r.stderr.decode("utf-8", errors="replace")[-1500:])
    return r


def _ff():
    return [_state["ffmpeg"], "-y", "-hide_banner", "-loglevel", "error"]


def build_segment(seg, out_path, color_grade, photo_motion, slide_dir):
    """產出一段 1080x1920 無聲影片。照片可加動態：zoom 緩推 / slide 橫移。"""
    duration = round(seg["end"] - seg["start"], 3)
    src = seg["source"]
    is_video = Path(src).suffix.lower() in kit_env.VIDEO_EXT

    grade = ""
    if color_grade == "bright":
        grade = "eq=gamma=1.20,"          # 只提亮中間調，不動顏色
    elif color_grade == "warm":
        grade = "colorbalance=rs=0.08:bs=-0.06,"

    fit = (f"scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=increase,"
           f"crop={TARGET_W}:{TARGET_H},setsar=1,fps={FPS}")
    tail = [VENC, "-pix_fmt", "yuv420p", str(out_path)]

    if is_video:
        cmd = _ff() + ["-ss", f"{seg.get('in', 0.0)}", "-i", src, "-an",
                       "-vf", "setpts=PTS-STARTPTS," + grade + fit + ",tpad=stop_mode=clone:stop_duration=0.1",
                       "-frames:v", str(round(duration * FPS))] + tail
    elif photo_motion == "zoom":
        frames = max(1, int(round(duration * FPS)))
        vf = (f"{grade}scale={TARGET_W * 2}:{TARGET_H * 2}:force_original_aspect_ratio=increase,"
              f"crop={TARGET_W * 2}:{TARGET_H * 2},"
              f"zoompan=z='1+0.08*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={frames}:s={TARGET_W}x{TARGET_H}:fps={FPS},setsar=1")
        cmd = _ff() + ["-i", src, "-an", "-vf", vf, "-frames:v", str(frames)] + tail
    elif photo_motion == "slide":
        cov_w, cov_h = int(TARGET_W * 1.3), int(TARGET_H * 1.3)
        x_expr = (f"(iw-{TARGET_W})*t/{duration}" if slide_dir >= 0
                  else f"(iw-{TARGET_W})*(1-t/{duration})")
        vf = (f"{grade}scale={cov_w}:{cov_h}:force_original_aspect_ratio=increase,"
              f"crop={cov_w}:{cov_h},"
              f"crop={TARGET_W}:{TARGET_H}:x='{x_expr}':y='(ih-{TARGET_H})/2',setsar=1,fps={FPS}")
        cmd = _ff() + ["-loop", "1", "-i", src, "-t", f"{duration}", "-an", "-vf", vf] + tail
    else:
        cmd = _ff() + ["-loop", "1", "-i", src, "-t", f"{duration}", "-an", "-vf", grade + fit] + tail
    run(cmd)


def _ass_color(hex_rgb, alpha="00"):
    """#RRGGBB → ASS 的 &HAABBGGRR。"""
    h = hex_rgb.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError("顏色格式要是 #RRGGBB：" + hex_rgb)
    return "&H%s%s%s%s" % (alpha, h[4:6].upper(), h[2:4].upper(), h[0:2].upper())


def _fmt_time(t):
    t = round(t, 2)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"


def build_ass(subtitle_segments, ass_path, style):
    """字幕檔。Alignment=8（頂端定位）讓單行、雙行的第一行都在同一個高度，不會跳動。"""
    main = _ass_color(style["color"])
    hi = _ass_color(style["highlight_color"])
    outline = _ass_color(style["outline_color"])   # 實心外框：半透明的在淺色畫面上撐不住
    width = float(style.get("outline_width", 4))
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {TARGET_W}
PlayResY: {TARGET_H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{kit_env.FONT_NAME},{int(style['font_size'])},{main},{main},{outline},&H80000000,1,0,0,0,100,100,0,0,1,{width:g},1,8,80,80,{int(style['position_y'])},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for s in subtitle_segments:
        text = s["text"]
        for word in s.get("highlight", []):
            text = text.replace(word, "{\\c%s&}%s{\\c%s&}" % (hi, word, main))
        lines.append(f"Dialogue: 0,{_fmt_time(s['start'])},{_fmt_time(s['end'])},Default,,0,0,0,,{text}")
    ass_path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def concat_clips(clip_paths, out_path):
    list_path = out_path.parent / "_concat_list.txt"
    list_path.write_text("\n".join(f"file '{p.name}'" for p in clip_paths), encoding="utf-8")
    run(_ff() + ["-f", "concat", "-safe", "0", "-i", str(list_path), "-c", "copy", str(out_path)])
    list_path.unlink()


def add_audio_and_subs(env, silent, voice, work_dir, out_path, bgm, bgm_volume, overlay, overlay_pos):
    """配音＋燒字幕＋（可選）配樂＋（可選）常駐圖片，全部在同一次編碼完成。"""
    total = kit_env.probe_duration(env, silent)
    inputs = ["-i", str(silent)]
    idx = 1
    filters = []
    fade_at = max(0.0, total - 1.0)

    voice_idx = None
    if voice:
        inputs += ["-i", str(voice)]
        voice_idx, idx = idx, idx + 1

    if bgm:
        inputs += ["-ss", "0", "-t", f"{total}", "-i", str(bgm)]
        if voice_idx is not None:
            filters.append(f"[{idx}:a]volume={bgm_volume},afade=t=out:st={fade_at}:d=1.0[bgm]")
            filters.append(f"[{voice_idx}:a][bgm]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0,"
                           "alimiter=limit=0.95[a_out]")
        else:   # 沒有配音：音樂是唯一的聲音，開頭淡入、結尾淡出
            filters.append(f"[{idx}:a]volume={bgm_volume},afade=t=in:st=0:d=0.3,"
                           f"afade=t=out:st={fade_at}:d=1.0,alimiter=limit=0.95[a_out]")
        idx += 1
    elif voice_idx is not None:
        filters.append(f"[{voice_idx}:a]alimiter=limit=0.95[a_out]")
    else:       # 沒有配音也沒有音樂：放一條無聲的音軌，有些平台不收完全沒有音軌的影片
        inputs += ["-f", "lavfi", "-t", f"{total}", "-i", "anullsrc=r=44100:cl=stereo"]
        filters.append(f"[{idx}:a]anull[a_out]")
        idx += 1

    if overlay:
        # 圖片要循環成連續畫面，shortest=1 才會在主影片結束時一起結束
        loop = ["-loop", "1"] if Path(overlay).suffix.lower() in kit_env.PHOTO_EXT else []
        inputs += loop + ["-i", str(overlay)]
        filters.append(f"[0:v][{idx}:v]overlay={int(overlay_pos[0])}:{int(overlay_pos[1])}:shortest=1[v_bg]")
        filters.append("[v_bg]subtitles=subs.ass:fontsdir=.[v_out]")
    else:
        filters.append("[0:v]subtitles=subs.ass:fontsdir=.[v_out]")

    cmd = _ff() + inputs + ["-filter_complex", ";".join(filters),
                            "-map", "[v_out]", "-map", "[a_out]",
                            VENC, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                            "-t", f"{total}", str(out_path)]
    # 在暫存資料夾裡執行、字幕與字型都用相對路徑，避開 ffmpeg 濾鏡對 Windows 路徑的跳脫問題
    run(cmd, cwd=str(work_dir))


def render(spec, env, cfg, keep_temp=False):
    _state["ffmpeg"] = env["ffmpeg"]
    if _state.get("locked") is None:
        _state["encoder"] = env.get("video_encoder") or "libx264"
        _state["locked"] = True

    out_path = Path(spec["output"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # 暫存放在指定的本機作業目錄。
    # 有些 AI 助理的安全模式只允許寫入目前開啟的資料夾，寫到外面會被擋。
    tmp_root = Path(cfg["tmp"])
    tmp_root.mkdir(parents=True, exist_ok=True)
    tmpdir = Path(tempfile.mkdtemp(prefix="pvk_", dir=str(tmp_root)))
    try:
        shutil.copy(kit_env.FONT_PATH, tmpdir / "font.ttf")

        segs = spec["video_segments"]
        clips, photo_idx = [], 0
        for i, seg in enumerate(segs):
            clip = tmpdir / f"seg_{i:02d}.mp4"
            print(f"    [{i + 1}/{len(segs)}] {Path(seg['source']).name} ({seg['start']:.1f}-{seg['end']:.1f}s)")
            is_photo = Path(seg["source"]).suffix.lower() not in kit_env.VIDEO_EXT
            build_segment(seg, clip, spec.get("color_grade"), spec.get("photo_motion"),
                          1 if photo_idx % 2 == 0 else -1)
            if is_photo:
                photo_idx += 1
            clips.append(clip)

        silent = tmpdir / "silent.mp4"
        concat_clips(clips, silent)
        build_ass(spec.get("subtitle_segments", []), tmpdir / "subs.ass", cfg["subtitle"])

        overlay = spec.get("overlay")
        if overlay and not Path(overlay).exists():
            print(f"    [注意] 找不到常駐圖片 {overlay}，這支不疊。", file=sys.stderr)
            overlay = None
        add_audio_and_subs(env, silent, spec.get("voice_audio"), tmpdir, out_path,
                           spec.get("background_music"), spec.get("background_music_volume", 0.1),
                           overlay, spec.get("overlay_pos", [0, 0]))
    finally:
        if keep_temp:
            print(f"    暫存檔保留在：{tmpdir}")
        else:
            shutil.rmtree(tmpdir, ignore_errors=True)
    return out_path

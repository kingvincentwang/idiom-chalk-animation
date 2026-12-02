#!/usr/bin/env python3
"""成語故事粉筆動畫產生器（Windows 版）
用法：python render.py <成語資料夾>\\story.json
讀取 story.json 同一層的 images\\，輸出到同一層的 out\\<title>.mp4（直式 1080x1920）。
"""
import json, os, sys, math, subprocess, random, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

try: sys.stdout.reconfigure(encoding="utf-8")  # 避免 Windows 主控台中文亂碼
except Exception: pass
SKILL_DIR = os.path.dirname(os.path.abspath(__file__))
STORY_PATH = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "story.json")
BASE = os.path.dirname(STORY_PATH)          # 成語資料夾：images\ 與 out\ 都放這裡
STORY = json.load(open(STORY_PATH, encoding="utf-8"))
W, H, FPS, SR = 1080, 1920, 30, 44100
IMG_Y, IMG_W, IMG_H = 640, 1080, 608
SUB_Y = 1330

# ---------- 字型（Windows 內建微軟正黑體；粉筆字用霞鶩文楷 wk.ttf） ----------
FONTS = "C:/Windows/Fonts/"
BOLD, REG = FONTS + "msjhbd.ttc", FONTS + "msjh.ttc"
F_TITLE = ImageFont.truetype(BOLD, 150)
F_SUBT = ImageFont.truetype(BOLD, 52)
F_SUB = ImageFont.truetype(BOLD, 54)
F_SMALL = ImageFont.truetype(REG, 30)
F_BADGE = ImageFont.truetype(BOLD, 34)
WK = next((p for p in (os.path.join(BASE, "wk.ttf"), os.path.join(os.path.dirname(BASE), "wk.ttf"),
                       os.path.join(SKILL_DIR, "wk.ttf")) if os.path.exists(p)), None)
if WK is None:
    print("提醒：找不到 wk.ttf（霞鶩文楷），片尾粉筆字暫用微軟正黑體。", flush=True)
    WK = BOLD
rng = np.random.default_rng(7)
OUT = os.path.join(BASE, "out")
os.makedirs(OUT, exist_ok=True)

# ---------- 共用：粉筆質感 ----------
def chalkboard(w, h):
    a = rng.normal(0, 1, (h // 4, w // 4)).astype(np.float32)
    img = Image.fromarray(np.uint8(np.clip(30 + a * 4, 0, 255))).resize((w, h), Image.BICUBIC)
    base = np.dstack([np.asarray(img)] * 3).astype(np.float32)
    base[..., 1] += 3
    return Image.fromarray(np.uint8(np.clip(base, 0, 255)))

def chalk_text(board, xy, text, font, fill=(245, 245, 240), anchor="mm"):
    mask = Image.new("L", board.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=font, fill=255, anchor=anchor)
    noise = Image.fromarray(np.uint8(np.clip(rng.normal(200, 70, (board.size[1], board.size[0])), 0, 255)))
    mask = Image.fromarray(np.uint8(np.asarray(mask, np.float32) * np.asarray(noise, np.float32) / 255))
    mask = mask.filter(ImageFilter.GaussianBlur(0.7))
    board.paste(Image.new("RGB", board.size, fill), (0, 0), mask)
    return board

def placeholder(i, label):
    b = chalkboard(2160, 1216)
    d = ImageDraw.Draw(b)
    for k in range(3):
        o = 60 + k * 3
        d.rounded_rectangle([o, o, 2160 - o, 1216 - o], 40, outline=(200, 200, 195), width=3)
    chalk_text(b, (1080, 470), f"鏡頭 {i}", ImageFont.truetype(WK, 150))
    chalk_text(b, (1080, 680), label, ImageFont.truetype(WK, 130), fill=(255, 236, 150))
    chalk_text(b, (1080, 900), "（之後換成 Gemini 生成的粉筆插圖）", ImageFont.truetype(WK, 70), fill=(190, 200, 210))
    return b

def prep_video(shot):
    """若 images\\ 有指定的 mp4，抽成 1080x608 畫格與音軌；回傳 (畫格路徑清單, 音訊)"""
    if not shot.get("video"): return None
    mp4 = os.path.join(BASE, "images", shot["video"])
    if not os.path.exists(mp4): return None
    d = os.path.join(OUT, "frames_" + os.path.splitext(shot["video"])[0]); os.makedirs(d, exist_ok=True)
    if not [f for f in os.listdir(d) if f.endswith(".jpg")]:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-vf",
                        f"fps={FPS},scale={IMG_W}:{IMG_H}:force_original_aspect_ratio=increase,crop={IMG_W}:{IMG_H}",
                        "-q:v", "2", os.path.join(d, "%04d.jpg")], check=True)
    frames = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".jpg"))
    wav = os.path.join(d, "a.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp4, "-vn", "-ac", "1", "-ar", str(SR), wav])
    aud = None
    if os.path.exists(wav):
        import soundfile as sf
        aud = sf.read(wav, dtype="float32")[0]
    return frames, aud

_fcache = {}
def video_frame(frames, t):
    k = frames[min(int(t * FPS), len(frames) - 1)]
    if k not in _fcache:
        if len(_fcache) > 90: _fcache.clear()
        _fcache[k] = Image.open(k).convert("RGB")
    return _fcache[k]

def load_shot(i, shot):
    p = os.path.join(BASE, "images", shot["img"])
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        s = max(2160 / im.width, 1216 / im.height)
        im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
        l, t = (im.width - 2160) // 2, (im.height - 1216) // 2
        return im.crop((l, t, l + 2160, t + 1216))
    return placeholder(i, shot["label"])

# ---------- 鏡頭運動 ----------
def ease(x): return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0), 1))

def camera(src, motion, p, t_abs):
    e = ease(p)
    z, cx, cy, sx, sy = 1.0, 0.5, 0.5, 0, 0
    if motion == "zoom_in": z = 1.0 + 0.18 * e
    elif motion == "zoom_out": z = 1.18 - 0.18 * e
    elif motion.startswith("pan_left"): z, cx = 1.2, 0.58 - 0.16 * e
    elif motion == "pan_right": z, cx = 1.2, 0.42 + 0.16 * e
    if motion.endswith("shake") and 0.45 < p < 0.62:
        amp = 18 * (1 - (p - 0.45) / 0.17)
        sx, sy = amp * math.sin(t_abs * 90), amp * math.cos(t_abs * 70)
    cw, ch = 2160 / z, 1216 / z
    x0 = min(max(cx * 2160 - cw / 2 + sx, 0), 2160 - cw)
    y0 = min(max(cy * 1216 - ch / 2 + sy, 0), 1216 - ch)
    return src.resize((IMG_W, IMG_H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

# ---------- 版型 ----------
def background():
    g = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([18, 62, 150]), np.array([10, 38, 105])
    arr = (top * (1 - g) + bot * g)[:, None, :].repeat(W, 1)
    bg = Image.fromarray(np.uint8(arr))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([50, 70, 260, 130], 30, fill=(255, 205, 60))
    d.text((155, 100), "成語動畫", font=F_BADGE, fill=(20, 40, 100), anchor="mm")
    d.text((W // 2, 345), STORY["title"], font=F_TITLE, fill="white", anchor="mm")
    d.text((W // 2, 505), STORY["subtitle"], font=F_SUBT, fill=(255, 225, 120), anchor="mm")
    d.rectangle([0, IMG_Y - 6, W, IMG_Y + IMG_H + 6], fill=(240, 240, 235))
    d.text((W // 2, 1840), STORY["credit"], font=F_SMALL, fill=(170, 190, 230), anchor="mm")
    return bg

def sub_image(text):
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rows, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=F_SUB) > W - 120: rows.append(cur); cur = ch
        else: cur += ch
    rows.append(cur)
    y0 = 130 - (len(rows) - 1) * 38
    for k, r in enumerate(rows):
        d.text((W // 2 + 3, y0 + k * 76 + 3), r, font=F_SUB, fill=(0, 0, 0, 140), anchor="mm")
        d.text((W // 2, y0 + k * 76), r, font=F_SUB, fill="white", anchor="mm")
    return im

# ---------- 片尾成語卡 ----------
def ending_frame(t, end):
    b = chalkboard(IMG_W, IMG_H)
    title = end["card_title"]
    ft = ImageFont.truetype(WK, 150)
    n = len(title)
    for k, ch in enumerate(title):
        a = min(max((t - 0.3 - k * 0.45) / 0.35, 0), 1)
        if a <= 0: continue
        x = IMG_W // 2 + (k - (n - 1) / 2) * 175
        tmp = b.copy(); chalk_text(tmp, (x, 170), ch, ft, fill=(255, 240, 160))
        b = Image.blend(b, tmp, a)
    fs = ImageFont.truetype(WK, 52)
    a = min(max((t - 0.3 - n * 0.45) / 0.6, 0), 1)
    if a > 0:
        tmp = b.copy()
        for k, line in enumerate(end["card_text"]):
            chalk_text(tmp, (IMG_W // 2, 330 + k * 72), line, fs)
        chalk_text(tmp, (IMG_W // 2, 520), end["source"], ImageFont.truetype(WK, 40), fill=(170, 200, 220))
        b = Image.blend(b, tmp, a)
    return b

# ---------- 聲音 ----------
VOICE = STORY.get("voice", "zh-TW-HsiaoChenNeural")
RATE = STORY.get("rate", "-8%")
_tmp = tempfile.mkdtemp(prefix="chalk_tts_")
def speak(text):
    """優先使用 edge-tts；若離線或端點異常則自動改用 Windows 內建 zh-TW 語音"""
    import soundfile as sf
    mp3, wav = os.path.join(_tmp, "v.mp3"), os.path.join(_tmp, "v.wav")
    try:
        subprocess.run(["edge-tts", "--voice", VOICE, f"--rate={RATE}", "--text", text, "--write-media", mp3],
                       check=True, capture_output=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-ac", "1", "-ar", str(SR), wav], check=True)
        return sf.read(wav, dtype="float32")[0]
    except Exception:
        raw_wav = os.path.join(_tmp, "v_win_raw.wav")
        want_male = "YunJhe" in VOICE
        ps = rf'''
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType=WindowsRuntime] | Out-Null
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {{ $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' }})[0]
function Await($t, $rt) {{ $m = $asTaskGeneric.MakeGenericMethod($rt); $nt = $m.Invoke($null, @($t)); $nt.Wait(-1) | Out-Null; $nt.Result }}
$s = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$v = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object {{ $_.Language -match "zh-TW" -and ($_.Gender -eq "{ 'Male' if want_male else 'Female' }") }} | Select-Object -First 1
if (-not $v) {{ $v = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object {{ $_.Language -match "zh-TW" }} | Select-Object -First 1 }}
$s.Voice = $v
$s.Options.SpeakingRate = 1.08
$st = Await ($s.SynthesizeTextToStreamAsync(@'
{text}
'@)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
$sz = [uint32]$st.Size
$rd = New-Object Windows.Storage.Streams.DataReader($st.GetInputStreamAt(0))
Await ($rd.LoadAsync($sz)) ([uint32]) | Out-Null
$b = New-Object byte[] $sz; $rd.ReadBytes($b)
[System.IO.File]::WriteAllBytes("{raw_wav}", $b)
$rd.Dispose(); $st.Dispose()
'''
        ps_path = os.path.join(_tmp, "tts.ps1")
        with open(ps_path, "w", encoding="utf-8") as f: f.write(ps)
        subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", ps_path], check=True, capture_output=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw_wav,
                        "-af", "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_silence=0.04:start_threshold=-50dB,areverse",
                        "-ac", "1", "-ar", str(SR), wav], check=True)
        return sf.read(wav, dtype="float32")[0]

def pluck(freq, dur, amp=0.25):
    n = int(SR * dur); p = int(SR / freq)
    buf = rng.uniform(-1, 1, p).astype(np.float32); out = np.zeros(n, np.float32)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out * amp

def music(total):
    # 五聲音階慢板分解和弦，古箏風
    scale = [293.66, 329.63, 369.99, 440.0, 493.88, 587.33, 659.25]
    pattern = [0, 2, 4, 5, 4, 2, 3, 1, 0, 2, 3, 5, 6, 5, 3, 2]
    notes = {f: pluck(f, 2.2) for f in set(scale)}; lows = {}
    out = np.zeros(int(total * SR) + SR * 3, np.float32)
    t, k = 0.3, 0
    while t < total:
        f = scale[pattern[k % len(pattern)]]
        s = int(t * SR); out[s:s + len(notes[f])] += notes[f]
        if k % 4 == 0:
            lo = lows.setdefault(f, pluck(f / 2, 3.0, 0.18)); out[s:s + len(lo)] += lo
        t += 0.62; k += 1
    out = out[:int(total * SR)]
    fade = int(2.5 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    return out * 0.35

def thump():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (90 - 120 * t) * t) * np.exp(-t * 14) * 0.9).astype(np.float32)

# ---------- 主流程 ----------
def main():
    random.seed(1)
    segs, voice = [], []
    t = 0.8
    shots = STORY["shots"] + [{"ending": True, "lines": STORY["ending"]["lines"], "motion": "none"}]
    for i, sh in enumerate(shots):
        st = t; lines = []
        for k, line in enumerate(sh["lines"]):
            a = speak(line)
            lines.append((line, t, len(a) / SR)); voice.append((a, t))
            has_vid = sh.get("video") and os.path.exists(os.path.join(BASE, "images", sh["video"]))
            if sh.get("motion") == "pan_left_shake" and k == 1 and not has_vid:
                voice.append((thump(), t + 0.15))
            t += len(a) / SR + 0.3
        t += 0.7 if not sh.get("ending") else 2.5
        t = max(t, st + sh.get("min_dur", 0))
        segs.append((i, sh, st if i else 0.0, t, lines))
        print(f"鏡頭{i+1}: {segs[-1][2]:.1f}s ~ {t:.1f}s", flush=True)
    total = t
    vids = [prep_video(s) for s in STORY["shots"]]
    audio = music(total)
    for (i, sh, st, en, _), v in zip(segs, vids):
        if v and v[1] is not None:
            a = v[1][:int((en - st + 0.5) * SR)].copy() * sh.get("sfx_vol", 0.45)
            f = min(len(a), int(0.6 * SR)); a[-f:] *= np.linspace(1, 0, f)
            s0 = int(st * SR); e = min(s0 + len(a), len(audio)); audio[s0:e] += a[:e - s0]
    for a, st in voice:
        s = int(st * SR); e = min(s + len(a), len(audio)); audio[s:e] += a[:e - s] * 1.25
    audio = np.clip(audio / max(1.0, np.abs(audio).max() / 0.95), -1, 1)
    import soundfile as sf
    wav = os.path.join(OUT, "audio.wav"); sf.write(wav, audio, SR)

    bg = background()
    srcs = [load_shot(i + 1, s) for i, s in enumerate(STORY["shots"])]
    subs = {}
    out = os.path.join(OUT, STORY["title"] + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    XF = 0.5
    nfr = int(total * FPS)
    def shot_img(idx, tt):
        i, sh, st, en, _ = segs[idx]
        if sh.get("ending"): return ending_frame(tt - st, STORY["ending"])
        if vids[i]: return video_frame(vids[i][0], tt - st)
        return camera(srcs[i], sh["motion"], (tt - st) / (en - st + XF), tt)
    for f in range(nfr):
        tt = f / FPS
        idx = max(j for j, s in enumerate(segs) if s[2] <= tt)
        img = shot_img(idx, tt)
        if idx + 1 < len(segs) and tt > segs[idx][3] - XF:  # 交叉淡化
            a = (tt - (segs[idx][3] - XF)) / XF
            img = Image.blend(img, shot_img(idx + 1, max(tt, segs[idx + 1][2])), ease(a))
        if tt < 0.6:  # 開場淡入
            img = Image.blend(Image.new("RGB", img.size, (28, 30, 29)), img, tt / 0.6)
        frame = bg.copy(); frame.paste(img, (0, IMG_Y))
        cur = [ln for ln in segs[idx][4] if ln[1] - 0.05 <= tt < ln[1] + ln[2] + 0.3]
        if cur:
            line = cur[-1][0]
            if line not in subs: subs[line] = sub_image(line)
            frame.paste(subs[line], (0, SUB_Y), subs[line])
        ImageDraw.Draw(frame).rectangle([0, H - 10, int(W * tt / total), H], fill=(255, 205, 60))
        ff.stdin.write(frame.tobytes())
        if f % 300 == 0: print(f"  畫格 {f}/{nfr}", flush=True)
    ff.stdin.close(); ff.wait()
    print("完成:", out, f"{total:.1f}s")

if __name__ == "__main__":
    main()

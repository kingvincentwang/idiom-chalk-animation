---
name: "idiom-chalk-animation"
description: "把成語或寓言故事做成直式 MP4 粉筆畫動畫短片：藍底大標題、黑板粉筆插圖或 Google Flow 動態片段、逐句字幕、台灣中文旁白、古箏配樂與粉筆字片尾成語卡。只要使用者說「做成語粉筆動畫」「把〇〇〇做成粉筆動畫／成語短片」「照守株待兔那樣做」，或要做直式成語影片發 FB、LINE、課堂播放，就使用此技能。要做可以互動的成語網頁請用 idiom-scene-animation。"
---

# 成語故事粉筆動畫（直式 MP4，Windows 版）

成品是 1080×1920、30fps 的 MP4，一則約 45～60 秒，適合發 FB、LINE 或在課堂播放。

版型由上而下：
- 左上黃色徽章「成語動畫」
- 藍色漸層底上的大標題（成語），下面一行黃色副標
- 中間 16:9 插圖區（1080×608，y=640），放靜態粉筆插圖加鏡頭推移，或 Google Flow 生成的動態影片
- 下方白字字幕，跟著旁白一句一句出現
- 最底下是署名和黃色進度條
- 片尾是黑板成語卡：成語用粉筆一個字一個字寫出來，再淡入解釋與出處

## 資料夾配置

所有成語影片都做在 `D:\粉筆動畫` 底下，每個成語一個資料夾：

```
D:\粉筆動畫\
  wk.ttf                     ← 霞鶩文楷（粉筆字型，所有成語共用）
  .claude\skills\idiom-chalk-animation\   ← 本技能（render.py、story.json 範例）
  守株待兔\
    story.json
    images\shot1.png … shot6.png（或 shot1.mp4 …）
    out\守株待兔.mp4          ← 輸出
```

## 整體流程

1. 在 `D:\粉筆動畫\<成語>\` 建資料夾，寫劇本：6 個鏡頭加 1 張片尾卡。每個鏡頭 1～2 句旁白，每句不超過約 18 字。
2. 每個鏡頭寫一段黑板粉筆生圖提示詞，並在 **Google Flow「圖片」模式**搭配**參考素材**維持 6 幕角色一致性（規則見第 2 節）。
3. 下載並確認 6 張分鏡圖角色一致後，存成 `images\shot1.png`～`shot6.png`。
4. （選擇性）在 **Google Flow「影格轉影片」**將每張圖做成約 8 秒的 16:9 動態影片（見第 3 節），下載存成 `images\shot1.mp4`～`shot6.mp4`。
5. 確認環境（見第 4 節），寫好 story.json，執行 render.py。
6. 抽格檢查畫面，必要時調整音量，送出 MP4。

## 1. 劇本與 story.json

範例見本技能資料夾的 `story.json`（守株待兔）。結構：

```json
{
 "title": "守株待兔",
 "subtitle": "不勞而獲的夢，終究會落空",
 "credit": "關西國小 資訊組｜Vincent Wang 製作・AI 協助",
 "voice": "zh-TW-HsiaoChenNeural",
 "rate": "-8%",
 "shots": [
  {"img":"shot1.png","video":"shot1.mp4","min_dur":7.0,"label":"農夫在田裡耕作","motion":"zoom_in",
   "lines":["從前，宋國有一個農夫，","每天在田裡辛苦耕種。"]}
 ],
 "ending": {"lines":["守株待兔，比喻死守狹隘的經驗、不知變通，","或是妄想不勞而獲。","想要收穫，還是要靠自己努力喔！"],
            "card_title":"守株待兔","card_text":["比喻死守狹隘經驗、不知變通，","或妄想不勞而獲。"],"source":"出自《韓非子・五蠹》"}
}
```

欄位說明：
- `motion` 是靜態圖的鏡頭運動，可用 `zoom_in`、`zoom_out`、`pan_left`、`pan_right`、`pan_left_shake`。`pan_left_shake` 會在中段震動；沒有影片時，第 2 句還會加一聲合成的「砰」。
- `images\` 裡有 `video` 指定的 mp4 時就播影片，否則用 `img` 靜態圖；兩者都沒有時，顯示粉筆示意圖佔位（可先試跑看節奏）。
- `min_dur` 是鏡頭最短秒數，讓 Veo 的動作有時間演完。
- `sfx_vol` 是影片原聲音量，預設 0.45。
- `voice`、`rate` 可省略，預設台灣女聲 `zh-TW-HsiaoChenNeural`、語速 `-8%`。男聲可用 `zh-TW-YunJheNeural`。
- 片尾的出處要查證，不要憑記憶亂寫。

## 2. 分鏡生圖與角色一致性規則

為確保 6 幕人物與場景全程一致，優先採用 **Google Flow「圖片（Image）」模式（`Nano Banana 2.1`，16:9，x1）** 搭配**參考素材鎖定角色**：

1. **先定裝（鏡頭 1 或代表鏡頭）**：先生成第 1 張（或主角最清楚的一張），確認主角的固定外觀特徵（例如：帽飾／髮髻、鬍鬚、五官、漢服款式與主要道具）。
2. **後續鏡頭必附參考素材（維持角色一致性）**：生成第 2～6 張時，**務必將定裝參考圖加入提示詞列的「參考素材」**，並在提示詞中再次寫明相同的角色外觀特徵。
3. **單行提示詞範本**（**全部寫在同一行**，不要換行）：
   > 黑板粉筆畫，純黑色黑板背景，只用白色粉筆線條，帶粉筆質感與輕微塗抹痕跡，手繪線稿，可愛卡通風格，構圖簡潔，橫式 16:9，畫面中絕對不要有任何文字。主角是〔固定外觀描述，例如：戴圓頂布帽與帽帶、留小八字鬍與山羊鬍、穿長袖漢服的商人〕。畫面內容：〔鏡頭 N 動作與場景〕。
4. **一致性檢查**：6 張圖全部產出並下載為 `images\shot1.png`～`shot6.png` 後，逐張檢查主角造型與場景道具是否一致；若有某張走樣（例如換了髮型或帽子），立刻以造型正確的那張作為參考素材單獨重畫該張，確認一致後再進行下一步動作片生成。

*(備註：若改用 Gemini 網頁版生圖，則必須在**同一個對話**裡接續產生第 2～6 張，並用右上角「下載原尺寸圖片」下載；換行會被當成 Enter 送出，因此整段提示詞必須寫在同一行。)*

## 3. 動作片生成（Google Flow / Veo）

- 改用 **Google Flow**（`https://flow.google.com/`）進行圖生影（Frames to Video / 影格轉影片），需使用具備 Google AI Pro / Ultra 方案的個人 Google 帳號登入（學校 Workspace 帳號通常無此功能）。
- 操作方式（可由使用者手動操作，或由 Antigravity 透過 `browser` 子代理協助操作）：
  1. 進入 Google Flow 建立新專案，模式選擇 **Frames to Video（影格轉影片）**，畫面比例選 **16:9 橫向**（對應中間 `1080×608` 視窗）。
  2. 將 `images\shotN.png` 上傳為起始影格（Start Frame）。
  3. 輸入動畫提示詞（同一行）：
     > 以這張圖的場景做成動畫影片，保持黑板粉筆畫風格不變（黑底白色粉筆線條、手繪感），鏡頭固定不動。動作：〔具體動作，可寫連續兩三個動作〕。不要出現任何文字，不要對話，只要〔音效〕與環境音。
  4. 生成後於介面右上角下載 MP4（約 8 秒、16:9、含環境音效），存為 `images\shotN.mp4`。
- **額度與檢查**：
  - Google Flow 依帳號方案有每日／每月 AI 點數上限；若點數用盡，改以靜態圖搭配 `motion` 運鏡（`zoom_in` / `pan_left_shake` 等）即可無縫替代。
  - 下載後建議用 ffmpeg 抽一格確認畫面與鏡頭編號 `shotN.mp4` 對應正確。

## 4. 環境（Windows）

需要：Python（指令是 `python`，不是 `python3`）、ffmpeg、Pillow、numpy、soundfile、edge-tts。缺套件時：

```powershell
pip install pillow numpy soundfile edge-tts
```

- **旁白**：用 edge-tts 的台灣中文語音（預設 `zh-TW-HsiaoChenNeural`）。需要連網，旁白文字會送到微軟語音服務；第一次做時跟使用者說明一次。
- **標題與字幕字型**：Windows 內建微軟正黑體（`C:\Windows\Fonts\msjhbd.ttc`、`msjh.ttc`），不用另外裝。
- **粉筆字型**：霞鶩文楷 TC，放在 `D:\粉筆動畫\wk.ttf`（所有成語共用）。找不到時 render.py 會改用微軟正黑體並提示。缺檔時先徵求使用者同意，再下載：
  `curl -sSL -o "D:/粉筆動畫/wk.ttf" https://github.com/lxgw/LxgwWenkaiTC/releases/download/v1.520/LXGWWenKaiTC-Medium.ttf`

## 5. render.py

```powershell
python "D:\粉筆動畫\.claude\skills\idiom-chalk-animation\render.py" "D:\粉筆動畫\守株待兔\story.json"
```

- 讀 story.json 同一層的 `images\`，輸出到同一層的 `out\<title>.mp4`。
- 換過影片後要先刪掉 `out\frames_*` 再重跑。
- 約 1 分鐘的影片需要 2～4 分鐘產生（旁白逐句連網合成、`pluck` 配樂是純 Python 迴圈，屬正常）。執行時間長，放到背景跑。

## 6. 檢查與收尾

1. 抽格檢查：`ffmpeg -ss <秒> -i out.mp4 -frames:v 1 x.png` 抽 4～7 格，用 PIL 拼成一張圖看過。確認同一時間只有一句字幕、圖和鏡頭對得上、片尾卡正常。
2. 音量：用 `ffmpeg -af volumedetect` 檢查。平均音量低於約 -25 dB 時，用下面這行把音量調大，影像不重新編碼：
   `ffmpeg -i in.mp4 -c:v copy -af "volume=5.5dB,alimiter=limit=0.95" -c:a aac -b:a 160k -movflags +faststart out.mp4`
3. 用 SendUserFile 送出 MP4。回覆時說明哪些鏡頭是動態影片、哪些是靜態圖，還有哪些部分沒檢查到（例如旁白和撞擊音效的時間點沒有逐秒對齊）。

## 已知限制

- 旁白是合成語音。使用者想用自己錄的聲音時，請他提供音檔，再依音檔長度重新對字幕時間。
- 字幕一次顯示一整句，不是逐字對齊。

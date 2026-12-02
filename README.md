# 成語粉筆動畫 Skill（`idiom-chalk-animation`）

將成語或寓言故事製作成 **1080×1920（9:16）直式黑板粉筆動畫短片**（30fps MP4）：
- 藍底大標題＋黃色徽章與副標
- 中間 16:9 黑板粉筆插圖（搭配鏡頭運鏡）或 **Google Flow** 動態影片
- 同步繁體中文語音旁白（支援 `edge-tts` 與 Windows 內建離線語音備援）
- 古箏五聲音階配樂與霞鶩文楷（`wk.ttf`）粉筆字片尾成語卡

---

## 安裝方式（給其他電腦使用）

### 1. 下載並放到對應的 Skills 目錄
將整個 `idiom-chalk-animation` 資料夾放到以下任一路徑：
- **Antigravity（全域所有專案通用）**：
  `C:\Users\<你的使用者名稱>\.agents\skills\idiom-chalk-animation\`
- **Antigravity（僅限單一專案）**：
  `<你的專案資料夾>\.agents\skills\idiom-chalk-animation\`
- **Claude Code**：
  `C:\Users\<你的使用者名稱>\.claude\skills\idiom-chalk-animation\`

### 2. 安裝相依環境（Windows）
1. 安裝 **Python 3** 與 **ffmpeg**（需加入系統 PATH）。
2. 安裝 Python 套件：
   ```powershell
   pip install pillow numpy soundfile edge-tts
   ```

---

## 使用方式

詳細操作規範、角色一致性提示詞與 Google Flow 流程請參閱 [SKILL.md](SKILL.md)。

單獨執行合成指令：
```powershell
python "<skill路徑>\render.py" "<成語資料夾>\story.json"
```

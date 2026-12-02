# 成語粉筆動畫 Skill（`idiom-chalk-animation`）

將成語或寓言故事製作成 **1080×1920（9:16）直式黑板粉筆動畫短片**（30fps MP4）：
- 藍底大標題＋黃色徽章與副標
- 中間 16:9 黑板粉筆插圖（搭配鏡頭運鏡）或 **Google Flow** 動態影片
- 角色一致性流程（`Nano Banana 2.1` 參考素材鎖定主角與場景）
- 同步繁體中文語音旁白（支援 `edge-tts` 與 Windows 內建離線語音備援）
- 古箏五聲音階配樂與霞鶩文楷（`wk.ttf`）粉筆字片尾成語卡

---

## 一、如何從 GitHub 下載

專案網址：https://github.com/kingvincentwang/idiom-chalk-animation

### 方法 A：網頁下載 ZIP（免裝 Git，最簡單）
1. 開啟上方 GitHub 網址，點選右上角綠色按鈕 **Code** → **Download ZIP**。
2. 下載後解壓縮，會看到 `idiom-chalk-animation-main` 資料夾。
3. **將資料夾重新命名為 `idiom-chalk-animation`**（注意：點進資料夾後要直接看到 `SKILL.md`、`render.py`、`wk.ttf`，不要多包一層資料夾）。

### 方法 B：使用 Git 指令下載（方便日後更新）
在 PowerShell 依你的工具直接執行對應指令：

- **Antigravity（全域所有專案通用，推薦）**：
  ```powershell
  git clone https://github.com/kingvincentwang/idiom-chalk-animation.git "$env:USERPROFILE\.agents\skills\idiom-chalk-animation"
  ```
- **Claude Code（全域通用）**：
  ```powershell
  git clone https://github.com/kingvincentwang/idiom-chalk-animation.git "$env:USERPROFILE\.claude\skills\idiom-chalk-animation"
  ```

---

## 二、部署到其他電腦的資料夾位置

若你是用 **方法 A（ZIP 下載）**，請把改名後的 `idiom-chalk-animation` 資料夾複製到以下對應路徑：

| 使用工具 | 部署路徑 | 適用範圍 |
| :--- | :--- | :--- |
| **Antigravity（推薦）** | `C:\Users\<你的使用者名稱>\.agents\skills\idiom-chalk-animation\` | 全電腦所有資料夾自動套用 |
| **Antigravity（單一專案）** | `<你的專案資料夾>\.agents\skills\idiom-chalk-animation\` | 僅該專案自動套用 |
| **Claude Code（全域）** | `C:\Users\<你的使用者名稱>\.claude\skills\idiom-chalk-animation\` | 全電腦所有資料夾自動套用 |
| **Claude Code（單一專案）** | `<你的專案資料夾>\.claude\skills\idiom-chalk-animation\` | 僅該專案自動套用 |

---

## 三、新電腦前置環境安裝（Windows）

1. **安裝 Python 3**：至 [python.org](https://www.python.org/downloads/) 下載安裝（安裝時記得勾選 **Add Python to PATH**）。
2. **安裝 ffmpeg**（影片合成必備）：
   ```powershell
   winget install Gyan.FFmpeg
   ```
   *(安裝後請重新開啟終端機或 VS Code / Antigravity)*
3. **安裝 Python 必要套件**：
   ```powershell
   pip install pillow numpy soundfile edge-tts
   ```
   > 註：本工具的 `render.py` 已內建 Windows 繁體中文離線語音備援，即使 `edge-tts` 無法連線也能正常配音。
4. **Google Flow 帳號（選用）**：若要使用 Google Flow 生成分鏡圖片與動態影片，在瀏覽器登入具備 Google AI Pro / Ultra 權限的帳號（`https://flow.google.com/`）即可。

---

## 四、驗證部署與使用方式

1. **在 Antigravity / Claude Code 使用**：
   重開一個新對話，直接輸入例如：
   > 「把井底之蛙做成粉筆動畫」
   AI 即會自動讀取 [SKILL.md](SKILL.md) 流程，產出分鏡、維持角色一致性並合成 9:16 MP4。
2. **單獨手動測試合成腳本**：
   ```powershell
   python "$env:USERPROFILE\.agents\skills\idiom-chalk-animation\render.py" "<成語資料夾>\story.json"
   ```

---

## 五、日後更新方式

- **本機更新並推送至 GitHub（維護者）**：
  ```powershell
  git -C "D:\Antigravity\idiom-chalk-animation" add .
  git -C "D:\Antigravity\idiom-chalk-animation" commit -m "update: skill improvements"
  git -C "D:\Antigravity\idiom-chalk-animation" push
  ```
- **其他電腦同步最新版**：
  - 若使用 `git clone` 安裝，進到該 skill 資料夾執行：
    ```powershell
    git pull
    ```
  - 若使用 ZIP 下載，重新下載 ZIP 覆蓋原資料夾即可。

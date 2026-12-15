# ManimGX 數學與教學動畫 Skill 包 (`manimgx-math-video`)

這是一個開箱即用的 **Agent Skill 包**，讓 AI Coding Agent（Antigravity、Claude Code、Codex、Cursor 等）能直接幫你產出高品質的 **2D / 3D 數學幾何動畫、科技卡片簡報動畫與 9:16 直式短影音**，並內建 **Edge-TTS 台灣中文旁白自動同步與破音字校正**。

## 內容物結構

```text
manimgx-math-video/
├── SKILL.md                           # Agent 技能主規範
├── README.md                          # 本安裝與使用說明
├── scripts/
│   └── manimgx_tw_helper.py           # 獨立可攜輔助模組（TWScene / TWThreeDScene / TWInfographicScene / Edge-TTS）
└── examples/
    ├── example_2d_geometry.py         # 2D 幾何推導起手範例
    ├── example_3d_geometry.py         # 3D 空間幾何與 HUD 範例
    └── example_infographic_slide.py   # 現代科技卡片簡報範例
```

---

## 快速安裝

### 方式一：一鍵提示詞自動安裝（最推薦）
直接複製以下提示詞貼給你的 AI Agent（Antigravity、Claude Code、Codex、Cursor 皆適用），它會自動下載、建好 Python 環境並完成驗收測試：

```text
請幫我安裝並設定「manimgx-math-video」數學教學動畫製作環境與 Agent Skill，步驟如下：
1. 下載 Skill 包：從 https://github.com/ChroHarp/ManimGX-Edu/raw/main/skill-package/manimgx-math-video.zip 下載並解壓縮到目前專案的 `.agents/skills/manimgx-math-video/`（如果目前沒有開啟專案，則安裝到全域 `~/.gemini/config/skills/manimgx-math-video/` 或 `~/.claude/skills/manimgx-math-video/`）。
2. 建立 Python 環境：檢查本機是否有 Python 3.10+（或 `uv`）；若有，請安裝 `manimgx`、`edge-tts`、`ty`（優先使用虛擬環境或使用者既有環境）。
3. 驗證安裝：執行 `ty check` 與 `manimgx inspect` 測試 `examples/example_2d_geometry.py`，確認 Edge-TTS 配音與分鏡檢查都能正常跑通，測試完畢後清理產生的 `.storyboard.png` 暫存檔。
4. 完成後回報 Skill 安裝路徑、套件版本，並告訴我可以開始下達什麼樣的影片製作指令。
```

### 方式二：手動安裝（2 步驟）

#### 1. 放置 Skill 資料夾
將整個 `manimgx-math-video/` 資料夾放到對應的 Skills 目錄即可：

* **專案共用（推薦，適用 Antigravity / Codex / Cursor 等）**：
  放到你的專案根目錄 `.agents/skills/manimgx-math-video/`
* **本機全域（所有專案通用）**：
  * Antigravity：`~/.gemini/config/skills/manimgx-math-video/`
  * Claude Code：`~/.claude/skills/manimgx-math-video/`

#### 2. 安裝 Python 依賴（需 Python 3.10+）
```bash
pip install manimgx edge-tts ty
```
> * `manimgx` 內建 Typst 排版與原生 x264 渲染，**不需額外安裝 LaTeX 或 FFmpeg**。
> * `edge-tts` 免費免 API Key，合成音檔會自動快取於 `voice/` 目錄。

---

## 開始使用

安裝完成後，直接在對話中向你的 Agent 下達需求即可，例如：

* 「幫我做一支 16:9 數學教學影片，用幾何拼圖推導畢氏定理，搭配台灣男聲 Edge-TTS 旁白。」
* 「做一支 9:16 直式短影音，講解二次函數頂點式配方法，字不要被底部介面擋到。」
* 「用現代科技卡片簡報風格，做一支介紹 HTTP Request 生命週期的教學動畫，搭配台灣女聲旁白。」
* 「用 3D 場景展示立方差公式 $a^3 - b^3$ 的空間拆解，加上固定在螢幕的公式與字幕。」

Agent 會自動執行：
1. 複製並匯入 `manimgx_tw_helper.py`
2. 撰寫 ManimGX 動畫與 Edge-TTS 旁白腳本
3. 執行 `ty check` 靜態型別檢查
4. 執行 `manimgx inspect` 產出分鏡圖並排除文字重疊／出界問題
5. 執行 `manimgx render` 輸出含旁白與 `.srt` 字幕的 MP4 成品影片

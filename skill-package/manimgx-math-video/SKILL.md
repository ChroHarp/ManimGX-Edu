---
name: manimgx-math-video
description: >-
  Use this skill whenever the user wants to create, edit, inspect, or render
  mathematical, geometric, or tech infographic teaching videos using ManimGX
  (Rust + wgpu, Manim CE compatible) with Edge-TTS voiceover, automatic audio-visual
  sync, Traditional Chinese heteronym pronunciation fixes, 2D/3D HUD & billboard
  labels, modern card-based infographic slides, or 9:16 vertical short videos.
---

# ManimGX 數學與教學動畫製作指南（Edge-TTS 配音版）

本技能提供一套開箱即用的 **ManimGX (`academa-labs/manimgx`)** 教學影片產出工作流，涵蓋 2D/3D 數學幾何推導、現代科技卡片簡報風格、9:16 直式短影音安全區，以及 **Edge-TTS 台灣中文旁白自動同步與破音字校正**。

---

## 0. 環境前置與內附模組載入

### 0.1 必備套件
首次在目標機器使用前，確認以下工具已安裝（若缺少可協助使用者安裝）：
```bash
pip install manimgx edge-tts ty
```
> * `manimgx`：Rust + wgpu 核心動畫引擎（內建 Typst 數學排版與原生 x264 編碼，無需安裝 TeX Live / MiKTeX）。
> * `edge-tts`：微軟免費神經網路語音合成（免 API Key，需網路連線；合成後自動快取於本機）。
> * `ty`：極速 Python 靜態型別檢查器（選用但強烈建議）。

### 0.2 載入內附輔助模組
本技能已於 [scripts/manimgx_tw_helper.py](./scripts/manimgx_tw_helper.py) 內附完整的場景基底類別與 Edge-TTS 語音引擎：
* 若使用者專案中尚未有 `manimgx_tw_helper.py`，請直接將本技能的 `scripts/manimgx_tw_helper.py` **複製到使用者專案根目錄**（或腳本同層目錄），方便場景直接 `from manimgx_tw_helper import ...`。
* 若系統未安裝預設中文字型 `GenSekiGothic TW`，ManimGX 會自動回退至內建 Noto Sans CJK；亦可依需求修改 `CHINESE_FONT`。

---

## 1. 標準化 4 步極速工作流程 (Agentic 4-Step Loop)

製作或修改任何動畫時，**禁止盲目直接算圖或手動猜測旁白秒數**，請嚴格執行以下 4 步閉環：

1. **撰寫腳本 (Author)**：
   * 統一匯入 `import manimgx as m`，並繼承 `manimgx_tw_helper.py` 中的 `TWScene`、`TWThreeDScene` 或 `TWInfographicScene`。
   * **禁止使用** `import manim` 或 `config.no_latex_cleanup = True`。
   * 旁白與字幕使用 Edge-TTS 自動同步（見第 3 節）。
2. **靜態型別檢查 (Type Check)**：
   * 執行：`ty check <scene_file.py>`
   * 確保 **0 錯誤 (`All checks passed!`)**，在 0.1 秒內排除未定義變數、錯誤參數或 `.animate` 鏈型別問題。
3. **版面與分鏡自動檢查 (Inspect & Storyboard)**：
   * 執行：`manimgx inspect <scene_file.py>`（或指定秒數 `manimgx inspect <scene_file.py> -t 5.0,12.5,end`）。
   * 不編碼影片即輸出 `<Scene>.storyboard.png` 分鏡表，並在 2D 場景自動檢測：
     * 文字重疊 (`texts overlap`)
     * 線條或色塊壓過文字 (`line/fill over text`)
     * 物件超出畫面邊界 (`past the edge`)
     * 字體過小 (`small label`)
   * 若 `manimgx inspect` 回傳非零狀態碼，或檢查 `.storyboard.png` 發現版面擁擠、公式撞字幕，必須修正座標後重新 `inspect` 直到畫面清晰。
4. **GPU 極速渲染交付 (Render)**：
   * **720p 快速預覽**：`manimgx render <scene_file.py> -r 1280x720 --fps 30`
   * **1080p 60fps 正式輸出**：`manimgx render <scene_file.py>`（自動混入音軌並產出 `.srt` 字幕）
   * **9:16 直式短影音**：`manimgx render <scene_file.py> -r 1080x1920`（預設畫布寬 8 × 高 14.2 單位；若需 9×16 座標系，可在開頭設定 `m.config.frame_height = 16.0`）

---

## 2. 視覺風格與版面設計原則

### 2.1 3B1B 式步進推導（2D 幾何與公式）
* **循序漸進**：物件到位後才呈現對應公式，避免一次丟出整頁推導。
* **保留結構過渡**：公式變形使用 `m.ReplacementTransform` 或 `m.TransformMatchingTex`，結論公式以 `m.SurroundingRectangle(buff=0.2, color=m.YELLOW)` 高亮收尾。

### 2.2 3D 場景分層與剛體拆解 (`TWThreeDScene`)
嚴格區分「螢幕固定 2D 圖層」與「3D 空間物件」：
1. **底部字幕與頂部公式 (HUD Layer)**：
   * 透過 `self.make_caption(...)` 與 `self.make_top_formula(...)` 建立。
   * **重要防坑**：在 ManimGX 中，`self.add_fixed_in_frame_mobjects(mob)` 會同時呼叫 `self.add(mob)` 導致物件提前顯示；若需透過 `m.FadeIn` 淡入，必須呼叫 **`self.camera.add_fixed_in_frame_mobjects(mob)`**（上述兩個 helper 已內建處理）。
2. **3D 空間標籤 (Billboard Labels)**：
   * 標註在 3D 幾何體上的文字／公式，使用 `self.add_fixed_orientation_mobjects(lbl)`，確保相機旋轉時文字始終正對鏡頭。
   * 切換大視角前，先將舊視角標籤與輔助線 `FadeOut` 收乾淨。
3. **剛體拆解動線**：
   * 拆解幾何體時，先以完整外型替換為預先切好的子塊（同步 `FadeOut` / `FadeIn` 無縫切換），再依「軸向脫離 $\to$ 原地 `m.Rotate` 翻轉 $\to$ 平行滑入目標錨點」三段式移動，避免穿模交錯。

### 2.3 現代科技卡片簡報與指令地圖風格 (`TWInfographicScene`)
適合系統架構、流程圖、概念總覽或指令地圖教學：
* **背景與導航**：呼叫 `self.setup_slide_background(show_grid=False)` 與 `self.make_slide_hud(series_title, section_title, step, total_steps)`（提示：若開啟 `show_grid=True`，`manimgx inspect` 會因格線經過文字而回報誤判；建議先以 `show_grid=False` 通過版面檢查，正式渲染前可視需求開啟）。
* **元件與色票**：使用 `SLIDE_PALETTE`（橘、天藍、薄荷綠、亮紫）搭配 `make_zone_card(...)` 與 `make_code_pill(...)`。
* **動態降噪鐵則**：
  * 講解局部步驟時，使用 `self.play(*self.focus_cards(cards, active_indices=[0, 1], dim_opacity=0.22))`，只維持主角卡片 100% 亮度，其餘壓暗至 `22%`。
  * 同一畫面高亮卡片不超過 2 張、動態路徑箭頭不超過 2 條，舊步驟完成即收斂淡出。

### 2.4 直式短影音 (9:16) 安全區規範
* 製作直式影片（Shorts / Reels / TikTok）時，底部說明與字幕須避開平台播放器與互動按鈕遮擋：
  * 建議將 `make_caption(..., edge_buff=1.1)` 以上（較橫式上移約 0.5–1em 以上），並透過 `manimgx inspect` 確認上移後不會撞到主圖、公式或卡片。

---

## 3. Edge-TTS 旁白配音與發音校正

### 3.1 內建語音角色與自訂參數
`manimgx_tw_helper.py` 內建三種常用台灣中文 Edge-TTS 聲線（均支援自動雜湊快取於 `voice/`）：
* **台灣女聲（知性款，預設）**：`HsiaoChenVoice(rate="+25%", pitch="-15Hz")`（`zh-TW-HsiaoChenNeural`）
* **台灣女聲（自然款）**：`HsiaoYuVoice(rate="+12%", pitch="+0Hz")`（`zh-TW-HsiaoYuNeural`）
* **台灣男聲**：`YunJheVoice(rate="+12%", pitch="+8Hz")`（`zh-TW-YunJheNeural`；註：微軟 Edge-TTS 偶爾會對此聲線回傳 `No audio was received`，遇此情形時可改用 `HsiaoChenVoice` 或 `HsiaoYuVoice`）
* **切換其他 Edge-TTS 聲線**：可直接覆寫 `voice_id`，例如 `HsiaoChenVoice(voice_id="zh-CN-YunxiNeural", rate="+10%", pitch="+0Hz")`，或使用任何 Edge-TTS 支援的語言／聲線。

### 3.2 兩種同步模式：避免動畫被旁白拖慢
1. **簡易自動同步 (`self.say`)**：
   * 直接寫 `self.say("台詞內容", anim1, anim2)`，ManimGX 會自動合成語音、產出 `.srt` 字幕並將動畫對齊語音長度。
   * 單句內若要用 `[...]` 對齊多段局部動畫，中文括號前後請保留空格（如 `"先考慮 [邊長為 a] 的 [正方體]"`）。
2. **正常速度動畫 + 末端補齊 (`begin_narration` / `end_narration`)**：
   * 若單句台詞較長，使用 `self.say()` 可能會把短動畫拉慢。此時請改用內建的純 Edge-TTS 分鏡起訖模式：
     ```python
     self.begin_narration("這段說明比較長，但我們希望三角形照原本速度畫完就好。")
     self.play(m.Create(tri), run_time=1.0)
     self.end_narration(extra_pad=0.2)
     ```
   * 語音與正常速度動畫會同時開始，動畫演完後只會在分鏡末端補上尚餘的語音時間，既保持流暢節奏，也確保音軌不重疊、不被截斷。

### 3.3 數學破音字自動校正與口語寫法
`YunJheVoice` 與 `HsiaoChenVoice` 均內建 `fix_tw_heteronyms()`，僅在**送入 Edge-TTS 合成前**替換讀音，因此程式碼與 `.srt` 字幕請**直接書寫標準正體中文**：
* **自動處理**：「邊長為 / 體積為 / 面積為 / 記為 / 為 + 數字代號」自動讀二聲「唯」；「立方和 / 平方和 / 總和 / 和角」自動讀二聲「核／禾」；「差角」自動讀一聲「插角」。
* **公式口語化**：旁白文稿請寫成自然口語，例如：
  * $a^3 - b^3$ $\to$ `"a 三方減 b 三方"`
  * $(a-b)(a^2+ab+b^2)$ $\to$ `"a 減 b，乘上 a 平方加 a b 加 b 平方"`
  * 視覺字幕與口語旁白可分開：`make_caption` 放精簡視覺文字與 `MathTex`，`self.say` / `begin_narration` 放自然口語稿。

---

## 4. 完整起手範例

需要建立新場景時，請參考 `examples/` 中的可執行範本：
* **2D 幾何推導**：[examples/example_2d_geometry.py](./examples/example_2d_geometry.py)
* **3D 空間幾何與 HUD**：[examples/example_3d_geometry.py](./examples/example_3d_geometry.py)
* **現代科技卡片簡報**：[examples/example_infographic_slide.py](./examples/example_infographic_slide.py)

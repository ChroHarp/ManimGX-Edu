"""三角形重心證明：平行線網格與平行四邊形（無配音 720p 審閱版）.

依照「重心-鷹架-平行四邊形(精簡)-2.pptx」的教學脈絡：
1. 先備知識：
   - 以三組平行於中線的平行線構成三角形網格
   - 觀察全等三角形網格
   - 依序辨識三個以 AB、AC、BC 為對角線的平行四邊形
2. 主題證明（中線分割比例 = 2 : 1）：
   - 聚焦相鄰兩個平行四邊形 D_C AGB 與 GD_B CD_A
   - 觀察共線且等長的線段 D_C G = GC
   - 利用平行四邊形對角線互相平分，得出 D_C M_c = M_c G = 1/2 D_C G
   - 推導 CG : GM_c = 2 : 1，並推廣至三條中線

視覺規範：
- 明亮紙白背景 (#F8FAFC)
- 字幕上移（edge_buff=0.90），避免被播放器進度列遮擋
- 透過色彩編碼與適時淡化（dimming）引導注意力至當下重點
- 字幕僅呈現教材數學內容，不含任何動畫建構語言
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import manimgx as m
import numpy as np
import asyncio
from dataclasses import dataclass

import edge_tts
from manimgx_tw_helper import (
    CHINESE_FONT,
    YunJheVoice,
    _estimate_chinese_words,
    fix_tw_heteronyms,
)


def _fix_letter_pronunciation(text: str) -> str:
    """僅於送入 Edge-TTS 時校正單獨英文字母 A / C 的發音，不影響畫面與 .srt 字幕。"""
    import re

    out = re.sub(r"(?<![A-Za-z])A(?![A-Za-z])", "欸", text)
    out = re.sub(r"(?<![A-Za-z])C(?![A-Za-z])", "西", out)
    return out


@dataclass(frozen=True)
class _RobustYunJheVoice(YunJheVoice):
    """對 Edge-TTS 加上較寬鬆的重試與退避，降低連續合成時的偶發 NoAudioReceived。"""

    def __call__(self, text: str) -> m.Speech:
        spoken_text = fix_tw_heteronyms(text) if self.apply_heteronym_fix else text

        async def _synth() -> bytes:
            last_err: Exception | None = None
            for attempt in range(1, 31):
                try:
                    comm = edge_tts.Communicate(
                        spoken_text,
                        voice=self.voice_id,
                        rate=self.rate,
                        pitch=self.pitch,
                    )
                    chunks: list[bytes] = []
                    async for chunk in comm.stream():
                        if chunk.get("type") == "audio" and "data" in chunk:
                            chunks.append(chunk["data"])
                    if chunks:
                        return b"".join(chunks)
                except Exception as exc:
                    last_err = exc
                await asyncio.sleep(0.5 if attempt < 10 else 1.0)
            raise RuntimeError(f"Edge-TTS 合成失敗 ({text!r}): {last_err}")

        mp3_bytes = asyncio.run(_synth())
        temp_sound = m.Sound(mp3_bytes)
        words = _estimate_chinese_words(text, temp_sound.samples)
        return m.Speech(mp3_bytes, text=text, words=words)

# ── 明亮主題配色 ──
BG_COLOR = "#F8FAFC"          # 明亮紙白背景
TEXT_DARK = "#0F172A"         # 主文字深石板色
TEXT_MUTED = "#475569"        # 次要文字灰藍色
PANEL_BG = "#FFFFFF"          # 卡片 / 字幕底色
PANEL_BORDER = "#CBD5E1"      # 柔和邊框色

TRI_RED = "#DC2626"           # △ABC 經典紅
CENTROID_GREEN = "#059669"    # 重心 G 翠綠

# 三組平行線色彩編碼
FAM_A_COLOR = "#2563EB"       # ∥ AM_a（海洋藍）
FAM_B_COLOR = "#059669"       # ∥ BM_b（翡翠綠）
FAM_C_COLOR = "#D97706"       # ∥ CM_c（琥珀橘）

# 網格全等三角形填色（黃色與淺藍色）
TILE_YELLOW_FILL = "#FDE047"
TILE_YELLOW_STROKE = "#CA8A04"
TILE_BLUE_FILL = "#7DD3FC"
TILE_BLUE_STROKE = "#0284C7"

# 兩組平行線形成的全等平行四邊形網格底色
GRID_PARA_FILL = "#CBD5E1"
GRID_PARA_STROKE = "#475569"

# 三個重點平行四邊形填色
PARA1_FILL = "#38BDF8"        # D_C AGB（天空藍）
PARA1_STROKE = "#0284C7"
PARA2_FILL = "#FB923C"        # GD_B CD_A（溫暖橘）
PARA2_STROKE = "#EA580C"
PARA3_FILL = "#A78BFA"        # BD_A CG（柔和紫）
PARA3_STROKE = "#7C3AED"

# 證明強調色
EQUAL_PINK = "#DB2777"        # 等長線段 D_C G = GC
RATIO_SHORT = "#059669"       # 比例 1（GM_c）
RATIO_LONG = "#0F172A"        # 比例 2（CG）


def _line_through(
    p: np.ndarray,
    direction: np.ndarray,
    span_back: float,
    span_fwd: float,
    color: str,
    stroke_width: float = 2.0,
    stroke_opacity: float = 1.0,
) -> m.Line:
    """建立通過點 p 且沿單位化方向 direction 延伸的直線段。"""
    u = direction / float(np.linalg.norm(direction))
    return m.Line(
        p - u * span_back,
        p + u * span_fwd,
        color=color,
        stroke_width=stroke_width,
        stroke_opacity=stroke_opacity,
    )


def _tick_mark(
    p1: np.ndarray,
    p2: np.ndarray,
    count: int = 1,
    size: float = 0.14,
    spacing: float = 0.08,
    color: str = TEXT_DARK,
    stroke_width: float = 2.6,
) -> m.VGroup:
    """在線段 p1-p2 的中點繪製 1 或 2 條等長刻痕。"""
    mid = (p1 + p2) * 0.5
    d = p2 - p1
    u = d / float(np.linalg.norm(d))
    n = np.array([-u[1], u[0], 0.0])
    offsets = (
        [0.0]
        if count == 1
        else [(i - (count - 1) / 2.0) * spacing for i in range(count)]
    )
    ticks = m.VGroup()
    for off in offsets:
        c = mid + u * off
        ticks.add(
            m.Line(
                c - n * size,
                c + n * size,
                color=color,
                stroke_width=stroke_width,
            )
        )
    return ticks


def _make_caption_pill(
    *items: str | tuple[str, str] | m.Mobject,
    font_size: float = 23,
    math_font_size: float = 25,
    buff: float = 0.10,
    edge_buff: float = 0.90,
) -> m.VGroup:
    """建立明亮風格的底部教學字幕膠囊，並上移避免被播放器進度列遮擋。"""
    parts: list[m.Mobject] = []
    for item in items:
        if isinstance(item, m.Mobject):
            parts.append(item)
        elif isinstance(item, tuple) and len(item) == 2 and item[0] == "math":
            mt = m.MathTex(item[1], font_size=math_font_size, color=TEXT_DARK)
            parts.append(mt)
        else:
            parts.append(
                m.Text(
                    str(item),
                    font=CHINESE_FONT,
                    font_size=font_size,
                    color=TEXT_DARK,
                )
            )
    content = m.VGroup(*parts).arrange(m.RIGHT, buff=buff)
    bg = m.RoundedRectangle(
        width=content.width + 0.56,
        height=max(content.height + 0.28, 0.62),
        corner_radius=0.14,
        fill_color=PANEL_BG,
        fill_opacity=0.94,
        stroke_color=PANEL_BORDER,
        stroke_width=1.4,
    )
    pill = m.VGroup(bg, content)
    content.move_to(bg.get_center())
    pill.to_edge(m.DOWN, buff=edge_buff)
    return pill


def _make_header(section: str, badge: str = "三角形重心證明") -> m.VGroup:
    """建立頂部明亮風格標題列。"""
    accent = m.RoundedRectangle(
        width=0.10,
        height=0.42,
        corner_radius=0.05,
        fill_color=TRI_RED,
        fill_opacity=1.0,
        stroke_width=0,
    )
    title = m.Text(section, font=CHINESE_FONT, font_size=26, color=TEXT_DARK)
    left = m.VGroup(accent, title).arrange(m.RIGHT, buff=0.18)
    left.to_edge(m.LEFT, buff=0.55).to_edge(m.UP, buff=0.32)

    badge_txt = m.Text(badge, font=CHINESE_FONT, font_size=17, color=TEXT_MUTED)
    badge_bg = m.RoundedRectangle(
        width=badge_txt.width + 0.36,
        height=0.40,
        corner_radius=0.12,
        fill_color="#EEF2F6",
        fill_opacity=1.0,
        stroke_color=PANEL_BORDER,
        stroke_width=1.0,
    )
    badge_grp = m.VGroup(badge_bg, badge_txt)
    badge_txt.move_to(badge_bg.get_center())
    badge_grp.to_edge(m.RIGHT, buff=0.55).to_edge(m.UP, buff=0.33)

    divider = m.Line(
        np.array([-6.55, 3.12, 0.0]),
        np.array([6.55, 3.12, 0.0]),
        color="#E2E8F0",
        stroke_width=1.4,
    )
    return m.VGroup(left, badge_grp, divider)


def _side_bracket_with_label(
    p1: np.ndarray,
    p2: np.ndarray,
    side_sign: float,
    label_tex: str,
    color: str,
    offset: float = 0.24,
    tick_len: float = 0.10,
) -> m.VGroup:
    """沿線段 p1-p2 的法向量方向繪製簡潔量測括號與文字標籤。"""
    d = p2 - p1
    u = d / float(np.linalg.norm(d))
    n = np.array([-u[1], u[0], 0.0]) * side_sign
    a = p1 + n * offset
    b = p2 + n * offset
    bar = m.VMobject().set_points_as_corners(
        [a - n * tick_len, a, b, b - n * tick_len]
    )
    bar.set_stroke(color, 2.6)
    lbl = m.MathTex(label_tex, font_size=28, color=color)
    lbl.move_to((a + b) * 0.5 + n * 0.28)
    halo = m.BackgroundRectangle(lbl, color=BG_COLOR, fill_opacity=0.88, buff=0.05)
    return m.VGroup(bar, halo, lbl)


def _halo_label(tex: str, font_size: float, color: str) -> m.VGroup:
    """建立帶有淺底光暈的數學標籤，避免被輔助線干擾。"""
    lbl = m.MathTex(tex, font_size=font_size, color=color)
    halo = m.BackgroundRectangle(lbl, color=BG_COLOR, fill_opacity=0.88, buff=0.045)
    return m.VGroup(halo, lbl)


class CentroidParallelogram(m.Scene):
    """三角形重心與 2:1 中線分割比例（平行線網格證明）."""

    voice = _RobustYunJheVoice(rate="+15%")

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.camera.background_color = BG_COLOR
        self._current_caption: m.VGroup | None = None

    def _say_caption(
        self,
        spoken: str,
        new_cap: m.VGroup,
        *anims: m.Animation,
        run_time: float = 0.55,
    ) -> None:
        """語音與正常速度動畫同時開始，只在分鏡末端補上尚餘語音時間（絕不放慢動畫）。"""
        from pathlib import Path

        cache_dir = Path(__file__).resolve().parent / "voice"
        assert self.voice is not None
        tts_text = _fix_letter_pronunciation(spoken)
        speech = m.voices.cached(self.voice, tts_text, cache_dir)
        audio_end = self.time + speech.duration
        self.add_sound(speech)
        self.add_subcaption(spoken, duration=speech.duration)

        cap_anims: list[m.Animation] = [
            m.FadeIn(new_cap, shift=m.UP * 0.08, run_time=0.35)
        ]
        if self._current_caption is not None:
            cap_anims.append(
                m.FadeOut(self._current_caption, shift=m.DOWN * 0.08, run_time=0.35)
            )
        self._current_caption = new_cap

        if anims:
            self.play(
                m.AnimationGroup(*anims, run_time=run_time),
                *cap_anims,
                run_time=run_time,
            )
        else:
            self.play(*cap_anims, run_time=0.35)

        remaining = audio_end - self.time
        if remaining > 0.0:
            self.wait(remaining)

    def construct(self) -> None:
        # ── 基礎幾何座標（依 PPTX 原比例，置中略偏上以預留字幕安全空間）──
        G = np.array([0.00, 0.20, 0.0])
        vec_a = np.array([0.39, 1.58, 0.0])
        vec_b = np.array([-2.11, -0.79, 0.0])
        vec_c = -(vec_a + vec_b)  # (1.72, -0.79, 0.0)，確保 G 為精確重心

        A = G + vec_a
        B = G + vec_b
        C = G + vec_c

        # 三邊中點
        Ma = (B + C) * 0.5  # G - 0.5 * vec_a
        Mb = (A + C) * 0.5  # G - 0.5 * vec_b
        Mc = (A + B) * 0.5  # G - 0.5 * vec_c

        # 三個對稱擴張頂點（平行四邊形外頂點）
        Dc = G + vec_a + vec_b  # = -vec_c + G
        Db = G + vec_a + vec_c  # = -vec_b + G
        Da = G + vec_b + vec_c  # = -vec_a + G

        # 其他網格頂點（用於全等小三角形）
        P_ab_top = A - vec_b           # A + (-b)
        P_cb_low = C - vec_a           # C - a
        P_ba_low = B - vec_a           # B - a
        P_a_up_c = A - vec_c           # A + a + b

        # ── 頂部標題列 ──
        header1 = _make_header("先備知識｜平行線網格與平行四邊形")
        self.play(m.FadeIn(header1, shift=m.DOWN * 0.12), run_time=0.6)

        # ── 步驟 1：呈現 △ABC ──
        tri_abc = m.Polygon(
            A, B, C,
            stroke_color=TRI_RED,
            stroke_width=3.2,
            fill_color=TRI_RED,
            fill_opacity=0.04,
        )
        lbl_A = _halo_label("A", 30, TEXT_DARK).next_to(A, m.UP, buff=0.14)
        lbl_B = _halo_label("B", 30, TEXT_DARK).next_to(B, m.DL, buff=0.12)
        lbl_C = _halo_label("C", 30, TEXT_DARK).next_to(C, m.DR, buff=0.12)
        labels_abc = m.VGroup(lbl_A, lbl_B, lbl_C)

        cap = _make_caption_pill("給定任意三角形", ("math", "ABC"))
        self._say_caption(
            "給定任意三角形 A B C。",
            cap, m.Create(tri_abc), m.FadeIn(labels_abc), run_time=1.1,
        )
        self.wait(0.35)

        # ── 步驟 2–3：第一組平行線（平行中線 AM_a，海洋藍）──
        dot_Ma = m.Dot(Ma, radius=0.065, color=FAM_A_COLOR)
        line_a_A = _line_through(A, vec_a, 3.6, 0.9, FAM_A_COLOR, stroke_width=2.4)
        line_a_B = _line_through(B, vec_a, 1.5, 2.8, FAM_A_COLOR, stroke_width=2.1)
        line_a_C = _line_through(C, vec_a, 1.5, 2.8, FAM_A_COLOR, stroke_width=2.1)
        fam_a = m.VGroup(line_a_A, line_a_B, line_a_C)

        cap = _make_caption_pill("過頂點", ("math", "A"), "與對邊", ("math", "BC"), "中點作中線並延伸")
        self._say_caption(
            "首先，過頂點 A 與對邊 B C 的中點作中線，並延伸成直線。",
            cap, m.FadeIn(dot_Ma), m.Create(line_a_A), run_time=1.0,
        )
        self.wait(0.30)

        cap = _make_caption_pill("再分別過", ("math", r"B, C"), "作出與此中線平行的直線")
        self._say_caption(
            "接著分別過 B、C 兩點，作出與這條中線平行的直線。",
            cap, m.Create(line_a_B), m.Create(line_a_C), run_time=1.1,
        )
        self.wait(0.35)

        # ── 步驟 4–5：第二組平行線（平行中線 BM_b，翡翠綠），先淡化藍線 ──
        dot_Mb = m.Dot(Mb, radius=0.065, color=FAM_B_COLOR)
        line_b_B = _line_through(B, vec_b, 4.7, 0.8, FAM_B_COLOR, stroke_width=2.4)
        line_b_A = _line_through(A, vec_b, 2.4, 2.6, FAM_B_COLOR, stroke_width=2.1)
        line_b_C = _line_through(C, vec_b, 0.8, 4.4, FAM_B_COLOR, stroke_width=2.1)
        fam_b = m.VGroup(line_b_B, line_b_A, line_b_C)

        cap = _make_caption_pill("同理，過頂點", ("math", "B"), "與對邊", ("math", "AC"), "中點作中線並延伸")
        self._say_caption(
            "同理，過頂點 B 與對邊 A C 的中點作中線並延伸。",
            cap,
            fam_a.animate.set_stroke(opacity=0.22),
            dot_Ma.animate.set_opacity(0.30),
            m.FadeIn(dot_Mb),
            m.Create(line_b_B),
            run_time=1.0,
        )
        self.wait(0.30)

        cap = _make_caption_pill("分別過", ("math", r"A, C"), "作出與此中線平行的直線")
        self._say_caption(
            "再分別過 A、C 兩點，作出與這條中線平行的直線。",
            cap, m.Create(line_b_A), m.Create(line_b_C), run_time=1.1,
        )
        self.wait(0.35)

        # ── 步驟 5.5（0:11 重點拍）：呈現兩組平行線構成的全等平行四邊形網格，並說明三中線共點於 G ──
        dot_G = m.Dot(G, radius=0.078, color=CENTROID_GREEN)
        lbl_G = _halo_label("G", 27, CENTROID_GREEN).next_to(G, m.DR, buff=0.10)

        unit_paras = m.VGroup(
            m.Polygon(Dc, A, G, B),
            m.Polygon(A, P_ab_top, Db, G),
            m.Polygon(B, G, Da, P_ba_low),
            m.Polygon(G, Db, C, Da),
        )
        for up in unit_paras:
            up.set_fill(GRID_PARA_FILL, opacity=0.22)
            up.set_stroke(GRID_PARA_STROKE, width=1.8, opacity=0.75)

        cap = _make_caption_pill("這兩組平行線構成全等的平行四邊形網格，兩中線交於", ("math", "G"))
        self._say_caption(
            "這兩組平行線構成全等的平行四邊形網格，兩條中線交於 G 點。",
            cap,
            fam_a.animate.set_stroke(opacity=0.45),
            fam_b.animate.set_stroke(opacity=0.45),
            m.LaggedStart(*[m.FadeIn(up) for up in unit_paras], lag_ratio=0.10),
            m.FadeIn(dot_G),
            m.FadeIn(lbl_G),
            run_time=1.2,
        )
        self.wait(0.45)

        # ── 步驟 6–7：第三組平行線（平行中線 CM_c，琥珀橘）──
        dot_Mc = m.Dot(Mc, radius=0.065, color=FAM_C_COLOR)
        line_c_C = _line_through(C, vec_c, 4.6, 0.8, FAM_C_COLOR, stroke_width=2.6)
        line_c_A = _line_through(A, vec_c, 2.5, 2.5, FAM_C_COLOR, stroke_width=2.1)
        line_c_B = _line_through(B, vec_c, 0.8, 4.2, FAM_C_COLOR, stroke_width=2.1)
        fam_c = m.VGroup(line_c_C, line_c_A, line_c_B)

        cap = _make_caption_pill("在全等平行四邊形網格中，過", ("math", "C"), "的對角線恰好通過交點", ("math", "G"), "與", ("math", "AB"), "中點")
        self._say_caption(
            "在全等平行四邊形網格中，過 C 點的對角線恰好會通過交點 G 與 A B 的中點。",
            cap,
            fam_a.animate.set_stroke(opacity=0.22),
            fam_b.animate.set_stroke(opacity=0.22),
            dot_Mb.animate.set_opacity(0.30),
            unit_paras.animate.set_fill(opacity=0.10).set_stroke(opacity=0.30),
            m.FadeIn(dot_Mc),
            m.Create(line_c_C),
            run_time=1.2,
        )
        self.wait(0.40)

        cap = _make_caption_pill("三條中線共點於重心", ("math", "G"), "；再過", ("math", r"A, B"), "作與其平行的直線")
        self._say_caption(
            "因此三條中線共點於重心 G。再分別過 A、B 兩點，作出與它平行的直線。",
            cap, m.Create(line_c_A), m.Create(line_c_B), run_time=1.1,
        )
        self.wait(0.35)

        # ── 步驟 8–9：顯示三組平行線將平行四邊形網格切割成黃、藍兩組全等三角形 ──
        all_grid = m.VGroup(fam_a, fam_b, fam_c)
        # 區分「三個核心平行四邊形內的 6 個黃藍三角形」與「外側 4 個黃藍三角形」
        y_tri_c = m.Polygon(Dc, A, G)
        y_tri_b = m.Polygon(G, Db, C)
        y_tri_a = m.Polygon(B, G, Da)
        y_tri_outer1 = m.Polygon(A, P_ab_top, Db)
        y_tri_outer2 = m.Polygon(Da, C, P_cb_low)
        yellow_tris = m.VGroup(y_tri_outer1, y_tri_c, y_tri_b, y_tri_outer2, y_tri_a)
        for t in yellow_tris:
            t.set_fill(TILE_YELLOW_FILL, opacity=0.58)
            t.set_stroke(TILE_YELLOW_STROKE, width=1.4, opacity=0.85)

        b_tri_c = m.Polygon(B, Dc, G)
        b_tri_b = m.Polygon(G, A, Db)
        b_tri_a = m.Polygon(Da, G, C)
        b_tri_outer1 = m.Polygon(Dc, P_a_up_c, A)
        b_tri_outer2 = m.Polygon(P_ba_low, B, Da)
        blue_tris = m.VGroup(b_tri_outer1, b_tri_b, b_tri_c, b_tri_a, b_tri_outer2)
        for t in blue_tris:
            t.set_fill(TILE_BLUE_FILL, opacity=0.55)
            t.set_stroke(TILE_BLUE_STROKE, width=1.4, opacity=0.85)

        outer_tiles = m.VGroup(y_tri_outer1, y_tri_outer2, b_tri_outer1, b_tri_outer2)
        inner_tiles = m.VGroup(y_tri_c, b_tri_c, y_tri_b, b_tri_b, y_tri_a, b_tri_a)

        cap = _make_caption_pill("所有平行線將網格分割成黃色與藍色兩組全等三角形")
        self._say_caption(
            "所有平行線將網格分割成黃色與藍色兩組全等三角形。",
            cap,
            m.FadeOut(unit_paras),
            fam_c.animate.set_stroke(opacity=0.22),
            dot_Mc.animate.set_opacity(0.30),
            m.LaggedStart(*[m.FadeIn(t) for t in yellow_tris], lag_ratio=0.10),
            run_time=1.2,
        )
        self.wait(0.35)

        cap = _make_caption_pill("每個黃色三角形與每個藍色三角形皆全等，面積相同")
        self._say_caption(
            "每個黃色三角形與每個藍色三角形都彼此全等，面積相同。",
            cap,
            yellow_tris.animate.set_fill(opacity=0.38).set_stroke(opacity=0.65),
            m.LaggedStart(*[m.FadeIn(t) for t in blue_tris], lag_ratio=0.10),
            run_time=1.2,
        )
        self.wait(0.40)

        # ── 步驟 10–15（0:30 重點拍）：保留三個平行四邊形，指出皆由等面積黃藍三角形組成，推出三小三角形等面積 ──
        lbl_D1_p1 = _halo_label("D_1", 23, PARA1_STROKE).next_to(Dc, m.UL, buff=0.08)
        lbl_D2_p1 = _halo_label("D_2", 23, PARA2_STROKE).next_to(Db, m.UR, buff=0.08)
        lbl_D3_p1 = _halo_label("D_3", 23, PARA3_STROKE).next_to(Da, m.DOWN, buff=0.09)

        para_c = m.Polygon(
            Dc, A, G, B,
            fill_opacity=0.0,
            stroke_color=PARA1_STROKE, stroke_width=3.6,
        )
        para_b = m.Polygon(
            G, A, Db, C,
            fill_opacity=0.0,
            stroke_color=PARA2_STROKE, stroke_width=3.6,
        )
        para_a = m.Polygon(
            B, G, C, Da,
            fill_opacity=0.0,
            stroke_color=PARA3_STROKE, stroke_width=3.6,
        )

        cap = _make_caption_pill("三個平行四邊形皆由兩個全等三角形組成，因此面積相等")
        self._say_caption(
            "這三個平行四邊形，各自都由一個黃色與一個藍色全等三角形組成，因此面積相等。",
            cap,
            m.FadeOut(outer_tiles),
            all_grid.animate.set_stroke(opacity=0.14),
            inner_tiles.animate.set_fill(opacity=0.15).set_stroke(opacity=0.28),
            m.Succession(
                m.AnimationGroup(m.Create(para_c), m.FadeIn(lbl_D1_p1), dot_Mc.animate.set_opacity(1.0), run_time=0.65),
                m.AnimationGroup(m.Create(para_b), m.FadeIn(lbl_D2_p1), dot_Mb.animate.set_opacity(1.0), run_time=0.65),
                m.AnimationGroup(m.Create(para_a), m.FadeIn(lbl_D3_p1), dot_Ma.animate.set_opacity(1.0), run_time=0.65),
            ),
            run_time=2.5,
        )
        self.wait(0.45)

        # 對角線 AB、AC、BC 各將三個等面積平行四邊形平分 → △ABG = △ACG = △BCG
        sub_abg = m.Polygon(A, B, G, fill_color=PARA1_FILL, fill_opacity=0.38, stroke_color=PARA1_STROKE, stroke_width=2.6)
        sub_acg = m.Polygon(A, C, G, fill_color=PARA2_FILL, fill_opacity=0.38, stroke_color=PARA2_STROKE, stroke_width=2.6)
        sub_bcg = m.Polygon(B, C, G, fill_color=PARA3_FILL, fill_opacity=0.38, stroke_color=PARA3_STROKE, stroke_width=2.6)
        sub_tris = m.VGroup(sub_abg, sub_acg, sub_bcg)

        med_a = m.Line(A, Ma, color=TEXT_MUTED, stroke_width=2.2)
        med_b = m.Line(B, Mb, color=TEXT_MUTED, stroke_width=2.2)
        med_c = m.Line(C, Mc, color=TEXT_MUTED, stroke_width=2.2)
        medians = m.VGroup(med_a, med_b, med_c)

        cap = _make_caption_pill(
            "各對角線平分平行四邊形，故",
            ("math", r"\triangle ABG = \triangle ACG = \triangle BCG"),
            "（面積相等）",
        )
        self._say_caption(
            "各條對角線會平分平行四邊形，所以三角形 A B G、A C G 與 B C G 的面積完全相等。",
            cap,
            inner_tiles.animate.set_fill(opacity=0.14).set_stroke(opacity=0.25),
            para_c.animate.set_stroke(opacity=0.45),
            para_b.animate.set_stroke(opacity=0.45),
            para_a.animate.set_stroke(opacity=0.45),
            m.FadeIn(sub_tris),
            run_time=1.2,
        )
        self.wait(0.45)

        # 收合等面積著色，切入中線分割比例證明
        self.play(
            m.FadeOut(inner_tiles),
            m.FadeOut(sub_tris),
            m.FadeOut(para_c),
            m.FadeOut(para_b),
            m.FadeOut(para_a),
            m.FadeOut(lbl_D1_p1),
            m.FadeOut(lbl_D2_p1),
            m.FadeOut(lbl_D3_p1),
            m.Create(medians),
            run_time=0.8,
        )

        # ══════════════════════════════════════════════════════════
        # Part 2：中線分割比例 = 2 : 1（對應 PPTX Slides 16–23）
        # ══════════════════════════════════════════════════════════
        header2 = _make_header("中線分割比例 = 2 : 1")
        shift_left = m.LEFT * 2.45

        # 群組所有幾何物件，平滑左移以騰出右側推導卡片空間
        diagram_group = m.VGroup(
            all_grid, tri_abc, labels_abc, medians,
            dot_Ma, dot_Mb, dot_Mc, dot_G, lbl_G,
        )

        cap = _make_caption_pill("接著證明重心", ("math", "G"), "將每條中線分成", ("math", "2:1"))
        self._say_caption(
            "接下來證明，重心 G 會將每條中線分成二比一。",
            cap,
            m.FadeOut(header1, shift=m.UP * 0.10),
            m.FadeIn(header2, shift=m.DOWN * 0.10),
            diagram_group.animate.shift(shift_left),
            all_grid.animate.set_stroke(opacity=0.14),
            medians.animate.set_stroke(opacity=0.35),
            run_time=1.1,
        )
        self.wait(0.35)

        # 重新計算左移後的座標
        G_s = G + shift_left
        A_s = A + shift_left
        B_s = B + shift_left
        C_s = C + shift_left
        Ma_s = Ma + shift_left
        Mb_s = Mb + shift_left
        Mc_s = Mc + shift_left
        Dc_s = Dc + shift_left
        Db_s = Db + shift_left
        Da_s = Da + shift_left

        # ── Slide 17：相鄰的兩個平行四邊形 D_1 AGB 與 GD_2 CD_3 ──
        p_left = m.Polygon(
            Dc_s, A_s, G_s, B_s,
            fill_color=PARA1_FILL, fill_opacity=0.28,
            stroke_color=PARA1_STROKE, stroke_width=2.8,
        )
        p_right = m.Polygon(
            G_s, Db_s, C_s, Da_s,
            fill_color=PARA2_FILL, fill_opacity=0.28,
            stroke_color=PARA2_STROKE, stroke_width=2.8,
        )
        lbl_Dc = _halo_label("D_1", 23, PARA1_STROKE).next_to(Dc_s, m.UL, buff=0.09)
        lbl_Db = _halo_label("D_2", 23, PARA2_STROKE).next_to(Db_s, m.UP, buff=0.10)
        lbl_Da = _halo_label("D_3", 23, PARA2_STROKE).next_to(Da_s, m.DOWN, buff=0.10)
        lbl_Mc = _halo_label("M", 22, TEXT_DARK).next_to(Mc_s, m.UP, buff=0.16)

        # 右側推導板（簡潔卡片，加寬以容納完整結論）
        panel_bg = m.RoundedRectangle(
            width=5.05,
            height=3.85,
            corner_radius=0.18,
            fill_color=PANEL_BG,
            fill_opacity=0.96,
            stroke_color=PANEL_BORDER,
            stroke_width=1.5,
        ).move_to(np.array([4.10, 0.25, 0.0]))
        panel_title = m.Text(
            "利用平行四邊形對角線互相平分",
            font=CHINESE_FONT,
            font_size=20,
            color=TEXT_DARK,
        ).next_to(panel_bg.get_top(), m.DOWN, buff=0.30)
        panel_div = m.Line(
            panel_bg.get_left() + np.array([0.32, 1.18, 0.0]),
            panel_bg.get_right() + np.array([-0.32, 1.18, 0.0]),
            color="#E2E8F0",
            stroke_width=1.4,
        )
        panel_frame = m.VGroup(panel_bg, panel_title, panel_div)

        cap = _make_caption_pill(
            "觀察兩個相鄰的平行四邊形：",
            ("math", "D_1AGB"),
            "與",
            ("math", "GD_2CD_3"),
        )
        self._say_caption(
            "觀察這兩個相鄰的平行四邊形，D1 A G B 與 G D2 C D3。",
            cap,
            m.FadeIn(p_left),
            m.FadeIn(p_right),
            m.FadeIn(lbl_Dc),
            m.FadeIn(lbl_Db),
            m.FadeIn(lbl_Da),
            m.FadeIn(lbl_Mc),
            m.FadeIn(panel_frame, shift=m.LEFT * 0.15),
            run_time=1.1,
        )
        self.wait(0.40)

        # ── Slide 18–20：共線且等長的 D_1 G = GC（粉紅強調 + 單刻痕）──
        seg_D1G = m.Line(Dc_s, G_s, color=EQUAL_PINK, stroke_width=5.2)
        seg_GC = m.Line(G_s, C_s, color=EQUAL_PINK, stroke_width=5.2)
        tick_D1G = _tick_mark(Dc_s, G_s, count=1, size=0.14, color=EQUAL_PINK, stroke_width=3.2)
        tick_GC = _tick_mark(G_s, C_s, count=1, size=0.14, color=EQUAL_PINK, stroke_width=3.2)

        step1_txt = m.VGroup(
            m.Text("① 網格中對應邊等長", font=CHINESE_FONT, font_size=18, color=TEXT_MUTED),
            m.MathTex(r"\overline{D_1 G} = \overline{GC}", font_size=30, color=EQUAL_PINK),
        ).arrange(m.DOWN, buff=0.10, aligned_edge=m.LEFT)
        step1_txt.move_to(np.array([4.10, 0.72, 0.0]))

        cap = _make_caption_pill("在平行線網格中，", ("math", r"\overline{D_1 G}"), "與", ("math", r"\overline{GC}"), "共線且等長")
        self._say_caption(
            "在平行線網格中，線段 D1 G 與線段 G C 共線而且等長。",
            cap,
            m.Create(seg_D1G),
            m.Create(seg_GC),
            m.FadeIn(tick_D1G),
            m.FadeIn(tick_GC),
            m.FadeIn(step1_txt, shift=m.UP * 0.08),
            run_time=1.2,
        )
        self.wait(0.40)

        # ── Slide 21–22：對角線互相平分 D_1 M = MG ──
        diag_AB_s = m.Line(A_s, B_s, color=PARA1_STROKE, stroke_width=3.2)
        tick_D1M = _tick_mark(Dc_s, Mc_s, count=2, size=0.13, spacing=0.07, color=CENTROID_GREEN, stroke_width=2.8)
        tick_MG = _tick_mark(Mc_s, G_s, count=2, size=0.13, spacing=0.07, color=CENTROID_GREEN, stroke_width=2.8)

        step2_txt = m.VGroup(
            m.Text("② 平行四邊形對角線互相平分", font=CHINESE_FONT, font_size=18, color=TEXT_MUTED),
            m.MathTex(r"\overline{D_1 M} = \overline{MG} = \tfrac{1}{2}\overline{D_1 G}", font_size=26, color=PARA1_STROKE),
        ).arrange(m.DOWN, buff=0.10, aligned_edge=m.LEFT)
        step2_txt.move_to(np.array([4.10, -0.22, 0.0]))

        cap = _make_caption_pill(
            "平行四邊形",
            ("math", "D_1AGB"),
            "的對角線互相平分於",
            ("math", "M"),
        )
        self._say_caption(
            "而平行四邊形 D1 A G B 的對角線，會互相平分於 M 點。",
            cap,
            p_right.animate.set_fill(opacity=0.06).set_stroke(opacity=0.22),
            lbl_Db.animate.set_opacity(0.35),
            lbl_Da.animate.set_opacity(0.35),
            m.Create(diag_AB_s),
            m.FadeIn(tick_D1M),
            m.FadeIn(tick_MG),
            m.FadeIn(step2_txt, shift=m.UP * 0.08),
            run_time=1.2,
        )
        self.wait(0.40)

        # ── Slide 23：突顯 CG : GM = 2 : 1 ──
        seg_GM = m.Line(Mc_s, G_s, color=RATIO_SHORT, stroke_width=7.0)
        seg_CG = m.Line(G_s, C_s, color=RATIO_LONG, stroke_width=7.0)

        br_GM = _side_bracket_with_label(Mc_s, G_s, side_sign=1.0, label_tex="1", color=RATIO_SHORT, offset=0.22)
        br_CG = _side_bracket_with_label(G_s, C_s, side_sign=1.0, label_tex="2", color=RATIO_LONG, offset=0.22)

        step3_eq = m.MathTex(r"\overline{CG} : \overline{GM} = 2 : 1", font_size=30, color=TRI_RED)
        step3_box = m.SurroundingRectangle(
            step3_eq,
            color=TRI_RED,
            fill_color="#FEF2F2",
            fill_opacity=0.95,
            buff=0.14,
            corner_radius=0.08,
            stroke_width=2.0,
        )
        step3_grp = m.VGroup(step3_box, step3_eq).move_to(np.array([4.10, -1.16, 0.0]))

        cap = _make_caption_pill(
            "因此",
            ("math", r"\overline{CG} : \overline{GM} = 2 : 1"),
        )
        self._say_caption(
            "因此，線段 C G 比線段 G M，等於二比一。",
            cap,
            p_left.animate.set_fill(opacity=0.08).set_stroke(opacity=0.22),
            m.FadeOut(seg_D1G),
            m.FadeOut(seg_GC),
            m.FadeOut(tick_D1G),
            m.FadeOut(tick_GC),
            m.FadeOut(diag_AB_s),
            m.FadeOut(tick_D1M),
            m.FadeOut(tick_MG),
            m.Create(seg_GM),
            m.Create(seg_CG),
            m.FadeIn(br_GM),
            m.FadeIn(br_CG),
            m.FadeIn(step3_grp, scale=0.94),
            run_time=1.3,
        )
        self.wait(0.50)

        # ── 結論推廣：三條中線以不同顏色標示，2 的那段加粗並以三等分標記呈現（不標數字）──
        med_a_2 = m.Line(A_s, G_s, color=FAM_A_COLOR, stroke_width=6.4)
        med_a_1 = m.Line(G_s, Ma_s, color=FAM_A_COLOR, stroke_width=2.6)
        med_b_2 = m.Line(B_s, G_s, color=FAM_B_COLOR, stroke_width=6.4)
        med_b_1 = m.Line(G_s, Mb_s, color=FAM_B_COLOR, stroke_width=2.6)
        med_c_2 = m.Line(C_s, G_s, color=FAM_C_COLOR, stroke_width=6.4)
        med_c_1 = m.Line(G_s, Mc_s, color=FAM_C_COLOR, stroke_width=2.6)

        # 三等分標記：三條中線各自使用不同刻痕數量（1 撇 / 2 撇 / 3 撇），避免誤以為九段等長
        def _trisection_marks(
            v: np.ndarray,
            g: np.ndarray,
            mid: np.ndarray,
            color: str,
            tick_count: int,
        ) -> m.VGroup:
            p_third = (v + g) * 0.5  # 頂點到 G 的中點（即整條中線的 1/3 處）
            div_dot = m.Dot(
                p_third,
                radius=0.055,
                fill_color=PANEL_BG,
                fill_opacity=1.0,
                stroke_color=color,
                stroke_width=2.4,
            )
            t1 = _tick_mark(v, p_third, count=tick_count, size=0.11, spacing=0.065, color=color, stroke_width=2.4)
            t2 = _tick_mark(p_third, g, count=tick_count, size=0.11, spacing=0.065, color=color, stroke_width=2.4)
            t3 = _tick_mark(g, mid, count=tick_count, size=0.11, spacing=0.065, color=color, stroke_width=2.4)
            return m.VGroup(t1, t2, t3, div_dot)

        trisect_marks = m.VGroup(
            _trisection_marks(A_s, G_s, Ma_s, FAM_A_COLOR, tick_count=1),
            _trisection_marks(B_s, G_s, Mb_s, FAM_B_COLOR, tick_count=2),
            _trisection_marks(C_s, G_s, Mc_s, FAM_C_COLOR, tick_count=3),
        )

        final_eq = m.MathTex(
            r"\overline{AG}:\overline{GM_a} = \overline{BG}:\overline{GM_b} = \overline{CG}:\overline{GM_c} = 2:1",
            font_size=21,
            color=TEXT_DARK,
        )
        final_box = m.SurroundingRectangle(
            final_eq,
            color=CENTROID_GREEN,
            fill_color="#ECFDF5",
            fill_opacity=0.95,
            buff=0.16,
            corner_radius=0.10,
            stroke_width=2.0,
        )
        final_grp = m.VGroup(final_box, final_eq).move_to(np.array([4.10, -0.05, 0.0]))
        final_heading = m.Text(
            "三角形重心性質",
            font=CHINESE_FONT,
            font_size=22,
            color=CENTROID_GREEN,
        ).next_to(panel_bg.get_top(), m.DOWN, buff=0.68)
        final_sub = m.Text(
            "重心將每條中線依頂點到中點分成 2 : 1",
            font=CHINESE_FONT,
            font_size=17,
            color=TEXT_MUTED,
        ).next_to(final_grp, m.DOWN, buff=0.35)

        # 補上 M_a, M_b, M_c 標籤
        lbl_Ma = _halo_label("M_a", 21, TEXT_DARK).next_to(Ma_s, m.DOWN, buff=0.11)
        lbl_Mb = _halo_label("M_b", 21, TEXT_DARK).next_to(Mb_s, m.UR, buff=0.09)
        lbl_Mc_new = _halo_label("M_c", 21, TEXT_DARK).next_to(Mc_s, m.UL, buff=0.09)

        cap = _make_caption_pill("同理，三角形重心將三條中線皆分成", ("math", "2:1"))
        self._say_caption(
            "同理，三角形的重心，會將三條中線都依頂點到中點分成二比一。",
            cap,
            m.FadeOut(p_left),
            m.FadeOut(p_right),
            m.FadeOut(lbl_Dc),
            m.FadeOut(lbl_Db),
            m.FadeOut(lbl_Da),
            m.FadeOut(lbl_Mc),
            m.FadeOut(seg_GM),
            m.FadeOut(seg_CG),
            m.FadeOut(br_GM),
            m.FadeOut(br_CG),
            m.FadeOut(step1_txt),
            m.FadeOut(step2_txt),
            m.FadeOut(step3_grp),
            m.FadeOut(panel_title),
            m.FadeOut(panel_div),
            m.FadeOut(all_grid),
            m.FadeOut(medians),
            m.Create(med_a_2),
            m.Create(med_a_1),
            m.Create(med_b_2),
            m.Create(med_b_1),
            m.Create(med_c_2),
            m.Create(med_c_1),
            m.FadeIn(trisect_marks),
            m.FadeIn(lbl_Ma),
            m.FadeIn(lbl_Mb),
            m.FadeIn(lbl_Mc_new),
            m.FadeIn(final_heading),
            m.FadeIn(final_grp, scale=0.95),
            m.FadeIn(final_sub),
            run_time=1.3,
        )
        self.wait(1.2)

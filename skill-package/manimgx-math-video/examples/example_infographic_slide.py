"""現代科技卡片簡報與指令地圖風格範例（TWInfographicScene + Edge-TTS 台灣女聲）.

執行方式：
  ty check example_infographic_slide.py
  manimgx inspect example_infographic_slide.py
  manimgx render example_infographic_slide.py -r 1280x720 --fps 30
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import manimgx as m
from manimgx_tw_helper import (
    HsiaoChenVoice,
    SLIDE_ACCENT_CYAN,
    SLIDE_PALETTE,
    TWInfographicScene,
)


class TechInfographicSlide(TWInfographicScene):
    voice = HsiaoChenVoice()

    def construct(self) -> None:
        self.setup_slide_background(show_grid=False)

        hud = self.make_slide_hud("Git 指令地圖", "本機循環", step=1, total_steps=4)
        self.play(m.FadeIn(hud, shift=m.DOWN * 0.15), run_time=0.5)

        zones = [
            ("工作區", "Working Dir"),
            ("暫存區", "Staging Area"),
            ("本機儲存庫", "Local Repo"),
            ("遠端儲存庫", "Remote Repo"),
        ]
        cards = (
            m.VGroup(
                *[
                    self.make_zone_card(title, sub, accent_color=color, width=2.8, height=3.4)
                    for (title, sub), color in zip(zones, SLIDE_PALETTE)
                ]
            )
            .arrange(m.RIGHT, buff=0.45)
            .shift(m.DOWN * 0.15)
        )

        cap1 = self.make_caption("檔案在四個區域之間流動，構成完整的版本控制地圖")
        self.say(
            "檔案在四個區域之間流動，構成完整的版本控制地圖。",
            m.LaggedStart(*[m.FadeIn(c, shift=m.UP * 0.2) for c in cards], lag_ratio=0.12),
            m.FadeIn(cap1, shift=m.UP * 0.08),
        )

        arrow = m.Arrow(
            cards[0].get_right(),
            cards[1].get_left(),
            color=SLIDE_ACCENT_CYAN,
            buff=0.06,
            max_tip_length_to_length_ratio=0.35,
        )
        pill = self.make_code_pill("git add", accent_color=SLIDE_ACCENT_CYAN).next_to(
            cards[0], m.UP, buff=0.22
        ).align_to(arrow, m.LEFT).shift(m.LEFT * 0.4)
        cap2 = self.make_caption("使用 git add 將修改挑進暫存區")

        self.say(
            "首先使用 git add，將修改好的檔案挑進暫存區。",
            *self.focus_cards(cards, active_indices=[0, 1], dim_opacity=0.22),
            m.GrowArrow(arrow),
            m.FadeIn(pill, scale=0.9),
            m.FadeOut(cap1, shift=m.DOWN * 0.08),
            m.FadeIn(cap2, shift=m.UP * 0.08),
        )
        self.wait(0.8)

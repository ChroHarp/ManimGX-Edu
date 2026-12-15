"""2D 幾何推導範例（TWScene + Edge-TTS 台灣男聲）.

執行方式：
  ty check example_2d_geometry.py
  manimgx inspect example_2d_geometry.py
  manimgx render example_2d_geometry.py -r 1280x720 --fps 30
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import manimgx as m
import numpy as np
from manimgx_tw_helper import HsiaoChenVoice, TWScene


class GeometryConcept2D(TWScene):
    voice = HsiaoChenVoice()

    def construct(self) -> None:
        a = np.array([-2.2, -1.0, 0.0])
        b = np.array([2.2, -1.0, 0.0])
        c = np.array([2.2, 1.6, 0.0])

        tri = m.Polygon(a, b, c, color=m.BLUE, fill_opacity=0.35)
        right_angle = self.make_right_angle(b, a, c, size=0.28)
        lbl_a = m.MathTex("a").next_to(m.Line(a, b), m.DOWN, buff=0.2)
        lbl_b = m.MathTex("b").next_to(m.Line(b, c), m.RIGHT, buff=0.2)
        lbl_c = m.MathTex("c").move_to((a + c) / 2 + np.array([-0.28, 0.28, 0.0]))

        cap1 = self.make_caption("先考慮直角三角形，兩股長分別為", ("math", "a, b"))
        self.say(
            "先考慮一個直角三角形，兩股邊長分別為 a 和 b，斜邊為 c。",
            m.FadeIn(cap1, shift=m.UP * 0.08),
            m.Create(tri, run_time=1.2),
            m.Create(right_angle),
            m.FadeIn(lbl_a, lbl_b, lbl_c),
        )

        formula = m.MathTex("a^2 + b^2 = c^2").to_edge(m.UP, buff=0.55)
        box = m.SurroundingRectangle(formula, buff=0.18, color=m.YELLOW)
        cap2 = self.make_caption("由畢氏定理可得", ("math", "a^2 + b^2 = c^2"))

        self.begin_narration(
            "根據畢氏定理，兩股平方和等於斜邊的平方。",
            subtitle="根據畢氏定理，兩股平方和等於斜邊的平方。",
        )
        self.play(
            m.FadeOut(cap1, shift=m.DOWN * 0.08),
            m.FadeIn(cap2, shift=m.UP * 0.08),
            m.Write(formula, run_time=0.9),
            m.Create(box, run_time=0.6),
        )
        self.end_narration(extra_pad=0.4)

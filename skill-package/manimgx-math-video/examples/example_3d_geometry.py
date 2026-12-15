"""3D 空間幾何與 HUD 固定圖層範例（TWThreeDScene + Edge-TTS）.

執行方式：
  ty check example_3d_geometry.py
  manimgx inspect example_3d_geometry.py
  manimgx render example_3d_geometry.py -r 1280x720 --fps 30
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import manimgx as m
from manimgx_tw_helper import HsiaoYuVoice, TWThreeDScene


class GeometryConcept3D(TWThreeDScene):
    voice = HsiaoYuVoice(rate="+15%")

    def construct(self) -> None:
        self.set_camera_orientation(phi=65 * m.DEGREES, theta=-45 * m.DEGREES, zoom=0.92)

        cap1 = self.make_caption("先考慮一個邊長為", r"a", "的正方體")
        top_formula = self.make_top_formula(r"V = a^3", scale=1.05)
        cube = m.Cube(
            side_length=2.8,
            fill_color=m.BLUE_D,
            fill_opacity=0.48,
            stroke_color=m.BLUE_E,
            stroke_width=2.0,
        )

        lbl = m.MathTex(r"a^3").move_to([0, 0, 2.0])
        self.add_fixed_orientation_mobjects(lbl)

        self.say(
            "先考慮一個邊長為 a 的正方體，它的體積為 a 三方。",
            m.FadeIn(cap1),
            m.FadeIn(top_formula),
            m.DrawBorderThenFill(cube, run_time=1.4),
            m.FadeIn(lbl),
        )
        self.move_camera(theta=-15 * m.DEGREES, run_time=1.4)
        self.wait(0.6)

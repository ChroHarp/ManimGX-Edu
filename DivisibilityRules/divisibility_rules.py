import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import manimgx as m
from manimgx_tw_helper import CHINESE_FONT, HsiaoChenVoice, TWScene


class DivisibilityRules(TWScene):
    """國中因數檢定法的底層邏輯：從十進位到 1001 檢驗法。"""

    voice = HsiaoChenVoice(rate="+22%", pitch="+0Hz")

    def say_paced(
        self,
        text: str,
        *events: m.Animation | tuple[float, m.Animation],
    ) -> m.Speech:
        """播放旁白並讓動畫維持原速演繹，透過延遲時間對齊語音節奏。

        每個 event 可傳入：
        - `anim`：於句首 (0%) 立即以原速播放
        - `(ratio, anim)`：於語音進度 `ratio` (0.0~1.0) 時以原速觸發播放
        """
        speech = self.speech(text)
        parts: list[m.Animation] = [speech]
        for ev in events:
            if isinstance(ev, tuple):
                ratio, anim = ev
                delay = max(0.0, min(ratio, 0.92) * speech.duration)
                parts.append(
                    m.Succession(m.Wait(delay), anim) if delay > 0 else anim
                )
            else:
                parts.append(ev)
        self.play(m.AnimationGroup(*parts))
        return speech

    def make_header(self, text: str, color: m.ParsableManimColor = m.YELLOW) -> m.Text:
        return m.Text(text, font=CHINESE_FONT, font_size=32, color=color).to_edge(
            m.UP, buff=0.35
        )

    def make_badge(
        self,
        label: str,
        color: m.ParsableManimColor = m.BLUE_C,
        width: float = 1.05,
        height: float = 0.85,
        font_size: float = 34,
    ) -> m.VGroup:
        box = m.RoundedRectangle(
            corner_radius=0.14,
            width=width,
            height=height,
            color=color,
            stroke_width=2.5,
            fill_opacity=0.0,
        )
        txt = m.Text(label, font=CHINESE_FONT, font_size=font_size, color=color)
        txt.move_to(box.get_center())
        return m.VGroup(box, txt)

    def switch_header(
        self, old_header: m.Mobject | None, new_text: str, color: m.ParsableManimColor = m.YELLOW
    ) -> m.Text:
        new_header = self.make_header(new_text, color=color)
        if old_header is not None:
            self.play(m.FadeOut(old_header), m.FadeIn(new_header), run_time=0.35)
        else:
            self.play(m.FadeIn(new_header), run_time=0.35)
        return new_header

    def construct(self) -> None:
        # ==========================================================
        # 第一幕：開場破題 — 為什麼國中只教 2, 4, 5, 3, 9, 11？
        # ==========================================================
        header = self.make_header("國中課本的因數檢定法")
        known_nums = ["2", "4", "5", "3", "9", "11"]
        known_badges = m.VGroup(
            *[self.make_badge(n, color=m.BLUE_B) for n in known_nums]
        ).arrange(m.RIGHT, buff=0.32).move_to([0, 0.9, 0])

        mystery_nums = ["7", "13", "17", "27"]
        mystery_badges = m.VGroup(
            *[self.make_badge(n, color=m.GREY_B) for n in mystery_nums]
        ).arrange(m.RIGHT, buff=0.32).move_to([0, -0.55, 0])
        q_mark = m.Text("為什麼課本不教它們？", font=CHINESE_FONT, font_size=26, color=m.GREY_A)
        q_mark.next_to(mystery_badges, m.DOWN, buff=0.35)

        cap = self.make_caption("國中課本教了 2, 4, 5, 3, 9, 11，但 7 和 13 卻不見了？")
        self.current_caption = cap

        self.say_paced(
            "國中學因數與倍數時，課本總共只教了 2、4、5、3、9、11 這幾個數的檢定法。",
            (0.0, m.FadeIn(header, run_time=0.5)),
            (0.0, m.FadeIn(cap, shift=m.UP * 0.08, run_time=0.4)),
            (0.25, m.LaggedStart(*[m.FadeIn(b, scale=0.85) for b in known_badges], lag_ratio=0.12, run_time=1.4)),
        )

        cap2 = self.make_caption("背後原因其實跟「十進位系統」息息相關")
        self.say_paced(
            "你有沒有想過，為什麼偏偏是這幾個數字，而 7 跟 13 卻不見了？其實這跟我們使用的十進位系統有絕對的關係。",
            (0.0, m.FadeOut(cap, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap2, shift=m.UP * 0.08, run_time=0.35)),
            (0.15, m.LaggedStart(*[m.FadeIn(b) for b in mystery_badges], lag_ratio=0.1, run_time=1.0)),
            (0.45, m.FadeIn(q_mark, run_time=0.5)),
        )
        self.current_caption = cap2

        self.play(
            m.FadeOut(known_badges),
            m.FadeOut(mystery_badges),
            m.FadeOut(q_mark),
            run_time=0.35,
        )

        # ==========================================================
        # 第二幕：十進位的天生優勢 — 2^n 與 5^n 家族
        # ==========================================================
        header = self.switch_header(header, "一、十進位系統與 2ⁿ、5ⁿ 家族")

        expand_tex = m.MathTex(
            r"4325 = ",
            r"4 \times 1000 + 3 \times 100 + 2 \times 10",
            r" + ",
            r"5",
            font_size=38,
        ).move_to([0, 1.55, 0])
        expand_tex[1].set_color(m.GREEN_C)
        expand_tex[3].set_color(m.YELLOW)

        ten_factor = m.MathTex(r"10 = 2 \times 5", font_size=36, color=m.TEAL_B).move_to(
            [0, 0.72, 0]
        )

        cap = self.make_caption("前面各項都乘上 10 的次方，必為 2 和 5 的倍數，只需看末位")
        self.say_paced(
            "因為我們用的是十進位，任何數字展開來，除了個位數以外，每一項都乘上了 10 的次方。",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap, shift=m.UP * 0.08, run_time=0.35)),
            (0.2, m.Write(expand_tex, run_time=1.4)),
        )
        self.current_caption = cap

        front_line = m.Underline(expand_tex[1], color=m.GREEN_C, buff=0.08)
        last_line = m.Underline(expand_tex[3], color=m.YELLOW, buff=0.08)
        self.say_paced(
            "而 10 剛好等於 2 乘以 5，所以前面這些項通通能被 2 和 5 整除，判斷 2 和 5 就只需要看最後一位。",
            (0.08, m.FadeIn(ten_factor, run_time=0.6)),
            (0.35, m.Create(front_line, run_time=0.6)),
            (0.68, m.Create(last_line, run_time=0.5)),
        )

        ladder_rows = m.VGroup(
            m.MathTex(r"10^1 = 2 \times 5 \implies \text{看末 1 位：} 2,\; 5", font_size=30),
            m.MathTex(r"10^2 = 100 = 4 \times 25 \implies \text{看末 2 位：} 4,\; 25", font_size=30),
            m.MathTex(r"10^3 = 1000 = 8 \times 125 \implies \text{看末 3 位：} 8,\; 125", font_size=30),
        ).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.32).move_to([0, -0.85, 0])
        ladder_rows[0].set_color(m.BLUE_B)
        ladder_rows[1].set_color(m.TEAL_B)
        ladder_rows[2].set_color(m.GREEN_B)

        cap2 = self.make_caption("10ⁿ = 2ⁿ × 5ⁿ，因此 2ⁿ 與 5ⁿ 只要檢查末 n 位即可")
        self.say_paced(
            "同樣的道理，10 的平方是 100，等於 4 乘以 25，所以 4 跟 25 只要看末兩位；1000 等於 8 乘以 125，所以 8 跟 125 只要看末三位。2 和 5 的次方都能這樣一路類推下去！",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap2, shift=m.UP * 0.08, run_time=0.35)),
            (0.08, m.FadeIn(ladder_rows[0], shift=m.RIGHT * 0.15, run_time=0.6)),
            (0.28, m.FadeIn(ladder_rows[1], shift=m.RIGHT * 0.15, run_time=0.6)),
            (0.55, m.FadeIn(ladder_rows[2], shift=m.RIGHT * 0.15, run_time=0.6)),
        )
        self.current_caption = cap2

        self.play(
            m.FadeOut(expand_tex),
            m.FadeOut(ten_factor),
            m.FadeOut(front_line),
            m.FadeOut(last_line),
            m.FadeOut(ladder_rows),
            run_time=0.35,
        )

        # ==========================================================
        # 第三幕：除以 9 永遠餘 1 — 9 與 3 的祕密
        # ==========================================================
        header = self.switch_header(header, "二、除以 9 永遠餘 1：9 與 3 的祕密")

        pow9_group = m.VGroup(
            m.MathTex(r"10 = 9 + 1", font_size=34),
            m.MathTex(r"100 = 99 + 1", font_size=34),
            m.MathTex(r"1000 = 999 + 1", font_size=34),
        ).arrange(m.RIGHT, buff=0.65).move_to([0, 1.7, 0])
        pow9_group.set_color(m.BLUE_B)

        cap = self.make_caption("10 的任何次方除以 9 都餘 1")
        self.say_paced(
            "那 3 跟 9 又是怎麼來的呢？關鍵在於：10 除以 9 餘 1、100 除以 9 也餘 1，不管 10 的幾次方，除以 9 通通都餘 1！",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap, shift=m.UP * 0.08, run_time=0.35)),
            (0.25, m.Write(pow9_group[0], run_time=0.6)),
            (0.42, m.Write(pow9_group[1], run_time=0.6)),
            (0.62, m.Write(pow9_group[2], run_time=0.6)),
        )
        self.current_caption = cap

        num_split = m.MathTex(
            r"4527 = 4(999+1) + 5(99+1) + 2(9+1) + 7",
            font_size=34,
        ).move_to([0, 0.72, 0])

        num_reorg = m.MathTex(
            r"= \underbrace{(4\times 999 + 5\times 99 + 2\times 9)}_{9\text{ 的倍數}} + (4 + 5 + 2 + 7)",
            font_size=32,
        ).move_to([0, -0.25, 0])
        num_reorg.set_color_by_tex("9", m.GREY_B)

        digit_sum = m.MathTex(
            r"\text{餘數只看各位數總和：} 4 + 5 + 2 + 7 = 18",
            font_size=34,
            color=m.YELLOW,
        ).move_to([0, -1.25, 0])

        cap2 = self.make_caption("把 9 的倍數整塊抽掉，剩下的剛好就是各位數字總和")
        self.say_paced(
            "如果把 4527 拆開來看，999、99 和 9 都是 9 的倍數，直接消掉之後，剩下的餘數剛好就是每一位數字加起來：4 加 5 加 2 加 7。",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap2, shift=m.UP * 0.08, run_time=0.35)),
            (0.08, m.Write(num_split, run_time=1.2)),
            (0.38, m.FadeIn(num_reorg, shift=m.UP * 0.1, run_time=0.7)),
            (0.68, m.Write(digit_sum, run_time=0.9)),
        )
        self.current_caption = cap2

        three_note = m.MathTex(
            r"9 = 3 \times 3 \implies \text{同樣適用 3 的檢驗！}",
            font_size=32,
            color=m.GREEN_B,
        ).move_to([0, -2.05, 0])

        self.say_paced(
            "因為 3 也是 9 的因數，所有 9 的倍數也都能被 3 整除，所以這招對 3 也完全適用。",
            (0.15, m.FadeIn(three_note, shift=m.UP * 0.1, run_time=0.6)),
        )

        self.play(
            m.FadeOut(pow9_group),
            m.FadeOut(num_split),
            m.FadeOut(num_reorg),
            m.FadeOut(digit_sum),
            m.FadeOut(three_note),
            run_time=0.35,
        )

        # ==========================================================
        # 第四幕：為什麼 3^3 (= 27) 不能類推？
        # ==========================================================
        header = self.switch_header(header, "三、為什麼 3³ = 27 沒辦法類推？")

        ok_row = m.MathTex(
            r"3^1 = 3,\;\; 3^2 = 9 \implies 10 \equiv 1 \pmod{9}\;\;\checkmark",
            font_size=34,
            color=m.GREEN_B,
        ).move_to([0, 1.55, 0])

        fail_row1 = m.MathTex(
            r"3^3 = 27 \implies 10 \div 27 \text{ 餘 } 10 \neq 1",
            font_size=34,
            color=m.RED_B,
        ).move_to([0, 0.55, 0])

        fail_row2 = m.MathTex(
            r"100 \div 27 \text{ 餘 } 19 \neq 1",
            font_size=34,
            color=m.RED_B,
        ).move_to([0, -0.25, 0])

        hint_27 = m.MathTex(
            r"\text{直到 } 1000 = 27 \times 37 + 1 \text{ 才餘 } 1",
            font_size=30,
            color=m.GREY_A,
        ).move_to([0, -1.25, 0])

        cap = self.make_caption("10 除以 27 不再餘 1，各位數字相加的性質失效了")
        self.say_paced(
            "既然 2 的次方跟 5 的次方可以一路類推，那 3 的三次方，也就是 27，可不可以也用位數相加來判斷呢？",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap, shift=m.UP * 0.08, run_time=0.35)),
            (0.15, m.FadeIn(ok_row, run_time=0.6)),
        )
        self.current_caption = cap

        self.say_paced(
            "我們試試看：10 除以 27 餘數是 10，100 除以 27 餘 19，都不是 1！它失去了 10 的次方都餘 1 這個好性質，所以 27 沒辦法用各位數字相加來檢驗。",
            (0.12, m.Write(fail_row1, run_time=0.9)),
            (0.32, m.FadeIn(fail_row2, shift=m.UP * 0.1, run_time=0.6)),
            (0.65, m.FadeIn(hint_27, run_time=0.6)),
        )

        self.play(
            m.FadeOut(ok_row),
            m.FadeOut(fail_row1),
            m.FadeOut(fail_row2),
            m.FadeOut(hint_27),
            run_time=0.35,
        )

        # ==========================================================
        # 第五幕：正負交錯的魔法 — 11 的檢驗法
        # ==========================================================
        header = self.switch_header(header, "四、正負交錯：11 的檢驗法")

        side_compare = m.VGroup(
            m.MathTex(r"10 - 1 = 9", font_size=34, color=m.GREY_A),
            m.MathTex(r"\longleftrightarrow", font_size=34, color=m.WHITE),
            m.MathTex(r"10 + 1 = 11", font_size=36, color=m.YELLOW),
        ).arrange(m.RIGHT, buff=0.5).move_to([0, 1.85, 0])

        mod11_list = m.VGroup(
            m.MathTex(r"10^0 = 1 \equiv +1", font_size=30, color=m.BLUE_B),
            m.MathTex(r"10^1 = 11 - 1 \equiv -1", font_size=30, color=m.ORANGE),
            m.MathTex(r"10^2 = 99 + 1 \equiv +1", font_size=30, color=m.BLUE_B),
            m.MathTex(r"10^3 = 1001 - 1 \equiv -1", font_size=30, color=m.ORANGE),
        ).arrange(m.RIGHT, buff=0.4).move_to([0, 0.85, 0])

        general_11 = m.MathTex(
            r"10^n \equiv (-1)^n \pmod{11}",
            font_size=36,
            color=m.YELLOW,
        ).move_to([0, -0.05, 0])

        cap = self.make_caption("10ⁿ 除以 11 的餘數是 (-1)ⁿ，呈現 +1 與 -1 交錯")
        self.say_paced(
            "剛才我們看了 10 減 1 等於 9，現在往另一邊看：10 加 1 等於 11！這讓 10 的次方除以 11 時，餘數會出現奇妙的交替：1 餘正 1、10 餘負 1、100 又變回正 1、1000 又是負 1，也就是負 1 的 n 次方。",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap, shift=m.UP * 0.08, run_time=0.35)),
            (0.1, m.FadeIn(side_compare, run_time=0.6)),
            (0.38, m.LaggedStart(*[m.FadeIn(item) for item in mod11_list], lag_ratio=0.2, run_time=1.6)),
            (0.78, m.Write(general_11, run_time=0.8)),
        )
        self.current_caption = cap

        ex_11 = m.MathTex(
            r"8371 \implies -8 + 3 - 7 + 1 = -11\;\;(\text{11 的倍數})",
            font_size=34,
            color=m.GREEN_B,
        ).move_to([0, -1.1, 0])

        cap2 = self.make_caption("套到各位數字上，就是奇數位和與偶數位和交錯相減")
        self.say_paced(
            "把這正負號套到各位數字上，就變成了課本教的：奇數位和與偶數位和交錯相減。",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap2, shift=m.UP * 0.08, run_time=0.35)),
            (0.25, m.FadeIn(ex_11, shift=m.UP * 0.1, run_time=0.7)),
        )
        self.current_caption = cap2

        self.play(
            m.FadeOut(side_compare),
            m.FadeOut(mod11_list),
            m.FadeOut(general_11),
            m.FadeOut(ex_11),
            run_time=0.35,
        )

        # ==========================================================
        # 第六幕：下一個檢驗法？100 ± 1 卡關了
        # ==========================================================
        header = self.switch_header(header, "五、尋找下一個檢驗法：100 ± 1")

        row_10 = m.MathTex(
            r"10^1\text{ 家族：}\quad 10 \to (2, 5),\quad 9 \to (3, 9),\quad 11 \to (11)",
            font_size=30,
            color=m.BLUE_B,
        ).move_to([0, 1.65, 0])

        card_99 = m.VGroup(
            m.MathTex(r"100 - 1 = 99 = 9 \times 11", font_size=32, color=m.GREY_A),
            m.Text("還是老朋友 9 和 11", font=CHINESE_FONT, font_size=22, color=m.GREY_B),
        ).arrange(m.DOWN, buff=0.18).move_to([-3.1, -0.2, 0])

        card_101 = m.VGroup(
            m.MathTex(r"100 + 1 = 101", font_size=32, color=m.GREY_A),
            m.Text("質數！（國中用不到）", font=CHINESE_FONT, font_size=22, color=m.RED_B),
        ).arrange(m.DOWN, buff=0.18).move_to([3.1, -0.2, 0])

        cap = self.make_caption("100 - 1 = 9 × 11 沒新發現；100 + 1 = 101 則是質數")
        self.say_paced(
            "到這裡，我們已經把 10 附近的好用因數都用完了。那下一個檢驗法在哪裡呢？順著找 10 的次方加減 1 的邏輯，我們往下找 100 加減 1。",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap, shift=m.UP * 0.08, run_time=0.35)),
            (0.15, m.FadeIn(row_10, run_time=0.6)),
        )
        self.current_caption = cap

        self.say_paced(
            "可惜的是，100 減 1 是 99，拆開來還是老朋友 9 乘 11；而 100 加 1 是 101，它本身就是個質數，國中根本用不到。所以 100 這一站，沒有找到新的實用檢定法。",
            (0.08, m.FadeIn(card_99, shift=m.UP * 0.1, run_time=0.6)),
            (0.42, m.FadeIn(card_101, shift=m.UP * 0.1, run_time=0.6)),
        )

        self.play(
            m.FadeOut(row_10),
            m.FadeOut(card_99),
            m.FadeOut(card_101),
            run_time=0.35,
        )

        # ==========================================================
        # 第七幕：寶藏現身 — 1000 ± 1 與「1001 檢驗法」
        # ==========================================================
        header = self.switch_header(header, "六、1000 ± 1：超強的 1001 檢驗法")

        row_999 = m.MathTex(
            r"1000 - 1 = 999 = 27 \times 37",
            font_size=30,
            color=m.GREY_A,
        ).move_to([-3.3, 1.8, 0])

        row_1001 = m.MathTex(
            r"1000 + 1 = 1001 = 7 \times 11 \times 13",
            font_size=36,
            color=m.YELLOW,
        ).move_to([2.2, 1.8, 0])
        box_1001 = m.SurroundingRectangle(row_1001, color=m.YELLOW, buff=0.14)

        cap = self.make_caption("1001 = 7 × 11 × 13，失蹤已久的 7 和 13 就在這裡！")
        self.say_paced(
            "於是我們繼續往下找：1000 加減 1！1000 減 1 是 999，裡面藏著剛才提到的 27；而 1000 加 1 等於 1001，把它做質因數分解，竟然剛好等於 7 乘 11 乘 13！失蹤已久的 7 跟 13 就在這裡！",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap, shift=m.UP * 0.08, run_time=0.35)),
            (0.18, m.FadeIn(row_999, run_time=0.6)),
            (0.42, m.Write(row_1001, run_time=1.0)),
            (0.68, m.Create(box_1001, run_time=0.5)),
        )
        self.current_caption = cap

        mod_1001 = m.MathTex(
            r"1000^n \equiv (-1)^n \pmod{1001} \implies \text{每 3 位一節，交錯加減！}",
            font_size=30,
            color=m.TEAL_B,
        ).move_to([0, 0.85, 0])

        ex_num = m.MathTex(
            r"2,\; 135,\; 140",
            font_size=44,
            color=m.WHITE,
        ).move_to([0, -0.05, 0])

        ex_calc = m.MathTex(
            r"+140 - 135 + 2 = 7",
            font_size=40,
            color=m.YELLOW,
        ).move_to([0, -0.95, 0])

        ex_verdict = m.Text(
            "7 可被 7 整除 (✓)，但不能被 11、13 整除 (✗)",
            font=CHINESE_FONT,
            font_size=26,
            color=m.GREEN_B,
        ).move_to([0, -1.8, 0])

        cap2 = self.make_caption("每三位一節交錯相減，一次同時檢驗 7、11、13")
        self.say_paced(
            "因為 1000 除以 1001 餘負 1，所以 1001 檢驗法的邏輯跟 11 一模一樣，只是從一位一節變成三位一節。只要把數字從右邊每三位畫一撇，然後一正一負交錯相減。",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap2, shift=m.UP * 0.08, run_time=0.35)),
            (0.12, m.FadeIn(mod_1001, run_time=0.7)),
            (0.55, m.Write(ex_num, run_time=0.8)),
        )
        self.current_caption = cap2

        self.say_paced(
            "例如 2,135,140，算 140 減 135 加 2，結果等於 7。7 可以被 7 整除，但不能被 11 和 13 整除，一秒鐘就能同時檢驗 7、11、13 三個數字！",
            (0.18, m.Write(ex_calc, run_time=0.9)),
            (0.55, m.FadeIn(ex_verdict, shift=m.UP * 0.1, run_time=0.6)),
        )
        self.wait(0.3)

        self.play(
            m.FadeOut(row_999),
            m.FadeOut(row_1001),
            m.FadeOut(box_1001),
            m.FadeOut(mod_1001),
            m.FadeOut(ex_num),
            m.FadeOut(ex_calc),
            m.FadeOut(ex_verdict),
            run_time=0.35,
        )

        # ==========================================================
        # 第八幕：彩蛋收尾 — 引導學生自己開發檢驗法
        # ==========================================================
        header = self.switch_header(header, "七、還有更多檢驗法，等你來開發！")

        card1 = m.VGroup(
            m.Text("截尾法 (去尾法)", font=CHINESE_FONT, font_size=26, color=m.BLUE_B),
            m.Text("7：去尾減 2 倍", font=CHINESE_FONT, font_size=22, color=m.WHITE),
            m.Text("13：去尾加 4 倍", font=CHINESE_FONT, font_size=22, color=m.WHITE),
        ).arrange(m.DOWN, buff=0.16).move_to([-4.0, 0.45, 0])

        card2 = m.VGroup(
            m.Text("換個進位制試試", font=CHINESE_FONT, font_size=26, color=m.TEAL_B),
            m.Text("十六進位：15 與 17", font=CHINESE_FONT, font_size=22, color=m.WHITE),
            m.Text("十二進位：11 與 13", font=CHINESE_FONT, font_size=22, color=m.WHITE),
        ).arrange(m.DOWN, buff=0.16).move_to([0.0, 0.45, 0])

        card3 = m.VGroup(
            m.Text("自己動手推導", font=CHINESE_FONT, font_size=26, color=m.ORANGE),
            m.Text("只要找對 10ⁿ 的餘數", font=CHINESE_FONT, font_size=22, color=m.WHITE),
            m.Text("你也能發明新規則！", font=CHINESE_FONT, font_size=22, color=m.WHITE),
        ).arrange(m.DOWN, buff=0.16).move_to([4.0, 0.45, 0])

        closing_txt = m.Text(
            "數學的規律，等待你親手發掘！",
            font=CHINESE_FONT,
            font_size=34,
            color=m.YELLOW,
        ).move_to([0, -1.25, 0])
        closing_box = m.SurroundingRectangle(closing_txt, color=m.YELLOW, buff=0.22)

        cap = self.make_caption("掌握「進位制與餘數」的本質，你也能設計自己的檢驗法")
        self.say_paced(
            "其實除了 10 的次方加減 1 之外，數學裡還有把個位數去掉再加減幾倍的截尾法，或是換成十六進位、十二進位後完全不同的判別技巧。",
            (0.0, m.FadeOut(self.current_caption, shift=m.DOWN * 0.08, run_time=0.35)),
            (0.0, m.FadeIn(cap, shift=m.UP * 0.08, run_time=0.35)),
            (0.25, m.FadeIn(card1, shift=m.UP * 0.1, run_time=0.6)),
            (0.55, m.FadeIn(card2, shift=m.UP * 0.1, run_time=0.6)),
        )
        self.current_caption = cap

        self.say_paced(
            "只要掌握進位制與餘數的本質，因數檢定法的世界還有很多奧妙，就等待你去發現囉！",
            (0.05, m.FadeIn(card3, shift=m.UP * 0.1, run_time=0.6)),
            (0.45, m.Write(closing_txt, run_time=0.9)),
            (0.72, m.Create(closing_box, run_time=0.5)),
        )
        self.wait(0.8)

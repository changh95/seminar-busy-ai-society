"""신경망 한 층의 연산: 다층 퍼셉트론 → y = f(Wx + b)

발표 내용: LLM도 신경망이라 연산은 같다. 데이터 x에 가중치 행렬 W를 곱하고
(행렬 곱셈), 편향 b를 더한 뒤(벡터 덧셈), 활성화 함수를 씌운다(벡터 연산).

빌드 (animations/ 폴더에서):
    ../.venv/bin/manim linear_layer.py LinearLayer
결과: media/videos/linear_layer/700p30/LinearLayer.mp4 (1728x700, 30fps)
"""
import numpy as np
from manim import *
from style import *  # manim 뒤에 불러와야 덱 색(PURPLE, GREEN, WHITE ...)이 이긴다

# 슬라이드 본문 영역(1728x700)을 그대로 채운다. 1 단위 = 100 px
config.pixel_width = 1728
config.pixel_height = 700
config.frame_rate = 30
config.frame_height = 7.0
config.frame_width = 17.28

EDGE = "#3C3C3C"   # 덱 MLP 그림의 연결선 색
PANEL = "#151515"  # 은닉층 노드 안쪽

# 다층 퍼셉트론 (덱 4장 그림과 같은 4-6-6-3)
SIZES = [4, 6, 6, 3]
LAYER_X = [-4.35, -1.45, 1.45, 4.35]
NODE_GAP = 0.84
NODE_R = 0.22
MLP_Y = 0.3

# 행렬·벡터 칸
CELL = 0.5
CELL_GAP = 0.08

# 마지막 화면 배치
EXPR_Y = 0.95
FORMULA_SIZE = 96   # 대문자 높이 약 93 px
LABEL_SIZE = 36     # 한글 높이 약 46 px


def node(kind):
    stroke, fill = {"in": (WHITE, BG), "hid": (GRAY, PANEL), "out": (GREEN, BG)}[kind]
    return Circle(radius=NODE_R, stroke_color=stroke, stroke_width=3,
                  fill_color=fill, fill_opacity=1)


def cell(color, opacity):
    return Square(CELL, stroke_color=color, stroke_width=2,
                  fill_color=color, fill_opacity=opacity)


def column(color, opacities):
    return VGroup(*[cell(color, o) for o in opacities]).arrange(DOWN, buff=CELL_GAP)


def formula(text, colors):
    """Space Grotesk 수식. colors는 공백을 뺀 글자마다 색."""
    t = Text(text, font=LABEL, weight=MEDIUM, font_size=FORMULA_SIZE)
    for glyph, c in zip(t, colors):
        glyph.set_color(c)
    return t


def mono_label(text, color):
    return Text(text, font=LABEL, weight=MEDIUM, font_size=40, color=color)


class LinearLayer(Scene):
    def construct(self):
        rng = np.random.default_rng(7)

        # ---------- 1. 다층 퍼셉트론 ----------
        layers = VGroup()
        for k, (n, x) in enumerate(zip(SIZES, LAYER_X)):
            kind = "in" if k == 0 else "out" if k == len(SIZES) - 1 else "hid"
            col = VGroup()
            for i in range(n):
                y = MLP_Y + ((n - 1) / 2 - i) * NODE_GAP
                col.add(node(kind).move_to([x, y, 0]))
            layers.add(col)
        layers.set_z_index(2)

        # edges[k][i][j]: k층 i번 노드 → k+1층 j번 노드
        edges = VGroup(*[
            VGroup(*[
                VGroup(*[Line(a.get_center(), b.get_center(), stroke_color=EDGE, stroke_width=1.5)
                         for b in layers[k + 1]])
                for a in layers[k]
            ])
            for k in range(len(SIZES) - 1)
        ])

        def layer_label(text, x):
            return Text(text, font=BODY, weight=MEDIUM, font_size=24, color=SOFT).move_to([x, -2.55, 0])

        layer_labels = VGroup(
            layer_label("입력층", LAYER_X[0]),
            layer_label("은닉층", (LAYER_X[1] + LAYER_X[2]) / 2),
            layer_label("출력층", LAYER_X[3]),
        )

        build = []
        for k in range(len(SIZES)):
            build.append(LaggedStart(*[GrowFromCenter(c) for c in layers[k]], lag_ratio=0.1))
            if k < len(edges):
                build.append(Create(edges[k], lag_ratio=0))
        self.play(LaggedStart(*build, lag_ratio=0.45, run_time=2.5))
        self.play(FadeIn(layer_labels, shift=UP * 0.15), run_time=0.5)
        self.wait(0.3)

        # ---------- 2. 한 층에 집중: 입력층 → 첫 은닉층 ----------
        rest = VGroup(layers[2], layers[3], edges[1], edges[2])
        w_hint = mono_label("W", PURPLE).move_to([(LAYER_X[0] + LAYER_X[1]) / 2, 2.45, 0])
        x_hint = mono_label("x", WHITE).move_to([LAYER_X[0], 2.45, 0])
        x_hint.align_to(w_hint, DOWN)
        self.play(
            rest.animate.set_opacity(0.12),
            edges[0].animate.set_stroke(PURPLE, width=2.5),
            FadeOut(layer_labels),
            FadeIn(w_hint, shift=DOWN * 0.15),
            FadeIn(x_hint, shift=DOWN * 0.15),
            run_time=1.1,
        )
        self.wait(0.4)

        # ---------- 3. 연결선 → 가중치 행렬 W, 입력 노드 → 벡터 x ----------
        rows, cols = SIZES[1], SIZES[0]
        W = VGroup(*[
            VGroup(*[cell(PURPLE, o) for o in rng.uniform(0.12, 0.8, cols)]).arrange(RIGHT, buff=CELL_GAP)
            for _ in range(rows)
        ]).arrange(DOWN, buff=CELL_GAP)
        X = column(WHITE, rng.uniform(0.15, 0.85, cols))
        eq = Text("=", font=LABEL, weight=MEDIUM, font_size=64, color=WHITE)
        R = column(PURPLE, rng.uniform(0.2, 0.9, rows))
        plus = Text("+", font=LABEL, weight=MEDIUM, font_size=64, color=GREEN)
        B = column(GREEN, rng.uniform(0.15, 0.8, rows))

        stage = VGroup(W, X, eq, R, plus, B).arrange(RIGHT, buff=0.5)
        X.shift(LEFT * 0.2)  # W와 x는 붙여서 '곱'으로 읽히게
        stage.move_to([0, -0.25, 0])

        lab_W = mono_label("W", PURPLE)
        lab_x = mono_label("x", WHITE)
        lab_Wx = mono_label("Wx", PURPLE)
        lab_b = mono_label("b", GREEN)
        label_bottom = W.get_top()[1] + 0.3
        for lab, target in [(lab_W, W), (lab_x, X), (lab_Wx, R), (lab_b, B)]:
            lab.move_to([target.get_x(), label_bottom + lab.height / 2, 0])  # 밑선을 맞춘다

        # 선은 먼저 빈 칸(테두리)으로 바뀌고, 그다음 칸이 값만큼 채워진다
        w_fill = [[c.get_fill_opacity() for c in row] for row in W]
        x_fill = [c.get_fill_opacity() for c in X]
        W.set_fill(opacity=0)
        X.set_fill(opacity=0)
        morph = [ReplacementTransform(edges[0][i][j], W[j][i]) for j in range(rows) for i in range(cols)]
        self.play(
            LaggedStart(*morph, lag_ratio=0.02),
            *[ReplacementTransform(layers[0][i], X[i]) for i in range(cols)],
            FadeOut(w_hint, x_hint),  # 이름표는 자리를 바꾸므로 옮기지 않고 새로 띄운다
            FadeOut(rest),
            FadeOut(layers[1]),
            run_time=1.6,
        )
        self.play(
            *[W[j][i].animate.set_fill(opacity=w_fill[j][i]) for j in range(rows) for i in range(cols)],
            *[X[i].animate.set_fill(opacity=x_fill[i]) for i in range(cols)],
            FadeIn(lab_W, shift=DOWN * 0.1),
            FadeIn(lab_x, shift=DOWN * 0.1),
            run_time=0.5,
        )
        self.wait(0.2)

        # ---------- 4. 행렬 곱셈: W의 행 하나 · x → 결과 한 칸 ----------
        x_box = SurroundingRectangle(X, color=WHITE, buff=0.07, stroke_width=2.5)
        row_box = SurroundingRectangle(W[0], color=WHITE, buff=0.07, stroke_width=2.5)
        self.play(FadeIn(eq), Create(x_box), Create(row_box), run_time=0.5)
        for j, t in enumerate([0.45, 0.35, 0.28, 0.22, 0.22, 0.22]):
            if j > 0:
                self.play(row_box.animate.move_to(W[j]), run_time=0.12)
            row_fly, x_fly = W[j].copy(), X.copy()
            self.play(
                LaggedStart(
                    AnimationGroup(
                        row_fly.animate.move_to(R[j]).scale(0.3).set_opacity(0),
                        x_fly.animate.move_to(R[j]).scale(0.3).set_opacity(0),
                    ),
                    FadeIn(R[j], scale=0.6),
                    lag_ratio=0.4,
                ),
                run_time=t,
            )
            self.remove(row_fly, x_fly)
        self.play(FadeOut(row_box), FadeOut(x_box), FadeIn(lab_Wx, shift=DOWN * 0.1), run_time=0.45)
        self.wait(0.3)

        # ---------- 5. 벡터 덧셈: + b ----------
        self.play(
            FadeIn(plus, shift=LEFT * 0.3),
            FadeIn(VGroup(B, lab_b), shift=LEFT * 1.2),
            run_time=1.0,
        )
        self.wait(0.5)

        # ---------- 6. 식으로 접기: y = Wx + b ----------
        y1 = formula("y = Wx + b", [WHITE, WHITE, PURPLE, PURPLE, GREEN, GREEN]).move_to([0, 0.2, 0])
        self.play(
            ReplacementTransform(lab_Wx[0], y1[2]),
            ReplacementTransform(lab_Wx[1], y1[3]),
            FadeOut(R, target_position=y1[2:4].get_center(), scale=0.3),
            ReplacementTransform(plus[0], y1[4]),
            ReplacementTransform(lab_b[0], y1[5]),
            FadeOut(B, target_position=y1[5].get_center(), scale=0.3),
            FadeOut(VGroup(W, lab_W, X, lab_x, eq), shift=LEFT * 0.6),
            FadeIn(y1[0:2], shift=RIGHT * 0.6),
            run_time=1.4,
        )
        self.wait(0.8)

        # ---------- 7. 활성화 함수가 감싼다: y = f(Wx + b) ----------
        y2 = formula("y = f(Wx + b)",
                     [WHITE, WHITE, GREEN, GREEN, PURPLE, PURPLE, GREEN, GREEN, GREEN]).move_to([0, EXPR_Y, 0])
        self.play(
            *[ReplacementTransform(y1[a], y2[b]) for a, b in zip(range(6), [0, 1, 4, 5, 6, 7])],
            FadeIn(y2[2], shift=DOWN * 0.2),
            FadeIn(y2[3], scale=1.6),
            FadeIn(y2[8], scale=1.6),
            run_time=1.2,
        )
        self.wait(0.3)

        # ---------- 8. 이름표: 행렬 곱셈 / 벡터 연산 ----------
        def label(text, color):
            return Text(text, font=BODY, weight=SEMIBOLD, font_size=LABEL_SIZE, color=color,
                        t2f={"Wx": LABEL, "+ b": LABEL})

        line1 = label("Wx: 행렬 곱셈", PURPLE)
        line2 = label("+ b, 활성화 함수: 벡터 연산", GREEN)
        line2.next_to(line1, DOWN, buff=0.3, aligned_edge=LEFT)
        VGroup(line1, line2).move_to([0, -1.05, 0])

        self.play(
            FadeIn(line1, shift=UP * 0.15),
            Indicate(y2[4:6], color=PURPLE, scale_factor=1.12),
            run_time=0.9,
        )
        self.play(
            FadeIn(line2, shift=UP * 0.15),
            # 떨어진 조각은 따로 강조해야 제자리에서 커졌다 돌아온다
            *[Indicate(part, color=GREEN, scale_factor=1.12) for part in (y2[2:4], y2[6:8], y2[8])],
            run_time=0.9,
        )
        self.wait(2.0)

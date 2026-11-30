"""그래픽스 연산 = 대부분 벡터 연산 → FP32 → 이걸 잘하는 게 CUDA 코어.

슬라이드 제목("그래픽스 연산 = 대부분 벡터 연산")과 아래 한 줄("이걸 잘하는 게 CUDA 코어")
사이에 들어가는 1728x560, 30fps 영상. 1 단위 = 100 px.

장면 흐름
  01 벡터 연산   픽셀 8개의 [R, G, B] 벡터에 같은 연산(밝기 × 0.8 + 0.1)이 한꺼번에 적용된다
  02 FP32       그중 숫자 하나(0.7)가 32칸으로 펼쳐진다: 부호 1 | 지수 8 | 가수 23 (IEEE 754)
  03 CUDA 코어  벡터들이 라임색 CUDA 코어 격자에 하나씩 들어가고, 모든 코어가 동시에
                FP32 a × b + c 를 한 번 한다
  끝 화면        위쪽에 세 이름표(01 벡터 연산 · 02 FP32 · 03 CUDA 코어)가 모두 보인다

빌드 (animations/ 폴더에서):
    ../.venv/bin/manim graphics_ops.py GraphicsOps
결과: media/videos/graphics_ops/560p30/GraphicsOps.mp4 (1728x560, 30fps)
"""
import struct

from manim import *
from style import *  # manim 뒤에 불러와야 덱 색(WHITE, GRAY ...)이 이긴다

# 슬라이드 본문의 영상 칸(1728x560)을 그대로 채운다. 1 단위 = 100 px
config.pixel_width = 1728
config.pixel_height = 560
config.frame_rate = 30
config.frame_width = 17.28
config.frame_height = 5.6

PANEL = "#151515"
EDGE = "#3C3C3C"      # 칸 테두리

# ── 공통 배치 ──────────────────────────────────────────────────────
X_LEFT = -8.16        # 왼쪽 여백 48 px
HEAD_Y = 2.1          # 위쪽 이름표 줄 (01 · 02 · 03)
CAP_Y = -1.95         # 아래 설명 한 줄
HEAD_GAP = 0.9        # 이름표 사이 간격

# ── 01 벡터 연산 ───────────────────────────────────────────────────
# 픽셀 8개의 [R, G, B]. 0.05 단위라 × 0.8 + 0.1 결과가 소수 둘째 자리에서 딱 떨어진다
PIXELS = [
    (0.90, 0.40, 0.20), (0.25, 0.60, 0.85), (1.00, 0.75, 0.30), (0.10, 0.35, 0.55),
    (0.65, 0.15, 0.95), (0.45, 0.80, 0.05), (0.20, 0.50, 0.70), (0.80, 0.30, 0.60),
]
MUL, ADD = 0.8, 0.1
PICK = (2, 1)          # 3번째 픽셀의 G: 0.75 → 0.70. 02 장면에서 이 숫자를 32비트로 펼친다
N_GHOST = 3            # 오른쪽에 흐려지며 이어지는 픽셀 (수많은 데이터)

V_W, V_H = 1.12, 0.5   # 숫자 칸
PITCH_X = 1.28         # 픽셀(레인) 사이 간격
GAP_Y = 0.08
LANE_X0 = -6.35        # 첫 레인 가운데
VEC_TOP = 0.46
BUS_Y = 0.80           # 연산이 모든 레인으로 퍼지는 가로선
TICK_END = 0.56
INSTR_Y = 1.22

# ── 02 FP32 ───────────────────────────────────────────────────────
FP_VALUE = 0.7
BIT_W, BIT_H = 0.40, 0.52
BIT_GAP, GROUP_GAP = 0.05, 0.35
BIT_Y = 0.25
NUM_Y = 1.2
GROUPS = [(0, 1, "부호"), (1, 9, "지수"), (9, 32, "가수")]   # [시작, 끝) 비트 번호

# ── 03 CUDA 코어 ──────────────────────────────────────────────────
MID_Y = -0.05          # 레인 묶음과 코어 격자의 세로 가운데
C_CELL, C_PITCH = 0.36, 0.48   # 작은 레인 칸
CORE, CORE_PITCH = 0.34, 0.44
CORE_COLS, CORE_ROWS = 24, 4
GRID_X0 = -2.6         # 격자 왼쪽 끝
LABEL_Y = 1.2
MAP_ROW = 1            # 8개 레인이 들어가는 코어 줄


def body(text, size=32, color=WHITE, weight=MEDIUM, **kw):
    return Text(text, font=BODY, font_size=size, weight=weight, color=color, **kw)


def num(text, size=32, color=WHITE):
    return Text(text, font=LABEL, font_size=size, weight=MEDIUM, color=color)


def body_on_baseline(text, baseline_y, **kw):
    """본문 글자를 글자 밑줄(baseline)에 맞춰 놓는다.
    한글은 글자 바닥이 밑줄보다 조금 아래라서, 앞에 'H'를 붙여 그 바닥을 밑줄로 쓰고 지운다."""
    t = body("H" + text, **kw)
    t.shift(UP * (baseline_y - t[0].get_bottom()[1]))
    t.remove(t[0])
    return t


def heading(n, text):
    """위쪽 이름표: 라임 JetBrains Mono 번호 + 흰 본문 글자 (rendering.py 의 caption 과 같은 꼴)."""
    nn = Text(n, font=MONO, font_size=32, color=LIME)
    tt = body_on_baseline(text, nn.get_bottom()[1], weight=SEMIBOLD)   # 숫자 바닥 = 밑줄
    tt.shift(RIGHT * (nn.get_right()[0] + 0.24 - tt.get_left()[0]))
    return VGroup(nn, tt)


def heading_to(h, active):
    """이름표 색 바꾸기 (켜짐: 라임 번호 + 흰 글자, 꺼짐: 회색)."""
    return [h[0].animate.set_color(LIME if active else GRAY),
            h[1].animate.set_color(WHITE if active else GRAY)]


def value_fill(v):
    return 0.05 + 0.25 * v


def lane_x(i):
    return LANE_X0 + i * PITCH_X


def row_y(j):
    return VEC_TOP - V_H / 2 - j * (V_H + GAP_Y)


def fp32_bits(x):
    return format(struct.unpack(">I", struct.pack(">f", x))[0], "032b")


def bit_left(k, x0):
    return x0 + k * (BIT_W + BIT_GAP) + (GROUP_GAP - BIT_GAP) * ((k >= 1) + (k >= 9))


def poly(points, color=LIME, width=3, opacity=1.0):
    m = VMobject().set_points_as_corners([np.array(p, float) for p in points])
    return m.set_stroke(color, width=width, opacity=opacity).set_fill(opacity=0)


class GraphicsOps(Scene):
    def construct(self):
        outs = [[round(v * MUL + ADD, 2) for v in px] for px in PIXELS]

        # 위쪽 이름표 세 개 (자리는 처음부터 정해 두고, 장면마다 하나씩 나타남)
        heads = [heading("01", "벡터 연산"), heading("02", "FP32"), heading("03", "CUDA 코어")]
        heads[0].move_to([0, HEAD_Y, 0]).align_to([X_LEFT, 0, 0], LEFT)
        for a, b in zip(heads, heads[1:]):   # 밑줄을 맞춰 오른쪽으로 나란히
            b.shift(RIGHT * (a.get_right()[0] + HEAD_GAP - b.get_left()[0])
                    + UP * (a[0].get_bottom()[1] - b[0].get_bottom()[1]))

        # ══ 01 벡터 연산 ═════════════════════════════════════════════
        cells, vals = VGroup(), VGroup()
        for i, px in enumerate(PIXELS):
            col_c, col_v = VGroup(), VGroup()
            for j, v in enumerate(px):
                c = Rectangle(width=V_W, height=V_H).move_to([lane_x(i), row_y(j), 0])
                c.set_fill(SOFT, opacity=value_fill(v)).set_stroke(EDGE, width=2)
                col_c.add(c)
                col_v.add(num(f"{v:.2f}").move_to(c))
            cells.add(col_c)
            vals.add(col_v)

        # 오른쪽으로 흐려지는 빈 레인 + 점 세 개
        ghosts = VGroup()
        for g in range(N_GHOST):
            op = [0.55, 0.32, 0.16][g]
            col = VGroup(*[
                Rectangle(width=V_W, height=V_H).move_to([lane_x(8 + g), row_y(j), 0])
                .set_fill(SOFT, opacity=0.12 * op).set_stroke(EDGE, width=2, opacity=op)
                for j in range(3)
            ])
            ghosts.add(col)
        dots = VGroup(*[Dot(radius=0.045, color=GRAY) for _ in range(3)]).arrange(RIGHT, buff=0.14)
        dots.move_to([lane_x(8 + N_GHOST) - 0.2, row_y(1), 0])

        rgb = VGroup(*[num(ch, color=GRAY).move_to([lane_x(0) - V_W / 2 - 0.42, row_y(j), 0])
                       for j, ch in enumerate("RGB")])

        # 연산 한 줄 → 가로선 → 모든 레인
        center_x = (lane_x(0) + lane_x(7)) / 2
        instr_op = num("× 0.8 + 0.1", size=40, color=LIME).move_to([center_x, INSTR_Y, 0])  # 레인 묶음 가운데
        instr_k = body_on_baseline("밝기", instr_op.get_bottom()[1], color=SOFT)
        instr_k.shift(RIGHT * (instr_op.get_left()[0] - 0.3 - instr_k.get_right()[0]))
        instr = VGroup(instr_k, instr_op)
        stem_top = instr_op.get_bottom()[1] - 0.08

        stem = Line([center_x, stem_top, 0], [center_x, BUS_Y, 0])
        bus = Line([lane_x(0), BUS_Y, 0], [lane_x(7), BUS_Y, 0])
        ticks = VGroup(*[Line([lane_x(i), BUS_Y, 0], [lane_x(i), TICK_END, 0]) for i in range(8)])
        wiring = VGroup(stem, bus, ticks).set_stroke(LIME, width=3)
        ghost_wiring = VGroup()
        for g in range(N_GHOST):
            op = [0.55, 0.32, 0.16][g]
            ghost_wiring.add(Line([lane_x(7 + g), BUS_Y, 0], [lane_x(8 + g), BUS_Y, 0]),
                             Line([lane_x(8 + g), BUS_Y, 0], [lane_x(8 + g), TICK_END, 0]))
            ghost_wiring[-2].set_stroke(LIME, width=3, opacity=op)
            ghost_wiring[-1].set_stroke(LIME, width=3, opacity=op)

        cap1 = body("같은 연산을 수많은 데이터에 한꺼번에", t2c={"한꺼번에": LIME})
        cap1.move_to([0, CAP_Y, 0]).align_to([X_LEFT, 0, 0], LEFT)

        self.wait(0.2)
        self.play(
            FadeIn(heads[0], shift=UP * 0.12),
            LaggedStart(*[FadeIn(VGroup(cells[i], vals[i]), shift=UP * 0.15) for i in range(8)],
                        lag_ratio=0.08),
            LaggedStart(*[FadeIn(g) for g in ghosts], FadeIn(dots), lag_ratio=0.3),
            FadeIn(rgb),
            run_time=1.0,
        )
        self.play(
            FadeIn(instr, shift=DOWN * 0.12),
            Create(wiring, lag_ratio=0), Create(ghost_wiring, lag_ratio=0),
            run_time=0.7,
        )
        self.wait(0.2)

        # 신호가 연산식에서 모든 레인으로 동시에 퍼짐
        def path(i):
            return poly([[center_x, stem_top, 0], [center_x, BUS_Y, 0],
                         [lane_x(i), BUS_Y, 0], [lane_x(i), TICK_END, 0]], LIME, 7)

        flashes = [ShowPassingFlash(path(i), time_width=0.5) for i in range(8 + N_GHOST)]
        self.play(*flashes, run_time=0.55, rate_func=linear)

        # 24개 숫자가 한꺼번에 바뀜
        new_vals = VGroup(*[
            VGroup(*[num(f"{outs[i][j]:.2f}").move_to(cells[i][j]) for j in range(3)])
            for i in range(8)
        ])
        update = []
        for i in range(8):
            for j in range(3):
                update += [
                    FadeOut(vals[i][j], shift=DOWN * 0.22),
                    FadeIn(new_vals[i][j], shift=DOWN * 0.22),
                    cells[i][j].animate.set_fill(opacity=value_fill(outs[i][j])).set_stroke(LIME, width=3),
                ]
        ghost_flash = [c.animate.set_stroke(LIME) for col in ghosts for c in col]
        self.play(*update, *ghost_flash, run_time=0.6)
        self.play(
            *[c.animate.set_stroke(EDGE, width=2) for col in cells for c in col],
            *[c.animate.set_stroke(EDGE) for col in ghosts for c in col],
            FadeIn(cap1, shift=UP * 0.12),
            run_time=0.5,
        )
        self.wait(1.1)

        # ══ 02 FP32 ════════════════════════════════════════════════
        pi, pj = PICK
        pick_cell, pick_val = cells[pi][pj], new_vals[pi][pj]
        pick_box = SurroundingRectangle(pick_cell, color=LIME, buff=0.06, stroke_width=3)
        self.play(Create(pick_box), pick_val.animate.set_color(LIME), run_time=0.45)
        self.wait(0.2)

        big = num("0.7", size=56).move_to([0, NUM_Y, 0])
        bits = fp32_bits(FP_VALUE)
        assert bits == "00111111001100110011001100110011"   # 0.7f = 0x3F333333

        total_w = bit_left(31, 0) + BIT_W
        x0 = -total_w / 2
        bit_mobs = VGroup()
        for k, b in enumerate(bits):
            c = Rectangle(width=BIT_W, height=BIT_H)
            c.move_to([bit_left(k, x0) + BIT_W / 2, BIT_Y, 0])
            if b == "1":
                c.set_fill(LIME, opacity=1).set_stroke(LIME, width=2)
                d = Text("1", font=MONO, font_size=32, weight=BOLD, color=BG)
            else:
                c.set_fill(PANEL, opacity=1).set_stroke(EDGE, width=2)
                d = Text("0", font=MONO, font_size=32, color=GRAY)
            bit_mobs.add(VGroup(c, d.move_to(c)))

        brackets, labels, counts = VGroup(), VGroup(), VGroup()
        by = BIT_Y - BIT_H / 2 - 0.14
        for a, b, name in GROUPS:
            l = bit_left(a, x0)
            r = bit_left(b - 1, x0) + BIT_W
            brackets.add(VGroup(
                Line([l, by, 0], [r, by, 0]),
                Line([l, by, 0], [l, by + 0.1, 0]),
                Line([r, by, 0], [r, by + 0.1, 0]),
            ).set_stroke(SOFT, width=2))
            cx = (l + r) / 2
            labels.add(body(name, color=WHITE, weight=SEMIBOLD).move_to([cx, by - 0.4, 0]))
            counts.add(body(f"{b - a}비트", color=GRAY).move_to([cx, by - 0.88, 0]))

        cap2 = body("FP32 = 32비트 소수점 숫자", t2c={"FP32": LIME})
        cap2.move_to([0, CAP_Y, 0]).align_to([X_LEFT, 0, 0], LEFT)

        others = VGroup(*[v for k, col in enumerate(new_vals) for m, v in enumerate(col) if (k, m) != PICK])
        self.play(
            # 나머지는 앞쪽 절반에 사라져서 위로 올라가는 숫자와 겹쳐 보이지 않게
            FadeOut(VGroup(cells, others, ghosts, dots, rgb, instr, wiring, ghost_wiring, cap1, pick_box),
                    rate_func=lambda t: smooth(min(1.0, t / 0.5))),
            ReplacementTransform(pick_val, big),
            *heading_to(heads[0], False),                 # 01 은 회색으로
            FadeIn(heads[1], shift=UP * 0.12),
            run_time=0.9,
        )
        self.play(
            LaggedStart(*[FadeIn(m, target_position=big.get_center(), scale=0.4) for m in bit_mobs],
                        lag_ratio=0.04),
            run_time=1.2,
        )
        self.play(
            LaggedStart(*[
                AnimationGroup(Create(brackets[g]), FadeIn(labels[g], shift=UP * 0.1),
                               FadeIn(counts[g], shift=UP * 0.1))
                for g in range(3)
            ], lag_ratio=0.35),
            run_time=1.1,
        )
        self.play(FadeIn(cap2, shift=UP * 0.12), run_time=0.5)
        self.wait(1.3)

        # ══ 03 CUDA 코어 ═══════════════════════════════════════════
        # 작은 레인 묶음 (숫자 대신 칸 밝기로)
        lanes = VGroup()
        for i, px in enumerate(PIXELS):
            col = VGroup()
            for j, v in enumerate(px):
                s = Square(C_CELL).move_to([X_LEFT + C_CELL / 2 + i * C_PITCH,
                                            MID_Y + (1 - j) * (C_CELL + GAP_Y), 0])
                s.set_fill(SOFT, opacity=0.1 + 0.6 * v).set_stroke(EDGE, width=1.5)
                col.add(s)
            lanes.add(col)
        lanes_lab = body("벡터 데이터", color=SOFT).move_to([0, LABEL_Y, 0]).align_to(lanes, LEFT)

        cores = VGroup()
        for r in range(CORE_ROWS):
            for c in range(CORE_COLS):
                sq = Square(CORE).move_to([GRID_X0 + CORE / 2 + c * CORE_PITCH,
                                           MID_Y + (1.5 - r) * CORE_PITCH, 0])
                sq.set_fill(LIME, opacity=0.08).set_stroke(LIME, width=1.5, opacity=0.45)
                cores.add(sq)
        grid_lab = body("GPU 안의 CUDA 코어", color=LIME, weight=SEMIBOLD,
                        t2c={"GPU 안의": WHITE})
        grid_lab.move_to([0, LABEL_Y, 0]).align_to(cores, LEFT)

        arrow = Arrow([lanes.get_right()[0] + 0.35, MID_Y, 0], [GRID_X0 - 0.4, MID_Y, 0], buff=0,
                      color=SOFT, stroke_width=5, max_tip_length_to_length_ratio=0.3, tip_length=0.22)

        cap3 = body("코어마다 FP32 a × b + c, 모두 동시에",
                    t2f={"a × b + c": LABEL}, t2c={"a × b + c": LIME, "동시에": LIME})
        cap3.move_to([0, CAP_Y, 0]).align_to([X_LEFT, 0, 0], LEFT)

        self.play(
            FadeOut(VGroup(bit_mobs, brackets, labels, counts, cap2), shift=UP * 0.1),
            *heading_to(heads[1], False),
            FadeIn(heads[2], shift=UP * 0.12),
            run_time=0.5,
        )
        # 0.7 은 다시 수많은 숫자 중 하나로: 작은 레인 묶음의 제자리 칸으로 들어간다
        self.play(
            big.animate.move_to(lanes[pi][pj]).scale(0.35).set_opacity(0),
            LaggedStart(*[FadeIn(col, shift=UP * 0.1) for col in lanes], lag_ratio=0.06),
            FadeIn(lanes_lab, shift=UP * 0.1),
            run_time=0.8,
        )
        self.remove(big)
        self.play(
            GrowArrow(arrow),
            LaggedStart(*[GrowFromCenter(c) for c in cores], lag_ratio=0.006),
            FadeIn(grid_lab, shift=UP * 0.1),
            run_time=0.9,
        )

        # 레인 8개 → 코어 8개 (같은 줄에 나란히)
        targets = [cores[MAP_ROW * CORE_COLS + i] for i in range(8)]
        fly = []
        for i in range(8):
            ghost = lanes[i].copy()
            fly.append(AnimationGroup(
                ghost.animate.move_to(targets[i]).scale(0.3).set_opacity(0),
                targets[i].animate.set_fill(opacity=0.7).set_stroke(opacity=1),
            ))
        self.play(LaggedStart(*fly, lag_ratio=0.08), run_time=1.0)

        # 나머지 코어도 데이터를 받음 (왼쪽 위 → 오른쪽 아래 물결)
        rest = [k for k in range(len(cores)) if k // CORE_COLS != MAP_ROW or k % CORE_COLS >= 8]
        rest.sort(key=lambda k: (k % CORE_COLS) + (k // CORE_COLS))
        self.play(
            LaggedStart(*[cores[k].animate.set_fill(opacity=0.7).set_stroke(opacity=1) for k in rest],
                        lag_ratio=0.01),
            run_time=0.8,
        )

        # 모든 코어가 동시에 a × b + c 한 번 → 결과가 레인에 돌아옴
        for n in range(2):
            extra = []
            if n == 0:
                extra = [FadeIn(cap3, shift=UP * 0.12)]
                extra += [lanes[i][j].animate.set_fill(opacity=0.1 + 0.6 * outs[i][j])
                          for i in range(8) for j in range(3)]
            self.play(*[c.animate.scale(1.18).set_fill(opacity=1) for c in cores], *extra,
                      run_time=0.22, rate_func=rush_from)
            self.play(*[c.animate.scale(1 / 1.18).set_fill(opacity=0.8) for c in cores],
                      run_time=0.3, rate_func=smooth)
            self.wait(0.12)

        # 끝 화면: 세 이름표를 모두 밝게
        self.play(
            *heading_to(heads[0], True),
            *heading_to(heads[1], True),
            run_time=0.5,
        )
        self.wait(2.0)

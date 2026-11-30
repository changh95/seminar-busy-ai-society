"""슬라이드 39 "길을 넓히지 말고, 덜 다니게 하자": 전략 세 가지를 클릭마다 영상 하나씩.

  NpuSram      01 SRAM           코어마다 SRAM(라임)이 작게 있다가 크게 자란다. HBM은 칩 밖 멀리, 흐리게.
                                 데이터(흰 점)는 코어 안 연산부 ↔ SRAM 사이만 오가고, HBM까지는 가끔 한 번.
  NpuNoc       02 NoC            SRAM은 흐려지고 코어 사이 도로망(NoC)이 켜진다. 패킷이 옆 코어로 한 칸씩
                                 바로 건너간다. 왼쪽 회색 줄: GPU는 L2를 거쳐야 함.
  NpuSystolic  03 시스톨릭 어레이  가운데 코어의 행렬 엔진으로 확대 → 4×4 PE(보라). A(흰 점)는 왼쪽에서,
                                 B(라임 점)는 위에서 한 박자씩 밀려 들어오고, PE마다 부분합이 쌓여 보라가 진해진다.
                                 고리를 친 A 값 하나가 PE 4개를 지나며 ×1 → ×4 로 다시 쓰인다.

세 영상은 이어서 틀면 끊김이 없다: 각 장면은 앞 장면의 마지막 화면에서 시작한다.
칩 그림(Chip, route, packet_anim)은 지난 lightning talk
(20261121-pytorch-kr-lightning-talk/animations/blackhole.py)의 것을 이 덱의 색·글꼴로 옮겨 단순화했다.

빌드 (animations/ 폴더에서):
    ../.venv/bin/manim npu_strategies.py NpuSram NpuNoc NpuSystolic
결과: media/videos/npu_strategies/600p30/{NpuSram,NpuNoc,NpuSystolic}.mp4 (1728x600, 30fps)

웹용 인코딩 + 포스터(마지막 프레임):
    for s in sram:NpuSram noc:NpuNoc systolic:NpuSystolic; do
      n=${s%%:*}; c=${s##*:}
      ffmpeg -y -i media/videos/npu_strategies/600p30/$c.mp4 -an -c:v libx264 -preset slow -crf 20 \\
        -pix_fmt yuv420p -movflags +faststart ../assets/video/npu-$n.mp4
      ffmpeg -y -sseof -0.1 -i ../assets/video/npu-$n.mp4 -update 1 -q:v 2 ../assets/video/npu-$n.jpg
    done
"""
import numpy as np
from manim import *
from style import *  # manim 뒤에 불러와야 덱 색(PURPLE, WHITE, GRAY ...)이 이긴다

# 슬라이드 39의 영상 칸(1728x600)을 그대로 채운다. 1 단위 = 100 px
config.pixel_width = 1728
config.pixel_height = 600
config.frame_rate = 30
config.frame_width = 17.28
config.frame_height = 6.0

CHIP_FILL = "#121212"   # 다이 안쪽 (덱 39장 SVG의 .chip)
CORE_FILL = "#181818"   # 코어 바탕
FRAME_C = "#3A3A3A"     # 코어 테두리
LANE_C = "#333333"      # 꺼진 NoC 링크, 시스톨릭 배선

# ── 왼쪽 이름표 칸 ────────────────────────────────────────────────
X_LEFT = -8.16          # 왼쪽 여백 48 px
NUM_BASE = 1.97         # 번호·제목 글자 밑줄 (번호 위끝 ≈ 2.45, 위 여백 ≈ 55 px)
LINES_TOP = 1.42        # 두 줄 요약의 위끝
HEAD_SIZE = 46          # 번호/제목 (한글 높이 ≈ 60 px)
LINE_SIZE = 38          # 두 줄 요약 (≈ 49 px)
SUB_SIZE = 32           # 보조 줄, 그림 속 글자 (한글 ≈ 41 px)
COL_EDGE = -2.62        # 이름표 칸 오른쪽 끝. 확대할 때 칩이 이 선 뒤로 사라진다

LABELS = {
    1: ("01", "SRAM", ["칩 안의", "SRAM을 크게"], "HBM보다 훨씬 빠른 메모리", None),
    2: ("02", "NoC", ["코어끼리", "직접 데이터 전달"], "Network-on-Chip", "GPU는 L2를 거쳐야 함"),
    3: ("03", "시스톨릭 어레이", ["행렬 연산 중", "데이터 재사용 극대화"], None, None),
}

# ── 칩: 코어 3 × 5 ────────────────────────────────────────────────
ROWS, COLS = 3, 5
TILE, GAP = 0.92, 0.42
PITCH = TILE + GAP
DIE_PAD = 0.25
DIE_W = COLS * PITCH - GAP + 2 * DIE_PAD
DIE_H = ROWS * PITCH - GAP + 2 * DIE_PAD
DIE_C = np.array([-2.45 + DIE_W / 2, -2.45 + DIE_H / 2, 0])   # 왼쪽 아래 (-2.45, -2.45)
INSET = 0.08            # 코어 테두리 ↔ 안쪽 블록
COMP_W = 0.24           # 연산부 폭
INNER_H = TILE - 2 * INSET
SRAM_W = TILE - 2 * INSET - COMP_W - 0.06
SRAM_SMALL_H = 0.16     # 처음(작은 SRAM) 높이
HBM_X = 7.05
ZOOM_CORE = (1, 2)      # 03에서 확대하는 코어 (다이 한가운데)

# ── 시스톨릭 어레이 4 × 4 ─────────────────────────────────────────
N = 4
P = 0.82                # PE 간격
PE_S = 0.62             # PE 크기
X0, Y0 = -0.9, 0.92     # PE(0, 0) 가운데
OFF = 0.16              # A는 PE 가운데보다 위로, B는 왼쪽으로 지나가서 서로 겹치지 않는다
TOK_R = 0.085
TRACK = 3               # 따라가며 세는 A 값: 맨 아래 줄의 첫 값 A[3][0]
ANN_X = 3.0             # 오른쪽 설명 칸 왼쪽 끝


# ══ 공통 글자 ════════════════════════════════════════════════════
def body(text, size=SUB_SIZE, color=WHITE, weight=MEDIUM, **kw):
    return Text(text, font=BODY, font_size=size, weight=weight, color=color, **kw)


def body_on_baseline(text, baseline_y, **kw):
    """본문 글자를 밑줄(baseline)에 맞춰 놓는다. 앞에 'H'를 붙여 그 바닥을 밑줄로 쓰고 지운다."""
    t = body("H" + text, **kw)
    t.shift(UP * (baseline_y - t[0].get_bottom()[1]))
    t.remove(t[0])
    return t


class Label(VGroup):
    """왼쪽 이름표: 라임 JetBrains Mono 번호 + 흰 제목, 두 줄 요약, 보조 줄(SOFT), 덧붙임(GRAY)."""

    def __init__(self, n, head, lines, sub=None, extra=None):
        nn = Text(n, font=MONO, font_size=HEAD_SIZE, color=LIME)
        nn.shift(np.array([X_LEFT - nn.get_left()[0], NUM_BASE - nn.get_bottom()[1], 0]))
        hh = body_on_baseline(head, NUM_BASE, size=HEAD_SIZE, weight=BOLD)
        hh.shift(RIGHT * (nn.get_right()[0] + 0.26 - hh.get_left()[0]))
        self.head = VGroup(nn, hh)

        self.lines = VGroup(*[body(t, LINE_SIZE, WHITE, SEMIBOLD) for t in lines])
        self.lines.arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        self.lines.shift(np.array([X_LEFT - self.lines.get_left()[0], LINES_TOP - self.lines.get_top()[1], 0]))
        parts, last = [self.head, self.lines], self.lines

        self.sub = self.extra = None
        if sub:
            self.sub = body(sub, SUB_SIZE, SOFT).next_to(last, DOWN, buff=0.3, aligned_edge=LEFT)
            parts.append(self.sub)
            last = self.sub
        if extra:
            self.extra = body(extra, SUB_SIZE, GRAY).next_to(last, DOWN, buff=0.16, aligned_edge=LEFT)
            parts.append(self.extra)
        super().__init__(*parts)
        self.set_z_index(9)


def swap(old, new, parts=None):
    """이름표 바꾸기: 앞 이름표는 위로 빠지고 새 이름표가 아래에서 올라온다."""
    parts = parts if parts is not None else [p for p in (new.head, new.lines, new.sub) if p is not None]
    return LaggedStart(
        FadeOut(old, shift=UP * 0.15),
        AnimationGroup(*[FadeIn(p, shift=UP * 0.15) for p in parts]),
        lag_ratio=0.9,   # 앞 이름표가 거의 빠진 뒤에 새 이름표 (겹치면 글자가 뒤엉킨다)
    )


def backdrop():
    """이름표 칸을 덮는 배경색 판. 03에서 칩을 확대할 때 이 선 뒤로 잘려 나간다."""
    r = Rectangle(width=COL_EDGE + 9.0, height=6.4).set_fill(BG, 1).set_stroke(width=0)
    return r.move_to([(COL_EDGE - 9.0) / 2, 0, 0]).set_z_index(8)


# ══ 칩 (lightning talk 의 Chip 을 단순화) ════════════════════════════
def tile_center(r, c):
    return DIE_C + np.array([(c - (COLS - 1) / 2) * PITCH, ((ROWS - 1) / 2 - r) * PITCH, 0])


# 상태 = 메서드 사슬. m 에 바로 쓰거나 m.animate 에 써서 애니메이션으로 만든다 (두 경우 결과가 같다)
def sram_small(m):
    return m.set_fill(LIME, 0.10).set_stroke(LIME, 2, 0.5)


def sram_big(m):
    return m.set_fill(LIME, 0.22).set_stroke(LIME, 3, 1.0)


def sram_dim(m):
    return m.set_fill(LIME, 0.05).set_stroke(LIME, 2, 0.25)


def link_dim(m):
    return m.set_stroke(LANE_C, 5, 1.0)


def link_lit(m):
    return m.set_stroke(LIME, 6, 0.9)


def sram_rect(r, c, big=True):
    ctr = tile_center(r, c)
    h = INNER_H if big else SRAM_SMALL_H
    m = RoundedRectangle(corner_radius=0.05, width=SRAM_W, height=h)
    m.move_to([ctr[0] + TILE / 2 - INSET - SRAM_W / 2, ctr[1] - INNER_H / 2 + h / 2, 0])
    return (sram_big if big else sram_small)(m).set_z_index(3)


class Chip:
    """세 장면이 공유하는 칩 그림: 다이, 코어(연산부 + SRAM), NoC 링크, 칩 밖 HBM."""

    def __init__(self):
        self.die = RoundedRectangle(corner_radius=0.16, width=DIE_W, height=DIE_H).move_to(DIE_C)
        self.die.set_fill(CHIP_FILL, 1).set_stroke(GRAY, 2.5)

        self.cells = [(r, c) for r in range(ROWS) for c in range(COLS)]
        self.frame, self.comp, self.sram, self.sram0 = {}, {}, {}, {}
        for r, c in self.cells:
            ctr = tile_center(r, c)
            f = RoundedRectangle(corner_radius=0.08, width=TILE, height=TILE).move_to(ctr)
            self.frame[(r, c)] = f.set_fill(CORE_FILL, 1).set_stroke(FRAME_C, 2).set_z_index(2)
            k = RoundedRectangle(corner_radius=0.04, width=COMP_W, height=INNER_H)
            k.move_to([ctr[0] - TILE / 2 + INSET + COMP_W / 2, ctr[1], 0])
            self.comp[(r, c)] = k.set_fill(RULE, 1).set_stroke(SOFT, 2).set_z_index(3)
            self.sram[(r, c)] = sram_rect(r, c, big=True)
            self.sram0[(r, c)] = sram_rect(r, c, big=False)

        # NoC 링크: 옆 코어끼리만 (lightning talk 의 mesh 를 코어 사이 토막으로)
        self.links = {}
        for r, c in self.cells:
            a = tile_center(r, c)
            if c + 1 < COLS:
                self.links[((r, c), (r, c + 1))] = Line(a + RIGHT * TILE / 2, a + RIGHT * (PITCH - TILE / 2))
            if r + 1 < ROWS:
                self.links[((r, c), (r + 1, c))] = Line(a + DOWN * TILE / 2, a + DOWN * (PITCH - TILE / 2))
        for l in self.links.values():
            link_dim(l).set_z_index(1)

        # 칩 밖 HBM: 멀리, 흐리게
        y = DIE_C[1]
        front = RoundedRectangle(corner_radius=0.08, width=0.95, height=1.3).move_to([HBM_X, y, 0])
        back = front.copy().shift([0.12, 0.12, 0])
        back.set_fill("#151515", 1).set_stroke(GRAY, 2, 0.6)
        front.set_fill("#1C1C1C", 1).set_stroke(GRAY, 2.5)
        self.hbm = VGroup(back, front)
        self.hbm_label = Text("HBM", font=LABEL, weight=BOLD, font_size=34, color=SOFT)
        self.hbm_label.next_to(self.hbm, UP, buff=0.22).set_x(HBM_X)
        self.hbm_sub = body("칩 밖", SUB_SIZE, GRAY).next_to(front, DOWN, buff=0.26)
        self.wire = DashedLine([DIE_C[0] + DIE_W / 2, y, 0], [front.get_left()[0], y, 0], dash_length=0.12)
        self.wire.set_stroke(GRAY, 3)

        # SRAM 이름표: 맨 윗줄 두 번째 코어의 SRAM 을 가리킨다
        s = self.sram[(0, 1)]
        word = Text("SRAM", font=LABEL, weight=BOLD, font_size=36, color=LIME)
        note = body("코어마다", SUB_SIZE, SOFT)
        note.shift(UP * (word.get_bottom()[1] - note.get_bottom()[1]))   # 대략 같은 밑줄
        note.next_to(word, RIGHT, buff=0.22, coor_mask=np.array([1, 0, 0]))
        tag = VGroup(word, note)
        tag.shift(np.array([s.get_x() - word.get_x(), 2.2 - word.get_y(), 0]))
        leader = Line([s.get_x(), tag.get_bottom()[1] - 0.08, 0], [s.get_x(), s.get_top()[1] + 0.03, 0])
        leader.set_stroke(LIME, 2.5)
        self.callout = VGroup(tag, leader).set_z_index(4)

    def link(self, a, b):
        return self.links.get((a, b)) or self.links[(b, a)]

    def body_mobs(self):
        """늘 보이는 부분: 다이, 코어, HBM."""
        return [self.die, *self.frame.values(), *self.comp.values(),
                self.wire, self.hbm, self.hbm_label, self.hbm_sub]


def after_sram(chip):
    """NpuSram 의 마지막 화면 → (이름표, 나머지)."""
    return Label(*LABELS[1]), [*chip.body_mobs(), *chip.sram.values(), chip.callout]


def after_noc(chip):
    """NpuNoc 의 마지막 화면 → (이름표, 나머지)."""
    for s in chip.sram.values():
        sram_dim(s)
    for l in chip.links.values():
        link_lit(l)
    return Label(*LABELS[2]), [*chip.body_mobs(), *chip.sram.values(), *chip.links.values()]


# NoC: dimension-order routing (X 먼저, 다음 Y). lightning talk 의 route() 에서 torus 를 뺐다
def route(src, dst):
    (r, c), (tr, tc) = src, dst
    path = [src]
    while c != tc:
        c += 1 if tc > c else -1
        path.append((r, c))
    while r != tr:
        r += 1 if tr > r else -1
        path.append((r, c))
    return path


# 주의 (lightning talk 와 같음): d.animate 는 구간마다 바로 애니메이션으로 만들어야 한다.
# AnimationGroup 에 넣는 순간 만들어지므로 여기서는 구간마다 AnimationGroup 으로 감싼다.
def packet_anim(chip, src, dst, hop=0.22):
    path = route(src, dst)
    d = Dot(tile_center(*src), radius=0.1, color=WHITE).set_z_index(10)
    steps = [FadeIn(d, scale=0.4, run_time=0.2)]
    for a, b in zip(path, path[1:]):
        steps.append(AnimationGroup(
            d.animate(rate_func=linear).move_to(tile_center(*b)),
            chip.link(a, b).animate(rate_func=there_and_back).set_stroke(WHITE, 9, 1.0),
            run_time=hop,
        ))
    steps.append(AnimationGroup(
        FadeOut(d, scale=0.4),
        chip.frame[dst].animate(rate_func=there_and_back).set_stroke(LIME, 4),
        run_time=0.4,
    ))
    return Succession(*steps)


# ══ 01 SRAM ═════════════════════════════════════════════════════
class NpuSram(Scene):
    def construct(self):
        chip = Chip()
        lab = Label(*LABELS[1])
        self.add(backdrop())

        # 칩: 코어마다 연산부 + 작은 SRAM
        tiles = [VGroup(chip.frame[k], chip.comp[k], chip.sram0[k]) for k in chip.cells]
        self.play(FadeIn(lab.head, shift=UP * 0.15), FadeIn(lab.lines, shift=UP * 0.15),
                  Create(chip.die), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(t, scale=0.85) for t in tiles], lag_ratio=0.06), run_time=0.9)

        # 칩 밖 멀리 HBM
        self.play(Create(chip.wire), FadeIn(chip.hbm, shift=LEFT * 0.2),
                  FadeIn(chip.hbm_label), FadeIn(chip.hbm_sub), FadeIn(lab.sub, shift=UP * 0.1),
                  run_time=0.7)

        # SRAM 을 크게
        self.play(*[ReplacementTransform(chip.sram0[k], chip.sram[k]) for k in chip.cells],
                  FadeIn(chip.callout, shift=DOWN * 0.1), run_time=1.0)

        # 데이터는 코어 안에서 연산부 ↔ SRAM 만 오간다. HBM 은 한 번만 다녀온다
        T, HZ = 3.2, 1.5
        t = ValueTracker(0)
        rng = np.random.default_rng(3)
        dots = VGroup()
        for k in chip.cells:
            a, b = chip.sram[k].get_center(), chip.comp[k].get_center()
            ph = rng.uniform(0, 1)
            d = Dot(radius=0.07, color=WHITE).set_z_index(10)
            d.add_updater(lambda m, a=a, b=b, ph=ph: m.move_to(
                a + (b - a) * (0.5 - 0.5 * np.cos(TAU * (HZ * t.get_value() + ph)))))
            dots.add(d)

        far_a = chip.hbm[1].get_center()
        far_b = chip.sram[(1, COLS - 1)].get_center()

        def far_alpha(x):
            u = x / T
            if u < 0.1:
                return 0.0
            if u < 0.45:
                return smooth((u - 0.1) / 0.35)
            if u < 0.55:
                return 1.0
            if u < 0.9:
                return 1.0 - smooth((u - 0.55) / 0.35)
            return 0.0

        far = Dot(radius=0.075, color=GRAY).set_z_index(10)
        far.add_updater(lambda m: m.move_to(far_a + (far_b - far_a) * far_alpha(t.get_value())))
        dots.update()
        far.update()

        self.play(FadeIn(dots), FadeIn(far), run_time=0.3)
        self.play(t.animate.set_value(T), run_time=T, rate_func=linear)
        self.play(FadeOut(dots), FadeOut(far), run_time=0.3)
        self.wait(1.5)


# ══ 02 NoC ══════════════════════════════════════════════════════
class NpuNoc(Scene):
    def construct(self):
        chip = Chip()
        old, mobs = after_sram(chip)
        self.add(backdrop(), old, *mobs)
        lab = Label(*LABELS[2])

        # 이름표 바꾸고 SRAM 은 한발 물러난다
        self.play(swap(old, lab), *[sram_dim(s.animate) for s in chip.sram.values()],
                  FadeOut(chip.callout), run_time=0.9)

        # 코어 사이 도로망이 깔리고, 왼쪽 위에서부터 불이 켜진다
        links = list(chip.links.items())
        self.play(LaggedStart(*[Create(l) for _, l in links], lag_ratio=0.03), run_time=0.6)
        links.sort(key=lambda kv: kv[0][0][0] + kv[0][0][1] + 0.5 * (kv[0][1][0] - kv[0][0][0]))
        self.play(LaggedStart(*[link_lit(l.animate) for _, l in links], lag_ratio=0.05),
                  FadeIn(lab.extra, shift=UP * 0.1), run_time=0.9)

        # 패킷 하나를 천천히: 옆 코어로 한 칸씩 바로 건너간다
        self.play(packet_anim(chip, (1, 0), (1, 3), hop=0.3))

        # 여러 패킷이 동시에 (같은 링크를 같은 때 쓰지 않게 고른 경로)
        burst = [((0, 0), (0, 3)), ((2, 4), (2, 1)), ((0, 4), (2, 4)), ((2, 0), (1, 2)),
                 ((1, 4), (1, 1)), ((0, 2), (2, 3))]
        self.play(LaggedStart(*[packet_anim(chip, s, d) for s, d in burst], lag_ratio=0.32))
        for _, l in links:   # 깜빡임이 겹쳐 남은 링크가 없게 (03 시작 화면과 같아야 한다)
            link_lit(l)
        self.wait(1.5)


# ══ 03 시스톨릭 어레이 ═══════════════════════════════════════════
def pe_c(i, j):
    return np.array([X0 + j * P, Y0 - i * P, 0])


def a_pos(i, col):
    """A 값(왼쪽 → 오른쪽)이 i 행에서 col 번째 칸에 있을 때 위치. col = -1 은 들어오기 직전 칸."""
    return np.array([X0 + col * P, Y0 - i * P + OFF, 0])


def b_pos(row, j):
    """B 값(위 → 아래)이 j 열에서 row 번째 칸에 있을 때 위치."""
    return np.array([X0 + j * P - OFF, Y0 - row * P, 0])


class NpuSystolic(Scene):
    def construct(self):
        chip = Chip()
        old, mobs = after_noc(chip)
        self.add(backdrop(), old, *mobs)
        lab = Label(*LABELS[3])

        # 가운데 코어의 연산부 = 행렬 엔진 (보라)
        comp = chip.comp[ZOOM_CORE]
        self.play(swap(old, lab),
                  comp.animate.set_fill(PURPLE, 0.35).set_stroke(PURPLE, 3),
                  chip.frame[ZOOM_CORE].animate.set_stroke(PURPLE, 3),
                  run_time=0.9)

        # ── 확대: 칩은 커지며 사라지고, 연산부가 PE 4×4 판이 된다 ──
        pes = [[RoundedRectangle(corner_radius=0.06, width=PE_S, height=PE_S).move_to(pe_c(i, j))
                .set_fill(PURPLE, 0.06).set_stroke(PURPLE, 2.5).set_z_index(3)
                for j in range(N)] for i in range(N)]
        grid = VGroup(*[pe for row in pes for pe in row])
        box = SurroundingRectangle(grid, buff=0.16, corner_radius=0.1)
        box.set_stroke(PURPLE, 2.5, 0.55).set_fill(PURPLE, 0.04).set_z_index(2)
        lanes = VGroup(
            *[Line(a_pos(i, -1.6), a_pos(i, 3.55)) for i in range(N)],
            *[Line(b_pos(-1.6, j), b_pos(3.55, j)) for j in range(N)],
        ).set_stroke(LANE_C, 2).set_z_index(1)

        rest = VGroup(*[m for m in mobs if m is not comp])
        tc = tile_center(*ZOOM_CORE)
        self.play(rest.animate.scale(3.2, about_point=tc).set_opacity(0),
                  ReplacementTransform(comp, box), run_time=1.3)
        self.remove(rest)

        a_lab = Text("A", font=LABEL, weight=BOLD, font_size=40, color=WHITE)
        a_lab.move_to([X0 - 1.75 * P, Y0 - 1.5 * P, 0])
        b_lab = Text("B", font=LABEL, weight=BOLD, font_size=40, color=LIME)
        b_lab.move_to([X0 + 1.5 * P, Y0 + 1.65 * P, 0])

        ann1 = body("코어 하나 속 행렬 엔진", SUB_SIZE, GRAY)
        swatch = RoundedRectangle(corner_radius=0.05, width=0.32, height=0.32)
        swatch.set_fill(PURPLE, 0.5).set_stroke(PURPLE, 2.5)
        ann2 = VGroup(swatch, body("PE: 곱하고 더해 쌓기", SUB_SIZE, SOFT, t2f={"PE": LABEL})).arrange(RIGHT, buff=0.2)
        ann1.move_to([0, b_lab.get_y(), 0]).align_to([ANN_X, 0, 0], LEFT)
        ann2.move_to([0, Y0 + 0.1, 0]).align_to([ANN_X, 0, 0], LEFT)

        self.play(LaggedStart(*[GrowFromCenter(pe) for pe in grid], lag_ratio=0.04),
                  Create(lanes), FadeIn(a_lab), FadeIn(b_lab),
                  FadeIn(ann1, shift=UP * 0.1), FadeIn(ann2, shift=UP * 0.1), run_time=0.8)

        # ── 박자마다 A 는 한 칸 오른쪽, B 는 한 칸 아래 ──
        # A[i][k] 는 t = i + k 에 PE(i, 0) 에 들어오고, B[k][j] 는 t = k + j 에 PE(0, j) 에 들어온다.
        # 그러면 PE(i, j) 에서는 t = i + j + k 에 A[i][k] 와 B[k][j] 가 만나 곱해져 부분합에 더해진다.
        a_tok, b_tok = {}, {}
        count = [[0] * N for _ in range(N)]
        ring = Circle(radius=0.17).set_stroke(WHITE, 2.5).set_z_index(11)   # 따라가는 A 값의 고리
        badge = None
        marks = VGroup()                                                    # 그 값을 쓴 PE 표시

        def new_tokens(t):
            """t 에 '들어오기 직전 칸'에 나타나는 값들."""
            out = []
            for i in range(N):
                for k in range(N):
                    if t - i - k == -1:
                        d = Dot(a_pos(i, -1), radius=TOK_R, color=WHITE).set_z_index(10)
                        a_tok[(i, k)] = d
                        out.append(FadeIn(d, scale=0.4))
                        if (i, k) == (TRACK, 0):
                            ring.move_to(d)
                            out.append(Create(ring))
            for k in range(N):
                for j in range(N):
                    if t - j - k == -1:
                        d = Dot(b_pos(-1, j), radius=TOK_R, color=LIME).set_z_index(10)
                        b_tok[(k, j)] = d
                        out.append(FadeIn(d, scale=0.4))
            return out

        self.play(*new_tokens(-1), run_time=0.25)

        flashed = []
        for t in range(0, 2 * (N - 1) + N + 1):          # 0 … 10: 마지막 박자는 모두 빠져나가기
            anims = [pe.animate.set_stroke(PURPLE, 2.5) for pe in flashed]
            gone = []
            for (i, k), d in list(a_tok.items()):
                col = t - i - k
                if col >= N:                               # 오른쪽으로 빠져나가며 사라진다
                    anims.append(d.animate.move_to(a_pos(i, N - 0.45)).set_opacity(0))
                    gone.append(d)
                    del a_tok[(i, k)]
                    if (i, k) == (TRACK, 0):
                        anims.append(ring.animate.move_to(a_pos(i, N - 0.45)).set_opacity(0))
                        gone.append(ring)
                else:
                    anims.append(d.animate.move_to(a_pos(i, col)))
                    if (i, k) == (TRACK, 0):
                        anims.append(ring.animate.move_to(a_pos(i, col)))
                        if badge is not None:
                            anims.append(badge.animate.set_x(pe_c(i, col)[0]))
            for (k, j), d in list(b_tok.items()):
                row = t - j - k
                if row >= N:                               # 아래로 빠져나가며 사라진다
                    anims.append(d.animate.move_to(b_pos(N - 0.45, j)).set_opacity(0))
                    gone.append(d)
                    del b_tok[(k, j)]
                else:
                    anims.append(d.animate.move_to(b_pos(row, j)))
            anims += new_tokens(t)
            self.play(*anims, run_time=0.24)
            self.remove(*gone)

            # 만난 A·B 를 곱해 부분합에 더한다: PE 가 번쩍이고 보라가 한 단계 진해진다
            flashed = []
            macs = []
            for i in range(N):
                for j in range(N):
                    if 0 <= t - i - j < N:
                        count[i][j] += 1
                        pe = pes[i][j]
                        macs.append(pe.animate.set_fill(PURPLE, 0.06 + 0.19 * count[i][j]).set_stroke(WHITE, 3.5))
                        flashed.append(pe)
            col = t - TRACK                                # 따라가는 A[3][0] 이 지금 있는 열
            if 0 <= col < N:
                pe = pes[TRACK][col]
                m = RoundedRectangle(corner_radius=0.09, width=PE_S + 0.13, height=PE_S + 0.13)
                m.move_to(pe).set_stroke(WHITE, 2.5, 0.9).set_z_index(4)
                marks.add(m)
                macs.append(Create(m))
                txt = Text(f"×{col + 1}", font=MONO, font_size=32, color=WHITE).set_z_index(10)
                txt.move_to([pe.get_x(), Y0 - (N - 1) * P - 0.66, 0])
                if badge is None:
                    badge = txt
                    macs.append(FadeIn(badge, scale=0.6))
                else:
                    macs.append(Transform(badge, txt))
            if macs:
                self.play(*macs, run_time=0.14)

        # ── 끝: 값 하나를 PE 4개가 다시 쓴다 ──
        final = VGroup(
            body("한 번 읽은 값을", 36, WHITE, SEMIBOLD),
            body("PE 4개가 재사용", 36, WHITE, SEMIBOLD, t2c={"PE 4개": PURPLE}, t2f={"PE": LABEL}),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        final.move_to([0, -1.35, 0]).align_to([ANN_X, 0, 0], LEFT)
        self.play(*[pe.animate.set_stroke(PURPLE, 2.5) for pe in flashed],
                  FadeIn(final, shift=UP * 0.12), run_time=0.5)
        self.wait(1.5)

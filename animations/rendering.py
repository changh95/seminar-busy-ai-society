"""GPU는 원래 게임용 — 3D 게임 메쉬를 2D 이미지로 렌더링하는 과정.

슬라이드 오른쪽 칸에 들어가는 960x620, 30fps 영상.
3D→2D 투영은 ThreeDScene 대신 numpy로 직접 계산한다
(회전 → 원근 나눗셈 → 뒷면 제거 → 칸 채우기(래스터화) + 깊이 비교(Z-buffer)).

장면 흐름
  01 3D 세상        삼각형으로 된 공(정이십면체)이 돈다
  02 2D 화면에 투영  시점(눈)과 화면이 나타나고, 눈에서 꼭짓점으로 선을 그어 화면에 맺힌다
                    → 카메라가 눈 위치로 날아가 화면을 정면으로 본다
  03 래스터화        삼각형이 덮는 칸을 채운다 (라임 = 지금 그리는 삼각형)
  04 Z-buffer       겹치는 칸은 앞에 있는 삼각형만 그린다
  05 촘촘한 삼각형    삼각형을 잘게 나누고 화면 칸도 촘촘하게 → 매끈한 그림
  끝 화면           3D 세상 → 2D 화면

빌드 (animations/ 폴더에서):
  ../.venv/bin/manim rendering.py Rendering
"""
import numpy as np
from manim import *
from manim.utils.iterables import list_update

from style import *

# ── 출력 크기: 960x620, 1 unit = 100 px ─────────────────────────────
config.pixel_width = 960
config.pixel_height = 620
config.frame_width = 9.6
config.frame_height = 6.2
config.frame_rate = 30
config.background_color = BG

# 이 장면에서만 쓰는 색 (style.py는 건드리지 않음)
PANEL = "#151515"
FAR_FILL = "#4A4A4A"          # Z-buffer 장면의 뒤쪽 삼각형
FACE_DARK = 0x2A              # 면 음영: 가장 어두운 회색
FACE_LIGHT = 0x9A             # 면 음영: 가장 밝은 회색
N_SHADE = 33


def _hex(v):
    v = int(round(v))
    return f"#{v:02X}{v:02X}{v:02X}"


SHADES = [_hex(FACE_DARK + (FACE_LIGHT - FACE_DARK) * k / (N_SHADE - 1)) for k in range(N_SHADE)]
SHADES_RGB = np.array([[FACE_DARK + (FACE_LIGHT - FACE_DARK) * k / (N_SHADE - 1)] * 3
                       for k in range(N_SHADE)])
PANEL_RGB = np.array([0x15, 0x15, 0x15], float)
LIGHT_DIR = np.array([0.55, 0.75, -0.6])
LIGHT_DIR /= np.linalg.norm(LIGHT_DIR)

# ── 게임 카메라(시점)와 화면 ────────────────────────────────────────
EYE = np.array([0.0, 0.0, -4.0])     # 시점. 공(반지름 1)은 원점
GF = np.array([0.0, 0.0, 1.0])       # 앞
GR = np.array([-1.0, 0.0, 0.0])      # 오른쪽 (look_at 과 같은 규칙)
GU = np.array([0.0, 1.0, 0.0])       # 위
DS = 2.0                             # 시점 ~ 화면 거리
SH = DS / np.sqrt(15) / 0.85         # 화면 반높이 (공이 화면 높이의 85%)
SW = SH * 1.5                        # 화면 반너비 (3:2)
SC = EYE + DS * GF                   # 화면 중심
COLS, ROWS = 24, 16

# 정면에서 본 큰 화면 (03, 04 장면) — 칸 28px, 픽셀 경계에 딱 맞춤
CS = 0.28
BIG_C = np.array([0.0, -0.25])
BIG_W, BIG_H = COLS * CS, ROWS * CS          # 6.72 x 4.48
S_EYE = (BIG_W / 2) * DS / SW                # 눈 위치 카메라의 배율

# 끝 화면 배치 (05 장면)
SMALL_C = np.array([2.15, -0.05])
SMALL_W, SMALL_H = 4.5, 3.0                  # 450 x 300 px
SMALL_PX = (300, 450)
LEFT_C = np.array([-2.35, -0.05])
S_LEFT = 1.3 * np.sqrt(15)                   # 왼쪽 메쉬 반지름 ≈ 1.3
RES = [(24, 16), (48, 32), (96, 64), (192, 128)]

CAP_Y = 2.5
LINE_W = 1.0      # 칸 선
WIRE_W = 2.0      # 화면에 맺힌 선
EDGE_W = 1.3      # 3D 메쉬 모서리


# ── 메쉬 ─────────────────────────────────────────────────────────
def icosahedron():
    t = (1 + 5 ** 0.5) / 2
    v = np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0],
                  [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
                  [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], float)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    f = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11],
                  [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
                  [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9],
                  [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    # 모든 면이 바깥을 향하도록 감는 방향 맞추기
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    flip = np.einsum("ij,ij->i", np.cross(b - a, c - a), a + b + c) < 0
    f[flip] = f[flip][:, ::-1]
    return v, f


def subdivide(v, f):
    """삼각형 하나를 넷으로. 새 꼭짓점은 모서리 가운데(아직 구 위로 밀지 않음)."""
    verts = list(v)
    mids = {}

    def mid(a, b):
        key = (min(a, b), max(a, b))
        if key not in mids:
            mids[key] = len(verts)
            verts.append((v[a] + v[b]) / 2)
        return mids[key]

    nf = []
    for a, b, c in f:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        nf += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
    return np.array(verts), np.array(nf)


def build_levels(n=4):
    v, f = icosahedron()
    levels = [(v, v, f)]                       # (평평한 위치, 구 위 위치, 면)
    for _ in range(n - 1):
        flat, nf = subdivide(levels[-1][1], levels[-1][2])
        levels.append((flat, flat / np.linalg.norm(flat, axis=1, keepdims=True), nf))
    return levels


LEVELS = build_levels()


def mesh_verts(level, puff=1.0):
    flat, sph, _ = LEVELS[level]
    return flat + (sph - flat) * puff


def obj_rot(theta):
    """제자리에서 돌고(y축), 축은 살짝 시점 쪽으로 기울임."""
    ct, st = np.cos(theta), np.sin(theta)
    ry = np.array([[ct, 0, st], [0, 1, 0], [-st, 0, ct]])
    tl = np.radians(-22)
    rx = np.array([[1, 0, 0], [0, np.cos(tl), -np.sin(tl)], [0, np.sin(tl), np.cos(tl)]])
    return rx @ ry


# ── 카메라 / 투영 ─────────────────────────────────────────────────
def look_at(V, T):
    f = T - V
    f = f / np.linalg.norm(f)
    r = np.cross(f, [0.0, 1.0, 0.0])
    r = r / np.linalg.norm(r)
    u = np.cross(r, f)
    return f, r, u


# 보는 카메라(영상 카메라) 상태: 0 정면 → 1 비스듬히(시점·화면·공이 다 보임) → 2 시점 위치
CAM_STATES = [
    dict(T=np.array([0.0, 0.0, 0.0]), a=-18.0, e=10.0, d=10.0, s=19.0, c=np.array([0.0, -0.3])),
    dict(T=np.array([0.0, 0.0, -1.9]), a=-58.0, e=14.0, d=11.0, s=18.5, c=np.array([-0.2, -0.35])),
    dict(T=np.array([0.0, 0.0, 0.0]), a=0.0, e=0.0, d=4.0, s=S_EYE, c=BIG_C.copy()),
]


def cam_at(x):
    i = min(int(x), len(CAM_STATES) - 2)
    t = float(np.clip(x - i, 0, 1))
    A, B = CAM_STATES[i], CAM_STATES[i + 1]
    T = A["T"] + (B["T"] - A["T"]) * t
    a = np.radians(A["a"] + (B["a"] - A["a"]) * t)
    e = np.radians(A["e"] + (B["e"] - A["e"]) * t)
    d = np.exp(np.log(A["d"]) + (np.log(B["d"]) - np.log(A["d"])) * t)
    s = np.exp(np.log(A["s"]) + (np.log(B["s"]) - np.log(A["s"])) * t)
    c = A["c"] + (B["c"] - A["c"]) * t
    V = T + d * np.array([np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)])
    f, r, u = look_at(V, T)
    return dict(V=V, f=f, r=r, u=u, s=s, c=c)


def project(P, cam):
    D = np.atleast_2d(P) - cam["V"]
    z = np.maximum(D @ cam["f"], 1e-3)
    X = cam["c"][0] + cam["s"] * (D @ cam["r"]) / z
    Y = cam["c"][1] + cam["s"] * (D @ cam["u"]) / z
    return np.stack([X, Y, np.zeros_like(X)], axis=-1), z


GAME_CAM = dict(V=EYE, f=GF, r=GR, u=GU)


def screen_uv(Pw):
    """시점에서 본 화면 평면 위 좌표 (u, v)와 깊이."""
    D = Pw - EYE
    z = D @ GF
    return DS * (D @ GR) / z, DS * (D @ GU) / z, z


def to_cells(su, sv, cols, rows):
    return (su + SW) / (2 * SW) * cols, (SH - sv) / (2 * SH) * rows


# ── 점 배열로 VMobject 빨리 만들기 ─────────────────────────────────
def seg_points(P0, P1):
    d = P1 - P0
    return np.stack([P0, P0 + d / 3, P0 + 2 * d / 3, P1], axis=1).reshape(-1, 3)


def tri_points(A, B, C):
    segs = [np.stack([p, p + (q - p) / 3, p + 2 * (q - p) / 3, q], axis=1)
            for p, q in ((A, B), (B, C), (C, A))]
    return np.stack(segs, axis=1).reshape(-1, 3)


def lines_mob(P0, P1, color, width, opacity=1.0):
    m = VMobject()
    if len(P0):
        m.set_points(seg_points(np.asarray(P0, float), np.asarray(P1, float)))
    m.set_fill(opacity=0)
    m.set_stroke(color, width=width, opacity=opacity)
    return m


def face_data(Pw, faces, viewpoint):
    A, B, C = Pw[faces[:, 0]], Pw[faces[:, 1]], Pw[faces[:, 2]]
    N = np.cross(B - A, C - A)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    vis = np.einsum("ij,ij->i", N, viewpoint - (A + B + C) / 3) > 0
    shade = 0.12 + 0.88 * np.clip(N @ LIGHT_DIR, 0, 1)
    return vis, np.round(shade * (N_SHADE - 1)).astype(int)


def unique_edges(faces):
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    return np.unique(np.sort(e, axis=1), axis=0)


def mesh_mobs(Pw, faces, cam, opacity=1.0, edge_op=0.8, edge_w=EDGE_W):
    """음영 면(밝기별로 묶음) + 모서리. 볼록한 공이라 뒷면만 빼면 겹침이 없다."""
    vis, idx = face_data(Pw, faces, cam["V"])
    P2, _ = project(Pw, cam)
    fv, iv = faces[vis], idx[vis]
    mobs = []
    for k in np.unique(iv):
        sel = fv[iv == k]
        m = VMobject()
        m.set_points(tri_points(P2[sel[:, 0]], P2[sel[:, 1]], P2[sel[:, 2]]))
        m.set_fill(SHADES[k], opacity=opacity)
        m.set_stroke(SHADES[k], width=0.8, opacity=opacity)
        mobs.append(m)
    E = unique_edges(fv)
    mobs.append(lines_mob(P2[E[:, 0]], P2[E[:, 1]], SOFT, edge_w, edge_op * opacity))
    return mobs


def rasterize(Pw, faces, cols, rows):
    """칸 가운데가 삼각형 안에 있으면 그 칸을 채운다. 겹치면 깊이가 작은(앞) 쪽만."""
    vis, idx = face_data(Pw, faces, EYE)
    su, sv, gz = screen_uv(Pw)
    cx, cy = to_cells(su, sv, cols, rows)
    fid = np.full((rows, cols), -1)
    zb = np.full((rows, cols), np.inf)
    for k in np.nonzero(vis)[0]:
        a, b, c = faces[k]
        xa, xb, xc, ya, yb, yc = cx[a], cx[b], cx[c], cy[a], cy[b], cy[c]
        x0 = max(int(np.floor(min(xa, xb, xc) - 0.5)), 0)
        x1 = min(int(np.ceil(max(xa, xb, xc) - 0.5)), cols - 1)
        y0 = max(int(np.floor(min(ya, yb, yc) - 0.5)), 0)
        y1 = min(int(np.ceil(max(ya, yb, yc) - 0.5)), rows - 1)
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        area = (xb - xa) * (yc - ya) - (yb - ya) * (xc - xa)
        if abs(area) < 1e-12:
            continue
        w0 = ((xc - xb) * (Y - yb) - (yc - yb) * (X - xb)) / area
        w1 = ((xa - xc) * (Y - yc) - (ya - yc) * (X - xc)) / area
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9)
        z = w0 * gz[a] + w1 * gz[b] + w2 * gz[c]
        zsub = zb[y0:y1 + 1, x0:x1 + 1]
        fsub = fid[y0:y1 + 1, x0:x1 + 1]
        upd = inside & (z < zsub)
        zsub[upd] = z[upd]
        fsub[upd] = k
    return fid, idx, vis


def cell_center(col, row, center=BIG_C, cs=CS, cols=COLS, rows=ROWS):
    left = center[0] - cols * cs / 2
    top = center[1] + rows * cs / 2
    return np.array([left + (col + 0.5) * cs, top - (row + 0.5) * cs, 0.0])


def cells_to_display(cx, cy, center=BIG_C, cs=CS, cols=COLS, rows=ROWS):
    left = center[0] - cols * cs / 2
    top = center[1] + rows * cs / 2
    return np.stack([left + cx * cs, top - cy * cs, np.zeros_like(np.asarray(cx, float))], axis=-1)


def grid_mob(center, w, h, cols, rows, opacity=1.0):
    """칸 안쪽 선만 (바깥 테두리는 따로)."""
    left, right = center[0] - w / 2, center[0] + w / 2
    bot, top = center[1] - h / 2, center[1] + h / 2
    xs = left + w * np.arange(1, cols) / cols
    ys = bot + h * np.arange(1, rows) / rows
    P0 = [[x, bot, 0] for x in xs] + [[left, y, 0] for y in ys]
    P1 = [[x, top, 0] for x in xs] + [[right, y, 0] for y in ys]
    return lines_mob(np.array(P0), np.array(P1), RULE, LINE_W, opacity)


def eye_icon(p, opacity):
    w, h = 0.5, 0.2
    L, R = p + LEFT * w / 2, p + RIGHT * w / 2
    top = ArcBetweenPoints(L, R, angle=-1.6)
    bot = ArcBetweenPoints(L, R, angle=1.6)
    lid = VGroup(top, bot).set_stroke(SOFT, width=2.2, opacity=opacity).set_fill(opacity=0)
    pupil = Circle(radius=h * 0.42).move_to(p + RIGHT * 0.03)
    pupil.set_fill(LIME, opacity=opacity).set_stroke(width=0)
    return [lid, pupil]


def caption(num, text):
    n = Text(num, font=MONO, font_size=28, color=LIME)
    t = Text(text, font=BODY, font_size=32, weight=SEMIBOLD, color=WHITE)
    g = VGroup(n, t).arrange(RIGHT, buff=0.24)
    n.align_to(t, DOWN).shift(UP * 0.02)
    g.move_to([0, CAP_Y, 0]).to_edge(LEFT, buff=0.4)
    return g


class Rendering(Scene):
    def get_moving_and_static_mobjects(self, animations):
        # 매 프레임 자식을 새로 만드는 그룹을 쓰므로, manim이 재생 시작 때 찍어 둔
        # 자식 목록(지난 프레임) 대신 최상위 목록만 넘겨 그 순간의 자식이 그려지게 한다.
        return list_update(self.mobjects, self.foreground_mobjects), []

    def construct(self):
        V0, F0 = LEVELS[0][1], LEVELS[0][2]

        theta = ValueTracker(0.35)          # 공의 회전각
        speed = ValueTracker(0.5)           # 회전 속도 (rad/s)
        theta.add_updater(lambda m, dt: m.increment_value(speed.get_value() * dt))
        camx = ValueTracker(0.0)            # 보는 카메라 위치 (0 → 1 → 2)
        obj_op = ValueTracker(1.0)          # 3D 공 불투명도
        panel_op = ValueTracker(0.0)        # 화면 판
        grid_op = ValueTracker(0.0)         # 화면 칸 선
        eye_op = ValueTracker(0.0)          # 시점 + 시야 사각뿔
        ray_p = ValueTracker(0.0)           # 눈→꼭짓점 선이 뻗어 나간 정도
        ray_op = ValueTracker(1.0)
        wire_op = ValueTracker(0.0)         # 화면에 맺힌 선
        self.add(theta, speed)

        # ── 3D 세계 (매 프레임 다시 그림) ─────────────────────────
        def world():
            cam = cam_at(camx.get_value())
            Pw = V0 @ obj_rot(theta.get_value()).T
            mobs = []
            if obj_op.get_value() > 0.002:
                mobs += mesh_mobs(Pw, F0, cam, opacity=obj_op.get_value())

            vis, _ = face_data(Pw, F0, EYE)
            su, sv, gz = screen_uv(Pw)
            Ps = SC + su[:, None] * GR + sv[:, None] * GU     # 화면 평면 위의 점
            vidx = np.unique(F0[vis])

            # 눈→꼭짓점 선: 화면 뒤쪽 부분 (화면 판 아래에 그림)
            p, rop = ray_p.get_value(), ray_op.get_value()
            front0, front1, back0, back1, hits = [], [], [], [], []
            if p > 0 and rop > 0.002:
                for i in vidx:
                    th = DS / gz[i]                  # 화면을 지나는 지점 (0~1)
                    end = EYE + min(p, 1.0) * (Pw[i] - EYE)
                    if p <= th:
                        front0.append(EYE); front1.append(end)
                    else:
                        front0.append(EYE); front1.append(Ps[i])
                        back0.append(Ps[i]); back1.append(end)
                        hits.append(Ps[i])
            if back0:
                b0, _ = project(np.array(back0), cam)
                b1, _ = project(np.array(back1), cam)
                mobs.append(lines_mob(b0, b1, GRAY, 1.3, 0.85 * rop))

            # 화면 판 + 칸 선 + 테두리
            corners_uv = np.array([[-SW, SH], [SW, SH], [SW, -SH], [-SW, -SH]])
            corners = SC + corners_uv[:, :1] * GR + corners_uv[:, 1:] * GU
            c2, _ = project(corners, cam)
            if panel_op.get_value() > 0.002:
                pan = Polygon(*c2).set_fill(PANEL, opacity=panel_op.get_value()).set_stroke(width=0)
                mobs.append(pan)
                if grid_op.get_value() > 0.002:
                    us = -SW + 2 * SW * np.arange(1, COLS) / COLS
                    vs = -SH + 2 * SH * np.arange(1, ROWS) / ROWS
                    g0 = [SC + u * GR + SH * GU for u in us] + [SC - SW * GR + v * GU for v in vs]
                    g1 = [SC + u * GR - SH * GU for u in us] + [SC + SW * GR + v * GU for v in vs]
                    g0, _ = project(np.array(g0), cam)
                    g1, _ = project(np.array(g1), cam)
                    mobs.append(lines_mob(g0, g1, RULE, LINE_W, grid_op.get_value()))
                border = Polygon(*c2).set_fill(opacity=0)
                border.set_stroke(SOFT, width=1.5, opacity=min(1.0, panel_op.get_value() * 1.6))
                mobs.append(border)

            # 화면에 맺힌 선 (시점에서 보이는 면의 모서리)
            if wire_op.get_value() > 0.002:
                E = unique_edges(F0[vis])
                w0, _ = project(Ps[E[:, 0]], cam)
                w1, _ = project(Ps[E[:, 1]], cam)
                mobs.append(lines_mob(w0, w1, LIME, WIRE_W, wire_op.get_value()))

            # 시점 + 시야 사각뿔
            eo = eye_op.get_value()
            if eo > 0.002:
                e2, _ = project(EYE, cam)
                mobs.append(lines_mob(np.repeat(e2, 4, axis=0), c2, GRAY, 1.2, 0.6 * eo))
            if front0:
                f0, _ = project(np.array(front0), cam)
                f1, _ = project(np.array(front1), cam)
                mobs.append(lines_mob(f0, f1, GRAY, 1.3, 0.85 * rop))
            for h in hits:
                h2, _ = project(h, cam)
                mobs.append(Dot(h2[0], radius=0.04, color=LIME).set_opacity(rop))
            if eo > 0.002:
                e2, _ = project(EYE, cam)
                mobs += eye_icon(e2[0], eo)
            return mobs

        world_g = VGroup()

        def upd_world(g):
            g.remove(*g.submobjects)
            g.add(*world())

        world_g.add_updater(upd_world)
        upd_world(world_g)
        self.add(world_g)

        eye_tag = Text("시점", font=BODY, font_size=28, weight=MEDIUM, color=SOFT)

        def upd_tag(m):
            e2, _ = project(EYE, cam_at(camx.get_value()))
            m.move_to(e2[0] + DOWN * 0.46)
            m.set_opacity(eye_op.get_value())

        eye_tag.add_updater(upd_tag)
        upd_tag(eye_tag)
        self.add(eye_tag)

        # ── 01 3D 세상 ───────────────────────────────────────────
        cap = caption("01", "3D 세상")
        self.wait(0.3)
        self.play(FadeIn(cap, shift=UP * 0.12), run_time=0.6)
        self.wait(0.8)

        # ── 02 2D 화면에 투영 ────────────────────────────────────
        cap2 = caption("02", "2D 화면에 투영")
        self.play(
            camx.animate.set_value(1.0),
            panel_op.animate.set_value(0.6),
            grid_op.animate.set_value(0.55),
            eye_op.animate.set_value(1.0),
            speed.animate.set_value(0.3),
            FadeOut(cap, shift=UP * 0.12), FadeIn(cap2, shift=UP * 0.12),
            run_time=1.7, rate_func=smooth,
        )
        cap = cap2
        self.play(ray_p.animate.set_value(1.0), run_time=0.9, rate_func=linear)
        self.play(wire_op.animate.set_value(1.0), run_time=0.5)
        self.wait(0.4)

        # 회전 멈추고, 눈 위치로 날아가 화면을 정면으로
        self.play(ray_op.animate.set_value(0.0), speed.animate.set_value(0.0), run_time=0.5)
        self.play(
            camx.animate.set_value(2.0),
            eye_op.animate(rate_func=lambda t: smooth(min(1.0, t * 2.2))).set_value(0.0),
            grid_op.animate.set_value(1.0),
            panel_op.animate.set_value(0.62),
            run_time=1.8,
        )
        self.play(obj_op.animate.set_value(0.0), panel_op.animate.set_value(1.0), run_time=0.55)

        # ── 평면 화면으로 교체 (화면에 보이는 것은 그대로) ────────────
        th0 = theta.get_value()
        Pw = V0 @ obj_rot(th0).T
        world_g.clear_updaters()
        eye_tag.clear_updaters()
        self.remove(world_g, eye_tag)

        panel = Rectangle(width=BIG_W, height=BIG_H).move_to([*BIG_C, 0])
        panel.set_fill(PANEL, opacity=1).set_stroke(width=0).set_z_index(0)
        grid = grid_mob(BIG_C, BIG_W, BIG_H, COLS, ROWS).set_z_index(2)
        border = Rectangle(width=BIG_W, height=BIG_H).move_to([*BIG_C, 0])
        border.set_fill(opacity=0).set_stroke(SOFT, width=1.5).set_z_index(3)

        fid, idx, vis = rasterize(Pw, F0, COLS, ROWS)
        su, sv, _ = screen_uv(Pw)
        cx, cy = to_cells(su, sv, COLS, ROWS)
        P2 = cells_to_display(cx, cy)
        # 지금 그리는 삼각형: 화면에서 가장 크게 보이는 면
        areas = np.abs((cx[F0[:, 1]] - cx[F0[:, 0]]) * (cy[F0[:, 2]] - cy[F0[:, 0]])
                       - (cy[F0[:, 1]] - cy[F0[:, 0]]) * (cx[F0[:, 2]] - cx[F0[:, 0]]))
        areas[~vis] = -1
        act = int(np.argmax(areas))
        E_all = unique_edges(F0[vis])
        a, b, c = F0[act]
        act_set = {tuple(sorted(e)) for e in ((a, b), (b, c), (c, a))}
        rest = np.array([e for e in E_all if tuple(e) not in act_set])
        act_e = np.array(sorted(act_set))
        wire_rest = lines_mob(P2[rest[:, 0]], P2[rest[:, 1]], LIME, WIRE_W).set_z_index(4)
        wire_act = lines_mob(P2[act_e[:, 0]], P2[act_e[:, 1]], LIME, WIRE_W).set_z_index(5)
        self.add(panel, grid, border, wire_rest, wire_act)

        # ── 03 래스터화 ──────────────────────────────────────────
        def cell_sq(col, row, color, center=BIG_C, cs=CS):
            sq = Square(side_length=cs).move_to(cell_center(col, row, center, cs))
            return sq.set_fill(color, opacity=1).set_stroke(width=0).set_z_index(1)

        act_cells, rest_cells = [], []
        for row in range(ROWS):
            for col in range(COLS):
                k = fid[row, col]
                if k < 0:
                    continue
                if k == act:
                    act_cells.append(cell_sq(col, row, LIME))
                else:
                    rest_cells.append(cell_sq(col, row, SHADES[idx[k]]))

        cap3 = caption("03", "래스터화")
        self.play(
            FadeOut(cap, shift=UP * 0.12), FadeIn(cap3, shift=UP * 0.12),
            wire_rest.animate.set_stroke(SOFT, width=1.6, opacity=0.8),
            wire_act.animate.set_stroke(LIME, width=3.5),
            run_time=0.6,
        )
        cap = cap3
        self.play(LaggedStart(*[FadeIn(s) for s in act_cells], lag_ratio=0.25), run_time=1.1)
        self.play(LaggedStart(*[FadeIn(s) for s in rest_cells], lag_ratio=0.04), run_time=0.9)
        self.wait(0.4)

        # ── 04 Z-buffer: 앞에 있는 것만 그리기 ──────────────────────
        far_v = np.array([[2.2, 12.8], [12.0, 1.8], [15.6, 13.8]])     # (열, 행)
        near_v = np.array([[8.6, 7.0], [21.8, 3.6], [17.2, 14.4]])

        def tri_cells(tv):
            out = set()
            A, B, C = tv
            area = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
            for row in range(ROWS):
                for col in range(COLS):
                    x, y = col + 0.5, row + 0.5
                    w0 = ((C[0] - B[0]) * (y - B[1]) - (C[1] - B[1]) * (x - B[0])) / area
                    w1 = ((A[0] - C[0]) * (y - C[1]) - (A[1] - C[1]) * (x - C[0])) / area
                    if w0 >= 0 and w1 >= 0 and 1 - w0 - w1 >= 0:
                        out.add((row, col))
            return out

        far_c, near_c = tri_cells(far_v), tri_cells(near_v)
        far_sq = [cell_sq(col, row, FAR_FILL) for row, col in sorted(far_c)]
        near_sq = [cell_sq(col, row, LIME).set_z_index(1.5) for row, col in sorted(near_c)]
        far_out = Polygon(*cells_to_display(far_v[:, 0], far_v[:, 1]))
        far_out.set_fill(opacity=0).set_stroke(SOFT, width=2.5).set_z_index(4)
        near_out = Polygon(*cells_to_display(near_v[:, 0], near_v[:, 1]))
        near_out.set_fill(opacity=0).set_stroke(LIME, width=2.5).set_z_index(4)
        far_tag = Text("뒤", font=BODY, font_size=28, weight=SEMIBOLD, color=SOFT)
        far_tag.move_to(cells_to_display(4.4, 6.0)).set_z_index(6)
        near_tag = Text("앞", font=BODY, font_size=28, weight=SEMIBOLD, color=LIME)
        near_tag.move_to(cells_to_display(21.6, 9.6)).set_z_index(6)

        cap4 = caption("04", "Z-buffer: 앞에 있는 것만 그리기")
        self.play(
            FadeOut(cap, shift=UP * 0.12), FadeIn(cap4, shift=UP * 0.12),
            *[FadeOut(s) for s in act_cells + rest_cells],
            FadeOut(wire_rest), FadeOut(wire_act),
            run_time=0.5,
        )
        cap = cap4
        self.play(Create(far_out), Create(near_out), FadeIn(far_tag), FadeIn(near_tag), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(s) for s in far_sq], lag_ratio=0.05), run_time=0.75)
        self.play(LaggedStart(*[FadeIn(s) for s in near_sq], lag_ratio=0.05),
                  far_out.animate.set_stroke(opacity=0), near_out.animate.set_stroke(opacity=0),
                  run_time=0.75)
        self.wait(0.5)

        # ── 05 촘촘한 삼각형 ──────────────────────────────────────
        cap5 = caption("05", "촘촘한 삼각형")
        self.play(
            FadeOut(cap, shift=UP * 0.12), FadeIn(cap5, shift=UP * 0.12),
            *[FadeOut(s) for s in far_sq + near_sq],
            FadeOut(far_tag), FadeOut(near_tag),
            run_time=0.45,
        )
        cap = cap5
        self.remove(far_out, near_out)
        k = SMALL_W / BIG_W
        flat_g = VGroup(panel, grid, border)
        self.play(flat_g.animate.scale(k).move_to([*SMALL_C, 0]), run_time=0.8, rate_func=smooth)
        # 픽셀 경계에 맞춘 새 판으로 바꿔 끼움
        self.remove(panel, grid, border)
        panel = Rectangle(width=SMALL_W, height=SMALL_H).move_to([*SMALL_C, 0])
        panel.set_fill(PANEL, opacity=1).set_stroke(width=0).set_z_index(0)
        border = Rectangle(width=SMALL_W, height=SMALL_H).move_to([*SMALL_C, 0])
        border.set_fill(opacity=0).set_stroke(SOFT, width=1.5).set_z_index(3)
        grid = grid_mob(SMALL_C, SMALL_W, SMALL_H, COLS, ROWS).set_z_index(2)
        self.add(panel, grid, border)

        st = dict(level=0, res=0)
        puff = ValueTracker(1.0)
        s5_op = ValueTracker(0.0)
        left_cam = dict(V=EYE, f=GF, r=GR, u=GU, s=S_LEFT, c=LEFT_C)
        ri = (np.arange(SMALL_PX[0]) + 0.5)
        ci = (np.arange(SMALL_PX[1]) + 0.5)

        def s5():
            lv = st["level"]
            Pw = mesh_verts(lv, puff.get_value()) @ obj_rot(theta.get_value()).T
            faces = LEVELS[lv][2]
            op = s5_op.get_value()
            mobs = mesh_mobs(Pw, faces, left_cam, opacity=op, edge_op=0.8 if lv < 3 else 0.55,
                             edge_w=EDGE_W if lv < 2 else 0.9)
            cols, rows = RES[st["res"]]
            fid, idx, _ = rasterize(Pw, faces, cols, rows)
            rgb = np.where((fid >= 0)[..., None], SHADES_RGB[idx[np.maximum(fid, 0)]], PANEL_RGB)
            rgb = PANEL_RGB + (rgb - PANEL_RGB) * op
            big = rgb[(ri * rows / SMALL_PX[0]).astype(int)][:, (ci * cols / SMALL_PX[1]).astype(int)]
            img = ImageMobject(np.round(big).astype(np.uint8))
            img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
            img.stretch_to_fit_width(SMALL_W).stretch_to_fit_height(SMALL_H)
            img.move_to([*SMALL_C, 0]).set_z_index(1)
            return mobs + [img]

        s5_g = Group()

        def upd_s5(g):
            g.remove(*g.submobjects)
            g.add(*s5())

        s5_g.add_updater(upd_s5)
        upd_s5(s5_g)
        self.add(s5_g)

        def counters(n_tri, res):
            lt = Text(f"삼각형 {n_tri:,}개", font=BODY, font_size=28, weight=MEDIUM, color=SOFT)
            rt = Text(f"{res[0]} × {res[1]} 픽셀", font=BODY, font_size=28, weight=MEDIUM, color=SOFT)
            lt.move_to([LEFT_C[0], -2.2, 0])
            rt.move_to([SMALL_C[0], -2.2, 0])
            return VGroup(lt, rt)

        cnt = counters(20, RES[0])
        self.play(s5_op.animate.set_value(1.0), speed.animate.set_value(0.35), FadeIn(cnt), run_time=0.6)
        self.wait(0.2)
        for lv in (1, 2, 3):
            st["level"], st["res"] = lv, lv
            puff.set_value(0.0)
            new = counters(len(LEVELS[lv][2]), RES[lv])
            extra = [grid.animate.set_stroke(opacity=0)] if lv == 1 else []
            # 숫자는 겹치지 않게: 앞 40%에 사라지고 뒤 60%에 나타남
            self.play(puff.animate(rate_func=smooth).set_value(1.0),
                      FadeOut(cnt, rate_func=lambda t: smooth(min(1.0, t / 0.4))),
                      FadeIn(new, rate_func=lambda t: smooth(max(0.0, (t - 0.4) / 0.6))),
                      *extra, run_time=0.75)
            cnt = new
            self.wait(0.1)

        # ── 끝 화면: 3D 세상 → 2D 화면 ─────────────────────────────
        lab_l = Text("3D 세상", font=BODY, font_size=32, weight=SEMIBOLD, color=WHITE)
        lab_r = Text("2D 화면", font=BODY, font_size=32, weight=SEMIBOLD, color=WHITE)
        lab_l.move_to([LEFT_C[0], 2.2, 0])
        lab_r.move_to([SMALL_C[0], 2.2, 0])
        mid_x = (LEFT_C[0] + 1.3 + SMALL_C[0] - SMALL_W / 2) / 2
        arrow = Arrow([mid_x - 0.3, 2.2, 0], [mid_x + 0.3, 2.2, 0], buff=0, color=LIME,
                      stroke_width=5, max_tip_length_to_length_ratio=0.45, tip_length=0.2)
        self.play(FadeOut(cap, shift=UP * 0.12), speed.animate(rate_func=linear).set_value(0.18),
                  run_time=0.35)
        self.play(
            speed.animate.set_value(0.0),
            FadeIn(lab_l, shift=UP * 0.12), FadeIn(lab_r, shift=UP * 0.12), GrowArrow(arrow),
            run_time=0.8,
        )
        s5_g.clear_updaters()
        theta.clear_updaters()
        self.wait(2.0)

"""덱과 같은 색·글꼴을 manim에서 쓰기 위한 공통 설정.

장면 파일에서 `from style import *` 로 불러오면 글꼴이 등록되고
배경색이 덱과 같은 검정(#0B0B0B)으로 맞춰진다.
"""
from pathlib import Path

import manimpango
from manim import config

FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
for _f in sorted(FONT_DIR.glob("*.woff2")):
    manimpango.register_font(str(_f))

# 색 (assets/css/deck.css 의 토큰과 같음)
BG = "#0B0B0B"
LIME = "#C6FF00"
WHITE = "#FFFFFF"
SOFT = "#CFCFCF"
GRAY = "#8F8F8F"
RULE = "#2A2A2A"
CREAM = "#F9F2E2"
INK = "#0B0B0B"

# 애니메이션 강조색 (manim의 같은 이름 상수를 덮어쓰므로 `from manim import *` 뒤에 불러올 것)
PURPLE = "#B388FF"            # 행렬 곱셈
GREEN = LIME                  # 벡터 연산 (덱의 라임을 초록으로 씀)

# 글꼴 이름 (Text(..., font=TITLE) 처럼 사용)
TITLE = "Gasoek One"          # 제목
BODY = "IBM Plex Sans KR"     # 본문 (weight=MEDIUM / SEMIBOLD / BOLD)
LABEL = "Space Grotesk"       # 영문 라벨, 숫자
MONO = "JetBrains Mono"       # 번호, 코드

config.background_color = BG

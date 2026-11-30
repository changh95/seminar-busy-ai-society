# 바쁘다 바빠 AI 사회 · SESSION 01 발표 자료

**AI 인프라, 다 알려드림** · 슬램슬램 (Tenstorrent)
2026. 11. 30.(월) 18:00 · ICT 콤플렉스 커뮤니티 라운지

웹 브라우저에서 바로 보는 발표 자료입니다. 디자인은 공냥이 님이 만든 행사 공통 발표 템플릿을 그대로 따르고, 웹에 올리기 좋게 다듬었습니다. 빌드 없이 정적 파일만으로 동작합니다.

## 보기

- 온라인: GitHub Pages를 켜면 `https://changh95.github.io/seminar-busy-ai-society/` 에서 볼 수 있습니다
- 내 컴퓨터: `index.html`을 브라우저로 열거나, 이 폴더에서 `python3 -m http.server` 를 실행한 뒤 `http://localhost:8000` 을 엽니다

| 동작 | 키 |
|---|---|
| 다음 장 | `→` `↓` `Space` `PageDown`, 화면 오른쪽 클릭, 휴대폰은 왼쪽으로 밀기 |
| 이전 장 | `←` `↑` `Shift+Space` `PageUp`, 화면 왼쪽 클릭, 휴대폰은 오른쪽으로 밀기 |
| 처음 / 끝 | `Home` / `End` |
| 전체 화면 | `F` |
| 전체 보기 (장 목록) | `O` (`Esc` 로 닫기, 장을 누르면 그 장으로 이동) |
| 안전영역 가이드 | `G` |
| 특정 장 바로 가기 | 주소 끝에 `#5` |

PDF로 저장하려면 Chrome에서 인쇄(`Cmd/Ctrl + P`) → 대상 「PDF로 저장」 → 「배경 그래픽」을 켜면 한 장에 한 쪽씩 1920×1080 크기로 저장됩니다.

## 폴더 구성

```
index.html            장 내용 (<section> 하나가 한 장)
assets/css/deck.css   레이아웃과 디자인
assets/js/deck.js     넘기기, 아래 띠 자동 생성, 화면 맞춤
assets/fonts/         글꼴 (SIL OFL 1.1)
assets/img/           배경 속도선(KV), ICT CoC 로고, 링크 미리보기 이미지
docs/                 원본 템플릿의 안전영역 가이드와 레이아웃 시트 (참고용)
animations/           manim 애니메이션 장면 (style.py: 덱과 같은 색·글꼴, manim.cfg: 1920x1080)
requirements.txt      manim 버전 고정
```

## 애니메이션 (manim)

처음 한 번 venv를 만듭니다. cairo, pango, ffmpeg가 필요합니다(macOS: `brew install cairo pango pkg-config ffmpeg`).

```sh
uv venv .venv --python 3.13
uv pip install --python .venv/bin/python -r requirements.txt
```

장면 파일은 `animations/` 안에 두고 `from style import *` 로 덱의 색(`LIME`, `BG` 등)과 글꼴(`TITLE`, `BODY`, `LABEL`, `MONO`)을 씁니다. `animations/` 폴더에서 빌드합니다.

```sh
cd animations
../.venv/bin/manim -ql 장면파일.py 장면이름   # 빠른 미리보기 (480p)
../.venv/bin/manim 장면파일.py 장면이름       # 최종 1920x1080 30fps → animations/media/
```

수식(`MathTex`, `Tex`)을 쓰려면 LaTeX가 따로 필요합니다(지금은 설치되어 있지 않음). 글자는 `Text`로 쓰면 LaTeX 없이 됩니다.

## 장 만들기

`index.html`의 `<section class="slide 레이아웃">` 하나가 한 장입니다. 장을 늘리려면 비슷한 `<section>`을 통째로 복사해 붙이세요. 쪽 번호와 아래 띠(행사 이름 · SESSION 번호 · 연사)는 자동으로 붙습니다. SESSION 번호와 띠의 연사 표기는 `<div id="deck" data-session="..." data-who="...">` 에서 한 번만 고치면 됩니다.

| 레이아웃 | 클래스 | 쓰임 |
|---|---|---|
| 표지 | `cover` | 발표 첫 장 |
| 간지 | `chapter` | 장이 바뀔 때. 장 번호 + 장 제목 |
| 본문 다크 | `content` | 기본 본문. 제목 + 글머리(`ul.bullets`) |
| 본문 라이트 | `content light` | 코드, 스크린샷처럼 밝은 바탕이 잘 보이는 내용 |
| 이미지 전체 | `photo` | 사진이나 화면 한 장을 크게 (`img.fill` 꽉 채움 / `img.fit` 전체 보이기) |
| 마무리 | `closing` | 감사 인사, QR·링크 자리 |
| 강조 문장 | `statement` | 가운데 큰 문장 한두 줄. `<em>`은 라임 강조 |
| 큰 숫자 | `stat` | 숫자 하나 + 설명 한 줄 |

본문(`content`) 안에서 쓸 수 있는 조각:

- `ul.bullets` 글머리 목록. `li.sub` 는 회색, 안에 `ul` 을 넣으면 작은 하위 글머리
- `ul.bullets spaced` 항목 사이를 넓게 띄운 글머리 (항목이 적은 목차용)
- `div.cols` (`cols three` 는 3단) 안에 `div.col` 로 나란히 비교
- `pre.code` 코드 블록. `span.k` 키워드, `.c` 주석, `.s` 문자열, `.n` 숫자
- `figure.media` 그림 + `figcaption`
- 글자 강조: `<em>` 라임 글자(밝은 판에서는 라임 형광펜), `<u>` 라임 밑줄

## 디자인 규칙 (원본 템플릿과 같음)

- 화면 1920×1080 (16:9). 창 크기에 맞춰 자동으로 줄어듭니다
- 좌우 여백 96px, 제목 영역 위에서 96px 한 줄, 본문 영역 y 260px부터 높이 700px
- 아래 띠 위쪽 선 y 1004px. 그 아래(행사 이름 · SESSION · 쪽 번호)는 가리지 않기
- 본문 글자 40px 기본, 작은 글과 코드도 28px 이상
- 색: 검정 `#0B0B0B` + 라임 `#C6FF00`. 밝은 판은 크림 `#F9F2E2` + 검정 (크림 위 라임 글자는 쓰지 않기)
- 글꼴: Gasoek One(제목) · IBM Plex Sans KR(본문) · Space Grotesk(영문 라벨, 숫자) · JetBrains Mono(장 번호, 쪽 번호, 코드)

## GitHub Pages로 올리기

저장소 Settings → Pages → Source 「Deploy from a branch」 → Branch `main` / `/ (root)` 를 고르고 저장하면 몇 분 뒤 위 주소에 올라갑니다. 그 뒤로는 `main`에 push할 때마다 자동으로 갱신됩니다.

## 만든 사람들

- 발표 템플릿 디자인: 공냥이 (GNWORKS)
- 행사: 바쁘다 바빠 AI 사회 · ICT CoC
- 글꼴: Gasoek One, IBM Plex Sans KR, Space Grotesk, JetBrains Mono — 모두 SIL Open Font License 1.1 (`assets/fonts/LICENSE-fonts.txt`)
- 3장 인물 사진 (`assets/img/people/`, Wikimedia Commons 원본을 잘라 씀. 화면에서는 흑백으로 보여 줌)
  - 제프리 힌튼: [Geoffrey Hinton in 2026](https://commons.wikimedia.org/wiki/File:Geoffrey_Hinton_in_2026.jpg) · Cmichel67 · CC BY-SA 4.0
  - 얀 르쿤: [Laura Chaubard & Yann Le Cun - 2024](https://commons.wikimedia.org/wiki/File:Laura_Chaubard_%26_Yann_Le_Cun_-_2024_(53814052697)_(cropped).jpg) · Jérémy Barande / École polytechnique · CC BY-SA 2.0
  - 요슈아 벤지오: [ICLR 2025 - Yoshua Bengio 02](https://commons.wikimedia.org/wiki/File:ICLR_2025_-_Yoshua_Bengio_02.jpg) · Xuthoria · CC BY-SA 4.0

# 바쁘다 바빠 AI 사회 · SESSION 01 발표 자료

**AI 인프라, 다 알려드림** · 슬램슬램 (Tenstorrent)
2026. 11. 30.(월) 18:00 · ICT 콤플렉스 커뮤니티 라운지

웹 브라우저에서 바로 보는 발표 자료입니다. 디자인은 공냥이 님이 만든 행사 공통 발표 템플릿을 그대로 따르고, 웹에 올리기 좋게 다듬었습니다. 빌드 없이 정적 파일만으로 동작합니다.

## 보기

- 온라인: GitHub Pages를 켜면 `https://changh95.github.io/seminar-busy-ai-society/` 에서 볼 수 있습니다
- 내 컴퓨터: 이 폴더에서 `python3 serve.py` 를 실행한 뒤 `http://127.0.0.1:8000` 을 엽니다 (캐시를 끈 서버라 고친 내용이 바로 보임). `index.html`을 브라우저로 바로 열어도 됩니다
- `assets/css/deck.css`, `assets/js/deck.js` 를 고치면 `index.html` 의 `?v=` 숫자도 바꿔 주세요. 그래야 이미 본 사람의 브라우저도 새 파일을 받습니다

| 동작 | 키 |
|---|---|
| 다음 장 | `→` `↓` `Space` `PageDown`, 화면 오른쪽 클릭, 휴대폰은 왼쪽으로 밀기 |
| 이전 장 | `←` `↑` `Shift+Space` `PageUp`, 화면 왼쪽 클릭, 휴대폰은 오른쪽으로 밀기 |
| 처음 / 끝 | `Home` / `End` |
| 전체 화면 | `F` |
| 전체 보기 (장 목록) | `O` (`Esc` 로 닫기, 장을 누르면 그 장으로 이동) |
| 안전영역 가이드 | `G` |
| 특정 장 바로 가기 | 주소 끝에 `#5` |
| 영상·단계 처음부터 다시 | `R` |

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

한 장 안에서 차례로 보여 주기 (발표 중 `→` 를 누를 때마다 한 단계씩):

- `<section class="slide ..." data-steps="2">` 처럼 단계 수를 적고, 나타날 요소에 `data-at="1"`, `data-at="2"` 를 붙입니다. 마지막 단계까지 보여 준 뒤에 다음 장으로 넘어갑니다. 뒤로 가면 단계를 거꾸로 되돌리고, 이전 장으로 돌아가면 그 장의 마지막 단계가 보입니다
- 나타난 요소에는 `.shown`, 장에는 `data-step="n"` 이 붙으니 CSS로 원하는 효과를 줄 수 있습니다. 숨기지 않고 모양만 바꿀 요소는 `class="mark"`
- `<span class="typing" data-at="1">…</span>` 글자가 하나씩 써짐
- `<svg class="arcs"><path data-a="3" data-b="6" data-at="2"></svg>` 같은 장의 `[data-tok="3"]` 과 `[data-tok="6"]` 을 곡선으로 이음 (어텐션 연결선)
- 전체 보기(`O`)와 인쇄에서는 마지막 단계 상태로 보입니다
- 영상: `<video data-autoplay muted playsinline src="..." poster="...">` 는 그 장에 들어올 때 처음부터 재생됩니다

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
- 신경망 장 인물 사진 (`assets/img/people/`, Wikimedia Commons 원본을 잘라 씀. 화면에서는 흑백으로 보여 줌)
  - 제프리 힌튼: [Geoffrey Hinton in 2026](https://commons.wikimedia.org/wiki/File:Geoffrey_Hinton_in_2026.jpg) · Cmichel67 · CC BY-SA 4.0
  - 얀 르쿤: [Laura Chaubard & Yann Le Cun - 2024](https://commons.wikimedia.org/wiki/File:Laura_Chaubard_%26_Yann_Le_Cun_-_2024_(53814052697)_(cropped).jpg) · Jérémy Barande / École polytechnique · CC BY-SA 2.0
  - 요슈아 벤지오: [ICLR 2025 - Yoshua Bengio 02](https://commons.wikimedia.org/wiki/File:ICLR_2025_-_Yoshua_Bengio_02.jpg) · Xuthoria · CC BY-SA 4.0
- AlexNet 장 구조 그림: Krizhevsky, Sutskever, Hinton, [“ImageNet Classification with Deep Convolutional Neural Networks”](https://papers.nips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html), NIPS 2012 의 Figure 2 를 덱에서 SVG로 다시 그림 (원본은 위쪽이 잘려 있음)
- 데이터 장 (`assets/img/data/`)
  - 카메라폰 사진: [CameraPhoneMpegMan](https://commons.wikimedia.org/wiki/File:CameraPhoneMpegMan.jpg) (2005년, 노키아 3650 계열) · Bill/MpegMan · CC BY-SA 3.0
  - 사진 수 인포그래픽: [Statista, Smartphones Cause Photography Boom](https://www.statista.com/chart/10913/number-of-photos-taken-worldwide/) · 자료 InfoTrends via Bitkom · CC BY-ND 3.0 (고치지 않고 그대로 씀)
- 컴퓨터 비전 장 (`assets/img/vision/`)
  - 분류·검출: [Socks the Cat and Buddy the Dog, White House South Lawn](https://commons.wikimedia.org/wiki/File:Photograph_of_Socks_the_Cat_and_Buddy_the_Dog_Sitting_on_the_South_Lawn_at_the_White_House_-_DPLA_-_dcec32109a44e47508996e08330075a6.jpg) · 미국 백악관 사진 · 퍼블릭 도메인 (검출 상자는 덱에서 직접 그림)
  - 분할: [Segment Anything](https://github.com/facebookresearch/segment-anything) 예시 그림 · Meta AI · Apache 2.0
  - 자율주행: 테슬라 자율주행(FSD) 인식 화면 캡처 · 발표자가 고른 이미지 (자유 라이선스 아님, 원 출처 표기 필요)
- GPU 장 사진 (`assets/img/gpu/`): [Asus Strix RTX 4090 operational corner view](https://commons.wikimedia.org/wiki/File:Asus_Strix_RTX_4090_operational_corner_view.jpg) · Benlisquare · CC BY-SA 4.0
- 트랜스포머 장 논문 첫 페이지와 구조 그림 (`assets/img/transformer/`): Vaswani et al., “Attention Is All You Need”, NIPS 2017, [arXiv:1706.03762](https://arxiv.org/abs/1706.03762). 논문에 적힌 대로 출처를 밝히는 조건으로 그림을 학술 목적에 씀
<!-- credits g34 -->
- HBM 장 로고 (`assets/img/memory/`, 흰 바탕 칩 위에 그대로 씀)
  - SK하이닉스: [SK Hynix.svg](https://commons.wikimedia.org/wiki/File:SK_Hynix.svg) · SK Hynix Inc. · Wikimedia Commons 표기 퍼블릭 도메인 (등록 상표)
  - 삼성: [Samsung wordmark.svg](https://commons.wikimedia.org/wiki/File:Samsung_wordmark.svg) · Samsung · Wikimedia Commons 표기 퍼블릭 도메인 (등록 상표)
- HBM 장 주가 그래프 자료: [네이버 금융](https://finance.naver.com/) 월봉 종가 (SK하이닉스 000660, 삼성전자 005930), 2023년 1월 ~ 2026년 11월 30일, 2026-11-30 장 마감 뒤 받음. 2023년 1월 종가를 1배로 맞춰 덱에서 SVG로 그림 (Yahoo Finance 월봉과 대조함)
<!-- credits g39 -->
- NPU 장 (`assets/img/npu/`)
  - Google TPU v4 보드 사진 (`tpu-v4.jpg`, 가장자리를 잘라 씀): [TPU v4](https://commons.wikimedia.org/wiki/File:TPU_v4.png) · Norman P. Jouppi 외 (Google), “TPU v4: An Optically Reconfigurable Supercomputer for Machine Learning with Hardware Support for Embeddings”, [arXiv:2304.01433](https://arxiv.org/abs/2304.01433) · CC BY 4.0
  - 플레이어 로고 (화면에서는 흰색 단색으로 바꿔 보여 줌)
    - Groq: [Groq logo](https://commons.wikimedia.org/wiki/File:Groq_logo.svg) · Avivweinstein · CC BY-SA 4.0
    - Cerebras: [Cerebras logo](https://commons.wikimedia.org/wiki/File:Cerebras_logo.svg) · Cerebras Systems · 퍼블릭 도메인 (상표)
    - Meta: [Meta Platforms Inc. logo](https://commons.wikimedia.org/wiki/File:Meta_Platforms_Inc._logo.svg) · Meta Platforms · 퍼블릭 도메인 (상표)
    - Microsoft: [Microsoft logo (2012)](https://commons.wikimedia.org/wiki/File:Microsoft_logo_(2012).svg) · Microsoft · 퍼블릭 도메인 (상표)
    - SambaNova, Tenstorrent 는 Commons 에 로고 파일이 없어 글자(Space Grotesk)로 적음
  - OpenAI Jalapeño vs GB300 그래프 (`jalapeno-vs-gb300.jpg`) · 발표자 제공 (GB300 수치: SemiAnalysis InferenceX, 2026년 7월) · 자유 라이선스 아님
<!-- credits g29 -->
- 데이터센터 장 (`assets/img/datacenter/`, 29~33장)
  - 공랭 서버실 통로 (`g29-air-cooled-aisle.jpg`, 30장): [Datacenter cold aisle](https://commons.wikimedia.org/wiki/File:Datacenter_cold_aisle.jpg) · ItsNyoty · CC BY-SA 4.0 (잘라 씀)
  - 랙 뒷면 케이블 (`g29-rack-back-cables.jpg`, 31장): [Back of Rack](https://commons.wikimedia.org/wiki/File:Back_of_Rack_(147973192).jpg) (2006) · Kim Scarborough · CC BY-SA 2.0 (잘라 씀)
  - 액체 냉각 열 경로 인포그래픽 (`liquid-cooling-thermal-path.jpg`, 30장): 액체 냉각 열 경로 인포그래픽 · 발표자 제공 · 자유 라이선스 아님
  - 스케일업·스케일아웃 네트워크 그림 (`nv-scale-up-out-in.jpg` 의 위쪽을 잘라 `g29-nv-scale-up-out-crop.jpg` 로 씀, 31장), CPU 서버 트레이 (`nv-cpu-server-tray.jpg`, 32장), 베라 루빈 랙 5종 (`nv-vera-rubin-racks.jpg`, 33장, 아래 영문 설명 줄은 가리고 한국어로 다시 붙임): NVIDIA 자료 그림 (발표자 제공), 자유 라이선스 아님
  - 노드 격자·칩 카드·지원 서버 아이콘 등 나머지 그림은 덱에서 직접 그림
<!-- credits g19 -->
- CUDA 장 소프트웨어 스택 그림 (`assets/img/cuda/nv-cuda-stack.jpg`): NVIDIA CUDA 스택 그림 · NVIDIA 자료 (발표자 제공) · 자유 라이선스 아님. 덱에서 그 위에 공개/비공개 표시만 겹쳐 그림
<!-- credits g24 -->
- AI 데이터센터 장 (`assets/img/datacenter/`, Wikimedia Commons 원본을 잘라 씀)
  - 맥미니 사진 (`g24-mac-mini-m4.jpg`): [M4 Mac mini](https://commons.wikimedia.org/wiki/File:M4_Mac_mini.jpg) (2024) · Kyu3a · CC BY-SA 4.0
  - 랙 사진 (`g24-gb200-nvl72-rack.jpg`): [Nvidia DGX GB200](https://commons.wikimedia.org/wiki/File:Nvidia_DGX_GB200.jpg) (2025, GB200 NVL72 랙. 화면에는 「사진: GB200 NVL72 랙」으로 표기) · Pokiiri · CC BY-SA 4.0
  - 늘어선 랙 사진 (`g24-alps-racks.jpg`): [CSCS Supercomputer Alps 1](https://commons.wikimedia.org/wiki/File:CSCS_Supercomputer_Alps_1.jpg) (스위스 CSCS 슈퍼컴퓨터 Alps. 화면에는 「사진: 슈퍼컴퓨터 Alps (스위스 CSCS)」로 표기) · Marco Abram, CSCS · CC BY-SA 3.0
  - DeepSeek-V3/R1 프리필·디코드 구성 그림 (`deepseek-prefill-decode.jpg`) · 발표자 제공 (DeepSeek 공개 자료 기반) · 자유 라이선스 아님. 화면에서는 위쪽 머리말(제목·HW 줄)을 잘라 내고 보여 줌

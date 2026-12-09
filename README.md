# 제안서 표지 하네스

제안요청서(RFP)를 넣으면 AI 에이전트가 표지 시안을 만들어요. 에이전트는 표지 콘셉트를 잡고, GPT로 표지 요소를 그리고, **A4 가로 300dpi 표지 시안**(배경판과 글배치 예시)을 뽑아요. Claude Code와 Codex에서 쓸 수 있어요.

| A · 3D 일러스트 | B · 사진 모자이크 | C · 풀블리드 다크 |
|---|---|---|
| ![A](assets/sample-A.jpg) | ![B](assets/sample-B.jpg) | ![C](assets/sample-C.jpg) |

위 세 장은 가상의 사업 「예시대학교 차세대 통합 포털 고도화 사업」으로 이 하네스를 끝까지 돌려 나온 결과예요. 입력은 [`examples/sample/brief.json`](examples/sample/brief.json)이에요.

> **결과 모양은 정해져 있지 않아요.** 고정된 것은 일하는 순서와 검수 기준이에요. 색·비주얼·레이아웃은 RFP마다 새로 정해요. 기본 레이아웃 세 개는 시작점일 뿐이고, 맞지 않으면 에이전트가 새 레이아웃을 써요.

## 흐름

```mermaid
flowchart LR
  R[RFP<br/>hwpx · pdf] --> S1[① RFP 읽기]
  S1 --> S2[② 콘셉트 · 방향 2~3개]
  S2 -->|사람 확인| S3[③ 요소 이미지<br/>GPT]
  S3 -->|그림 검수| S4[④ 레이아웃<br/>고르기 · 만들기]
  S4 --> S5[⑤ 합성 · 검수]
  S5 --> S6[⑥ 전달]
```

| 단계 | 하는 일 | 도구 | 남는 것 |
|---|---|---|---|
| ① RFP 읽기 | 발주기관, 사업명, 일정, 핵심 과업을 찾아요. 찾은 줄도 함께 적어요 | `scripts/rfp_text.py` | `rfp.txt` |
| ② 콘셉트·방향 | 부제로 쓸 콘셉트 문장 하나와, 서로 다른 방향 2~3개(비주얼·분위기·색)를 정해요 | 에이전트 | `brief.json` |
| ③ 요소 이미지 | 방향마다 GPT로 그림 한 장을 뽑아요. 글자·로고가 섞이면 다시 뽑아요 | `scripts/gen_element.py` (Codex 이미지 생성) | `elements/<id>-<n>.png` |
| ④ 레이아웃 | 기본 레이아웃을 고르거나, 방향에 맞게 새로 써요 | `layouts/*.html` | (선택) `layouts/<새 이름>.html` |
| ⑤ 합성·검수 | 크롬으로 3508×2480을 찍어요. 스크립트가 크기와 글 넘침을 검사하고, 사람 눈 체크리스트도 거쳐요 | `scripts/compose.py` | `out/*.png` |
| ⑥ 전달 | 결과 경로, 방향별 한 줄 설명, 사람이 할 일(CI 넣기, 날짜 확정)을 알려요 | 에이전트 | — |

각 단계의 기준과 관문은 [`skills/proposal-cover/SKILL.md`](skills/proposal-cover/SKILL.md)에 있어요.

## 사용법

### 1. 처음 한 번 준비

| 준비물 | 확인 | 없으면 |
|---|---|---|
| Python 3.9 이상 | `python3 --version` | macOS: `brew install python`. `pip install`은 필요 없어요(표준 라이브러리만 써요) |
| Chrome 또는 Chromium | 설치돼 있으면 자동으로 찾아요 | 설치하거나, 다른 위치면 `export CHROME=/경로/chrome` |
| Codex CLI + ChatGPT 로그인 | `codex --version`, `codex login` | `npm i -g @openai/codex` 후 `codex login`. 없으면 ChatGPT에서 직접 그리는 수동 방식으로 써요 |
| (PDF RFP일 때) pdftotext | `pdftotext -v` | `brew install poppler`. hwpx는 따로 필요 없어요 |

Claude Code에 하네스를 설치해요.

```text
/plugin marketplace add Power-xc/proposal-cover-harness
/plugin install proposal-cover-harness@proposal-cover-harness
```

### 2. 표지 만들기

RFP 파일이 있는 폴더에서 Claude Code를 열고 이렇게 말해요.

```text
이 RFP로 제안서 표지 만들어줘: ./제안요청서.hwpx
```

그다음은 에이전트가 아래 순서로 진행해요. 사람이 할 일은 **굵게** 적었어요.

1. `proposal-cover/<날짜>_<기관>/` 작업 폴더를 만들고 RFP를 읽어요.
2. 발주기관, 사업명, 일정, 핵심 과업을 찾아 근거 줄과 함께 보여 줘요. 일정이 RFP에 없으면 `20XX. XX`로 두고 알려 줘요.
3. 콘셉트 문장 하나와 방향 2~3개를 표로 보여 줘요. **고를 방향을 말하거나 "알아서"라고 해요.**
4. 방향마다 GPT로 요소 그림을 뽑고, 에이전트가 직접 열어 검수해요. 글자·로고가 섞이면 다시 뽑아요.
5. 표지를 합성하고 체크리스트(겹침, 읽는 순서, 대비, 기관명·날짜 일치)로 검수해요.
6. `out/` 경로와 방향별 한 줄 설명을 알려 줘요. **발주기관·제안사 CI 파일을 주고 날짜를 확정해요.**

그림 생성은 장당 1분 안팎이고, 방향끼리는 동시에 돌려요. 합성은 방향당 10초 정도 걸려요.

### 3. 고치기 — 이렇게 말하면 돼요

| 하고 싶은 것 | 이렇게 말하기 | 에이전트가 하는 일 |
|---|---|---|
| 한 방향만 다시 | 「B 그림 다시 뽑아줘. 사람 없는 정면 사진으로」 | 프롬프트를 고쳐 `gen_element.py --id B`, `compose.py --only B` |
| 색 바꾸기 | 「A를 기관 색 초록으로」 | 그 방향의 `palette`만 바꿔 다시 합성 |
| CI 넣기 | 「발주기관 로고는 ./ci/기관.png, 우리 로고는 ./ci/회사.png」 | `client_logo`·`company_logo` 지정 |
| 제목 줄바꿈 | 「사업명을 '수요자 맞춤형 / 정보시스템 고도화 사업'으로 끊어줘」 | `title` 배열 수정 |
| 가진 사진 쓰기 | 「B는 ./photo/캠퍼스.jpg 써줘」 | `element.file` 지정, 생성 건너뜀 |
| 새 느낌 | 「셋 다 별로야. 데이터 흐름 같은 추상 그래픽 방향 하나 더」 | 방향 추가. 맞는 레이아웃이 없으면 작업 폴더에 새로 씀 |

### 4. 결과물

`proposal-cover/<날짜>_<기관>/out/`에 방향마다 두 장이 나와요. 모두 3508×2480 px, 300dpi PNG라서 PPT·한글에 넣으면 A4 가로 크기로 바로 앉아요.

| 파일 | 쓰는 곳 |
|---|---|
| `NN_<id>_배경(글없음).png` | PPT 표지 배경으로 깔고 글을 직접 얹어요 |
| `NN_<id>_글배치_예시.png` | 글을 얹어 본 완성 예시예요. 배치 기준으로 넘기거나 그대로 써요 |

`brief.json`에 쓴 프롬프트와 판단 근거가 남아 있어서, 같은 결과를 다시 뽑거나 이어서 고칠 수 있어요.

### 5. Codex에서 쓰기

`.codex-plugin/`이 들어 있어서 Codex 플러그인으로도 읽혀요. 아니면 저장소를 클론한 뒤 「`skills/proposal-cover/SKILL.md` 순서대로 이 RFP 표지 만들어줘」라고 시켜도 돼요.

### 6. 스크립트만 쓰기

에이전트 없이 손으로 돌릴 수도 있어요.

```bash
git clone https://github.com/Power-xc/proposal-cover-harness && cd proposal-cover-harness

python3 scripts/rfp_text.py 제안요청서.hwpx --out work/rfp.txt          # ① RFP 텍스트
# ② work/brief.json 작성 (examples/sample/brief.json 참고)
python3 scripts/gen_element.py work/brief.json --id A                  # ③ 요소 이미지 (Codex)
python3 scripts/gen_element.py work/brief.json --id A --backend manual # ③ ChatGPT에 직접 넣을 프롬프트만
python3 scripts/compose.py work/brief.json                             # ⑤ 표지 PNG (--only A 로 하나만)

python3 scripts/compose.py examples/sample/brief.json                  # 예시 6장 바로 뽑아 보기
```

### 7. 막힐 때

| 증상 | 원인과 해결 |
|---|---|
| `codex 가 이미지를 만들지 못했습니다` | Codex 로그인이 풀렸거나 사용량 한도예요. `codex login` 후 다시 하거나 `--backend manual`로 ChatGPT에서 그려요 |
| `Chrome/Chromium 을 찾지 못했습니다` | 크롬을 설치하거나 `CHROME=/경로/chrome`으로 알려 줘요 |
| `글이 글 영역을 넘쳤습니다` | 사업명 한 줄이 16자를 넘었어요. 두 줄로 나누거나 줄여요 |
| `.hwp 는 읽지 못합니다` | 한글에서 [다른 이름으로 저장] → hwpx나 pdf로 저장해요 |
| 그림에 글자가 들어감 | 다시 뽑아요. 글은 HTML로 얹기 때문에 그림에는 글자가 없어야 해요 |
| 일러스트 둘레에 사각형이 보임 | `illustration` 레이아웃은 흰 바탕 그림을 기준으로 해요. 바탕이 흰색이 아니면 프롬프트에 흰 바탕을 다시 강조해요 |

## 실험

실제 공공 제안 두 건에 하네스를 돌려 본 결과예요. 과정, 하네스가 잡아낸 것, 고친 점은 [`examples/experiments/`](examples/experiments/README.md)에 있어요.

| 국립부경대학교 (RFP로 진행) | 부산교통공사 (기존 자료로 진행) |
|---|---|
| ![부경대 A](examples/experiments/261209_부경대/preview/A.jpg) | ![부산교통공사 C](examples/experiments/261209_부산교통공사/preview/C.jpg) |

## brief.json

| 칸 | 뜻 |
|---|---|
| `client` · `title` · `concept` · `event` · `date` | 표지 글이에요. `title`은 줄마다 배열 한 칸이에요(1~2줄). |
| `client_logo` · `company_logo` | 받은 CI 파일 경로예요. 비워 두면 「발주기관 CI」·「제안사 CI」 자리 표시가 들어가요. |
| `directions[]` | 방향 2~3개예요. |
| └ `id` · `name` · `why` | 식별자, 이름, 이 방향이 RFP 어디서 나왔는지예요. |
| └ `layout` | `illustration` · `photo-mosaic` · `full-bleed` 중 하나, 또는 작업 폴더 안 HTML 경로예요. |
| └ `element` | `{preset, fields, size}`(프리셋 칸 채우기), `{prompt, size}`(자유 프롬프트), `{file}`(가진 이미지 쓰기) 중 하나예요. |
| └ `palette` | 레이아웃의 CSS 변수를 덮어써요. 예: `{"--client": "#2F6B66"}` |

## 지키는 것

- **그림 안에 글자를 넣지 않아요.** 한글은 모두 HTML로 조판해요. GPT가 그린 글자는 깨지고 고칠 수도 없어요.
- **기관명·사업명·날짜는 RFP에 적힌 그대로 써요.** 없으면 지어내지 않고 사람에게 물어요.
- **CI는 받은 파일만 넣어요.** 웹에서 기관 로고를 내려받아 쓰지 않아요.
- **고객 RFP 원본과 추출 텍스트는 공개 저장소에 올리지 않아요.** RFP의 보안유지 조항을 먼저 확인해요. 결과물을 공유할 때도 표지에 들어간 기관명·사업명 밖의 RFP 내용은 빼요. 작업 폴더(`work/`, `proposal-cover/`)는 저장소 밖에 두거나 `.gitignore`에 넣어요.

## 폴더

```text
skills/proposal-cover/SKILL.md   하네스 본체: 단계, 관문, 검수 체크리스트
scripts/rfp_text.py              RFP(hwpx·pdf·txt) → 텍스트
scripts/gen_element.py           brief → GPT 프롬프트 → 요소 이미지 (Codex / 수동)
scripts/compose.py               brief + 요소 + 레이아웃 → 3508×2480 PNG (Chrome 헤드리스)
prompts/                         이미지 프롬프트 프리셋 ({칸} 채우기)
layouts/                         기본 레이아웃 3개 + 레이아웃 약속(README)
examples/sample/                 예시 brief와 GPT 요소 이미지 (가상 사업)
examples/experiments/            실제 공공 제안 2건 실험 기록 (RFP 원본 제외)
tests/                           Chrome·Codex 없이 도는 단위 검사
```

## 라이선스

MIT. 글꼴 [Pretendard](https://github.com/orioncactus/pretendard)(SIL OFL)는 렌더링할 때 CDN이나 설치된 글꼴에서 불러오고, 저장소에는 넣지 않았어요. 예시 이미지는 이 하네스로 GPT(Codex 이미지 생성)에서 뽑은 거예요.

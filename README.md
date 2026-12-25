# 제안서 표지 하네스

[![ci](https://github.com/Power-xc/proposal-cover-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/Power-xc/proposal-cover-harness/actions/workflows/ci.yml)
![license](https://img.shields.io/badge/license-MIT-blue)
![version](https://img.shields.io/badge/version-1.1.1-informational)

제안요청서(RFP)를 넣으면 AI 에이전트가 **A4 가로 300dpi 제안서 표지 시안**을 만들어요. 순서는 이래요.
1. RFP에서 발주기관, 사업명, 일정을 찾아요.
2. 콘셉트와 방향 2~3개를 잡아요.
3. GPT로 표지 요소 그림을 그려요.
4. 레이아웃에 합성해 배경판과 글배치 예시를 뽑아요.

디자이너가 없는 제안 팀도 같은 순서와 검수 기준으로 표지를 만들 수 있게 하려고 만들었어요. Claude Code와 Codex에서 플러그인으로 설치해 써요.

| A · 정돈된 3D 오브젝트 | B · 사진 모자이크 | C · 풀블리드 다크 |
|---|---|---|
| ![A](assets/sample-A.jpg) | ![B](assets/sample-B.jpg) | ![C](assets/sample-C.jpg) |

위 세 장은 가상의 「예시대학교 차세대 통합 포털 고도화 사업」으로 하네스를 끝까지 돌린 결과예요. 입력은 [`examples/sample/brief.json`](examples/sample/brief.json)이에요. 실제 공공 제안 두 건에 돌린 결과는 [실험](#실험)에 있어요.

> **결과 모양은 정해져 있지 않아요.** 고정된 것은 일하는 순서와 검수 기준이에요. 색·비주얼·레이아웃은 RFP마다 새로 정해요. 기본 레이아웃 세 개는 시작점일 뿐이고, 맞지 않으면 에이전트가 새 레이아웃을 써요.

## 목차

- [빠른 시작](#빠른-시작)
- [흐름](#흐름)
- [사용법](#사용법): 준비물, 설치, 표지 만들기, 고치기, 결과물, 스크립트만 쓰기, 막힐 때
- [실험](#실험)
- [brief.json](#briefjson)
- [레이아웃 직접 만들기](#레이아웃-직접-만들기)
- [지키는 것](#지키는-것)
- [폴더](#폴더) · [변경 기록](#변경-기록) · [라이선스](#라이선스)

## 빠른 시작

```bash
# 1) 준비: Chrome, Python 3.9+, Codex CLI 로그인
npm i -g @openai/codex && codex login

# 2) 설치 (Claude Code)
claude plugin marketplace add Power-xc/proposal-cover-harness
claude plugin install proposal-cover-harness@proposal-cover-harness
```

```text
# 3) RFP 가 있는 폴더에서 Claude Code 를 열고
이 RFP로 제안서 표지 만들어줘: ./제안요청서.hwpx
```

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

### 1. 준비물

| 준비물 | 확인 | 없으면 |
|---|---|---|
| Python 3.9 이상 | `python3 --version` | macOS: `brew install python`. `pip install`은 필요 없어요(표준 라이브러리만 써요) |
| Chrome 또는 Chromium | 기본 설치 위치면 자동으로 찾아요 | 설치하거나, 다른 위치면 `export CHROME=/경로/chrome` |
| Codex CLI + ChatGPT 로그인 | `codex --version` | `npm i -g @openai/codex` 후 `codex login`. 그림은 로그인한 ChatGPT 요금제 사용량으로 그려요 |
| (PDF RFP일 때) pdftotext | `pdftotext -v` | `brew install poppler`. hwpx는 따로 필요 없어요 |

Codex가 없어도 쓸 수 있어요. 에이전트가 프롬프트를 알려 주면, ChatGPT에서 직접 그려 안내된 경로에 저장하면 돼요.

### 2. 설치

**Claude Code**: 터미널에서 실행하거나, Claude Code 안에서 앞의 `claude`를 `/`로 바꿔 입력해요.

```bash
claude plugin marketplace add Power-xc/proposal-cover-harness
claude plugin install proposal-cover-harness@proposal-cover-harness
```

**Codex**

```bash
codex plugin marketplace add Power-xc/proposal-cover-harness
codex plugin add proposal-cover-harness@proposal-cover-harness
```

**업데이트와 삭제**

| | Claude Code | Codex |
|---|---|---|
| 업데이트 | `claude plugin marketplace update proposal-cover-harness`<br/>`claude plugin update proposal-cover-harness@proposal-cover-harness` | `codex plugin marketplace upgrade` |
| 삭제 | `claude plugin uninstall proposal-cover-harness@proposal-cover-harness` | `codex plugin remove proposal-cover-harness@proposal-cover-harness` |

Claude Code는 업데이트한 뒤 다시 시작해야 반영돼요.

### 3. 표지 만들기

RFP 파일이 있는 폴더에서 Claude Code(또는 Codex)를 열고 이렇게 말해요. Claude Code에서는 `/proposal-cover-harness:proposal-cover`로 직접 불러도 돼요.

```text
이 RFP로 제안서 표지 만들어줘: ./제안요청서.hwpx
```

그다음은 에이전트가 아래 순서로 진행해요. 사람이 할 일은 **굵게** 적었어요.

1. 지금 폴더에 `proposal-cover/<날짜>_<기관>/` 작업 폴더를 만들고 RFP를 읽어요.
2. 발주기관, 사업명, 일정, 핵심 과업을 찾아 근거 줄과 함께 보여 줘요. 일정이 RFP에 없으면 `20XX. XX`로 두고 알려 줘요.
3. 콘셉트 문장 하나와 방향 2~3개를 표로 보여 줘요. **고를 방향을 말하거나 "알아서"라고 해요.**
4. 방향마다 GPT로 요소 그림을 뽑고, 에이전트가 직접 열어 검수해요. 글자·로고가 섞이면 다시 뽑아요.
5. 표지를 합성하고 체크리스트(겹침, 읽는 순서, 대비, 기관명·날짜 일치)로 검수해요.
6. `out/` 경로와 방향별 한 줄 설명을 알려 줘요. **발주기관·제안사 CI 파일을 주고 날짜를 확정해요.**

그림 생성은 장당 1분 안팎이고, 방향끼리는 동시에 돌려요. 합성은 방향당 10초 정도 걸려요.

RFP가 없어도 돼요. 「부산교통공사 임직원 포털 고도화 제안서 표지 만들어줘. 참고 자료는 ./자료/」처럼 사업명과 참고 자료를 주면 거기서 시작해요. 이때 RFP에서 확인하지 못한 칸은 임시값으로 두고 알려 줘요.

### 4. 고치기 — 이렇게 말하면 돼요

| 하고 싶은 것 | 이렇게 말하기 | 에이전트가 하는 일 |
|---|---|---|
| 한 방향만 다시 | 「B 그림 다시 뽑아줘. 사람 없는 정면 사진으로」 | 프롬프트를 고쳐 `gen_element.py --id B`, `compose.py --only B` |
| 색 바꾸기 | 「A를 기관 색 초록으로」 | 그 방향의 `palette`만 바꿔 다시 합성 |
| CI 넣기 | 「발주기관 로고는 ./ci/기관.png, 우리 로고는 ./ci/회사.png」 | `client_logo`·`company_logo` 지정 |
| 제목 줄바꿈 | 「사업명을 '수요자 맞춤형 / 정보시스템 고도화 사업'으로 끊어줘」 | `title` 배열 수정 |
| 가진 사진 쓰기 | 「B는 ./photo/캠퍼스.jpg 써줘」 | `element.file` 지정, 생성 건너뜀 |
| 날짜 확정 | 「일정은 2027. 03으로」 | `date` 수정 후 글배치 예시만 다시 합성 |
| 새 느낌 | 「셋 다 별로야. 데이터 흐름 같은 추상 그래픽 방향 하나 더」 | 방향 추가. 맞는 레이아웃이 없으면 작업 폴더에 새로 씀 |

### 5. 결과물

`proposal-cover/<날짜>_<기관>/out/`에 방향마다 두 장이 나와요. 모두 3508×2480 px, 300dpi PNG라서 PPT·한글에 넣으면 A4 가로 크기로 바로 앉아요.

| 파일 | 쓰는 곳 |
|---|---|
| `NN_<id>_배경(글없음).png` | PPT 표지 배경으로 깔고 글을 직접 얹어요 |
| `NN_<id>_글배치_예시.png` | 글을 얹어 본 완성 예시예요. 배치 기준으로 넘기거나 그대로 써요 |

작업 폴더 전체는 아래와 같아요. `brief.json`에 쓴 프롬프트와 판단 근거가 남아 있어서, 같은 결과를 다시 뽑거나 이어서 고칠 수 있어요.

```text
proposal-cover/261209_부경대/
├── rfp/            RFP 원본 사본
├── rfp.txt         추출한 텍스트
├── brief.json      표지 글, 방향, 프롬프트, 근거
├── elements/       GPT 요소 그림 (A-1.png, A-2.png …, 최신 것을 씀)
├── layouts/        (있으면) 이 건만을 위해 새로 쓴 레이아웃
└── out/            결과 PNG
```

### 6. 스크립트만 쓰기

에이전트 없이 손으로 돌릴 수도 있어요.

```bash
git clone https://github.com/Power-xc/proposal-cover-harness && cd proposal-cover-harness

python3 scripts/rfp_text.py 제안요청서.hwpx --out work/rfp.txt          # ① RFP 텍스트
# ② work/brief.json 작성 (아래 brief.json 칸 설명과 examples/ 참고)
python3 scripts/gen_element.py work/brief.json --id A                  # ③ 요소 이미지 (Codex)
python3 scripts/gen_element.py work/brief.json --id A --backend manual # ③ ChatGPT에 직접 넣을 프롬프트만
python3 scripts/compose.py work/brief.json                             # ⑤ 표지 PNG (--only A 로 하나만)

python3 scripts/compose.py examples/sample/brief.json                  # 예시 6장 바로 뽑아 보기
python3 -m unittest discover -s tests                                  # 단위 검사
```

### 7. 막힐 때

| 증상 | 원인과 해결 |
|---|---|
| `codex 가 이미지를 만들지 못했습니다` | Codex 로그인이 풀렸거나 사용량 한도예요. `codex login` 후 다시 하거나 `--backend manual`로 ChatGPT에서 그려요 |
| `Chrome/Chromium 을 찾지 못했습니다` | 크롬을 설치하거나 `CHROME=/경로/chrome`으로 알려 줘요 |
| `글이 글 영역을 넘쳤습니다` | 사업명 한 줄이 16자를 넘었어요. 두 줄로 나누거나 줄여요 |
| `.hwp 는 읽지 못합니다` | 한글에서 [다른 이름으로 저장] → hwpx나 pdf로 저장해요 |
| `요소 이미지가 없습니다` | 그 방향의 그림을 아직 안 뽑았어요. `gen_element.py --id <id>`를 먼저 돌리거나 `element.file`로 지정해요 |
| 그림에 글자가 들어감 | 다시 뽑아요. 글은 HTML로 얹기 때문에 그림에는 글자가 없어야 해요 |
| 일러스트 둘레에 사각형이 보임 | `illustration` 레이아웃은 흰 바탕 그림을 기준으로 해요. 바탕이 흰색이 아니면 프롬프트에 흰 바탕을 다시 강조해요 |
| 업데이트했는데 그대로임 | Claude Code를 다시 시작해요. 그래도 그대로면 마켓플레이스 업데이트부터 다시 해요 |

## 실험

실제 공공 제안 두 건에 하네스를 처음부터 끝까지 돌린 결과예요. 과정, 하네스가 잡아낸 것, 실험하며 고친 점은 [`examples/experiments/`](examples/experiments/README.md)에 있어요.

| 국립부경대학교 (RFP로 진행) | 부산교통공사 (기존 자료로 진행) |
|---|---|
| ![부경대 A](examples/experiments/261209_부경대/preview/A.jpg) | ![부산교통공사 C](examples/experiments/261209_부산교통공사/preview/C.jpg) |

부경대 건에서는 하네스가 사람이 놓친 것을 잡았어요. 예전에 손으로 만든 표지에는 「제안설명회 2026. 11」이 적혀 있었는데, RFP에는 사업 설명회가 없고 평가 일시도 추후 통보였어요. 하네스는 「제안 발표 · 20XX. XX」로 바로잡았어요.

## brief.json

에이전트가 ② 단계에서 쓰는 설계도예요. 손으로 써도 돼요.

```json
{
  "client": "예시대학교",
  "title": ["차세대 통합 포털", "고도화 사업"],
  "concept": "AI 기반 맞춤형 학생 서비스 플랫폼",
  "event": "제안 발표",
  "date": "2027. 03",
  "client_logo": null,
  "company_logo": null,
  "directions": [
    {
      "id": "A",
      "name": "정돈된 3D 오브젝트",
      "why": "포털 하나로 학생 서비스를 모으는 사업이라 허브를 주인공으로",
      "layout": "illustration",
      "palette": {"--client": "#2B4C7E"},
      "element": {
        "preset": "3d-illustration",
        "size": "1536x1024",
        "fields": {
          "center": "a matte white hexagon hub with a small navy sparkle emblem",
          "landmark": "a modern university main building with a slim clock tower",
          "cards": ["student profile card", "chat bubble", "calendar"],
          "tone": "muted navy blue (#2B4C7E)"
        }
      }
    }
  ]
}
```

| 칸 | 뜻 |
|---|---|
| `client` · `title` · `concept` · `event` · `date` | 표지 글이에요. `title`은 줄마다 배열 한 칸이에요(1~2줄, 한 줄 12자 안팎). |
| `client_logo` · `company_logo` | 받은 CI 파일 경로(brief.json 기준)예요. 비워 두면 「발주기관 CI」·「제안사 CI」 자리 표시가 들어가요. |
| `directions[]` | 방향 2~3개예요. |
| └ `id` · `name` · `why` | 식별자, 이름, 이 방향이 RFP 어디서 나왔는지예요. |
| └ `layout` | `illustration` · `photo-mosaic` · `full-bleed` 중 하나, 또는 작업 폴더 안 HTML 경로예요. |
| └ `element` | 셋 중 하나예요. `{preset, fields, size}`는 프리셋 칸 채우기, `{prompt, size}`는 자유 프롬프트, `{file}`은 가진 이미지 쓰기예요. `size`는 `1536x1024` · `1024x1536` · `1024x1024`예요. |
| └ `palette` | 레이아웃의 CSS 변수를 덮어써요. 쓸 수 있는 변수는 각 레이아웃 HTML 맨 위에 있어요. |

## 레이아웃 직접 만들기

기본 레이아웃 세 개로 안 되는 방향은 HTML 한 장으로 새로 만들어요. 캔버스 1754×1240 CSS px, 글은 `.text` 안, 치환 자리(`$client` 등)만 지키면 `compose.py`가 같은 방식으로 뽑아요. 약속은 [`layouts/README.md`](layouts/README.md)에 있어요. 기본 레이아웃 하나를 작업 폴더에 복사해 고치는 게 가장 빨라요.

| 레이아웃 | 어울리는 방향 | 요소 그림 |
|---|---|---|
| `illustration` | 정돈된 3D 오브젝트 하나와 강조색 하나. 서비스·보안·플랫폼 사업 | 흰 바탕 무광 3D 일러스트 (가로) |
| `photo-mosaic` | 차분하고 신뢰감 있는 안. 기관·캠퍼스·시설 사업 | 건물·현장 사진 (세로) |
| `full-bleed` | 무게감 있는 다크 표지. 최종 발표·심사용 | 화면 가득 쓸 사진·그림 (가로) |

## 지키는 것

- **그림 안에 글자를 넣지 않아요.** 한글은 모두 HTML로 조판해요. GPT가 그린 글자는 깨지고 고칠 수도 없어요.
- **기관명·사업명·날짜는 RFP에 적힌 그대로 써요.** 없으면 지어내지 않고 사람에게 물어요.
- **CI는 받은 파일만 넣어요.** 웹에서 기관 로고를 내려받아 쓰지 않아요.
- **고객 RFP 원본과 추출 텍스트는 공개 저장소에 올리지 않아요.** 먼저 RFP의 보안유지 조항을 확인해요. 결과물을 공유할 때도 표지에 들어간 기관명·사업명 밖의 RFP 내용은 빼요. 작업 폴더(`proposal-cover/`, `work/`)는 저장소 밖에 두거나 `.gitignore`에 넣어요.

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
.claude-plugin/ · .codex-plugin/ Claude Code · Codex 플러그인 매니페스트
```

## 변경 기록

| 버전 | 날짜 | 내용 |
|---|---|---|
| 1.1.1 | 2026-12-26 | 앞서 뽑은 그림을 지운 뒤 다시 뽑으면 남은 그림을 덮어쓰던 문제를 고쳤어요. 스킬 설명을 짧게 줄였어요 |
| 1.1.0 | 2026-12-09 | `illustration` 레이아웃을 차분하게 바꿨어요(리본·글로우·그라데이션을 빼고 강조색 하나로). 3D 프롬프트를 무광·카드 3개 이하로 바꿨어요. 실제 제안 2건 실험과 사용법을 추가했어요 |
| 1.0.0 | 2026-12-09 | 첫 공개. RFP 읽기, Codex 이미지 생성, 레이아웃 3개, 합성·검수 |

## 라이선스

MIT. 글꼴 [Pretendard](https://github.com/orioncactus/pretendard)(SIL OFL)는 렌더링할 때 CDN이나 설치된 글꼴에서 불러오고, 저장소에는 넣지 않았어요. 예시와 실험 이미지는 이 하네스로 GPT(Codex 이미지 생성)에서 뽑은 거예요.

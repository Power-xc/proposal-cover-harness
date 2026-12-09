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

## 준비물

- Python 3.9 이상. 표준 라이브러리만 써서 `pip install`이 필요 없어요.
- Google Chrome 또는 Chromium. 위치가 다르면 `CHROME=/경로/chrome`으로 알려 주세요.
- 이미지 생성은 아래 둘 중 하나를 써요.
  - [Codex CLI](https://github.com/openai/codex) + ChatGPT 로그인. 자동으로 돌아가고, 한 장에 1분 안팎 걸려요.
  - ChatGPT 직접 사용. `--backend manual`이 프롬프트와 저장 경로를 알려 줘요.
- PDF RFP를 읽으려면 `pdftotext`가 필요해요(`brew install poppler`). hwpx는 따로 필요 없어요.

## 설치와 사용

### Claude Code

```text
/plugin marketplace add Power-xc/proposal-cover-harness
/plugin install proposal-cover-harness@proposal-cover-harness
```

설치한 뒤 이렇게 말하면 돼요.

```text
이 RFP로 제안서 표지 만들어줘: ./제안요청서.hwpx
```

### Codex

`.codex-plugin/`이 들어 있어서 Codex 플러그인으로도 읽혀요. 아니면 저장소를 클론한 뒤 「`skills/proposal-cover/SKILL.md` 순서대로 이 RFP 표지 만들어줘」라고 시켜도 돼요.

### 스크립트만 쓰기

에이전트 없이 손으로 돌릴 수도 있어요.

```bash
git clone https://github.com/Power-xc/proposal-cover-harness && cd proposal-cover-harness

python3 scripts/rfp_text.py 제안요청서.hwpx --out work/rfp.txt          # ① RFP 텍스트
# ② work/brief.json 작성 (examples/sample/brief.json 참고)
python3 scripts/gen_element.py work/brief.json --id A                  # ③ 요소 이미지 (Codex)
python3 scripts/gen_element.py work/brief.json --id A --backend manual # ③ ChatGPT에 직접 넣을 프롬프트만
python3 scripts/compose.py work/brief.json                             # ⑤ 표지 PNG

python3 scripts/compose.py examples/sample/brief.json                  # 예시 6장 바로 뽑아 보기
```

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

## 결과물

방향마다 두 장이 나와요. 둘 다 3508×2480 px, 300dpi PNG라서 PPT·한글에 넣으면 A4 크기로 바로 앉아요.

- `NN_<id>_배경(글없음).png`: PPT 표지에 깔고 글을 직접 얹을 때 써요.
- `NN_<id>_글배치_예시.png`: 글을 얹어 본 완성 예시예요. 디자이너나 작성자에게 배치 기준으로 넘겨요.

## 지키는 것

- **그림 안에 글자를 넣지 않아요.** 한글은 모두 HTML로 조판해요. GPT가 그린 글자는 깨지고 고칠 수도 없어요.
- **기관명·사업명·날짜는 RFP에 적힌 그대로 써요.** 없으면 지어내지 않고 사람에게 물어요.
- **CI는 받은 파일만 넣어요.** 웹에서 기관 로고를 내려받아 쓰지 않아요.
- **고객 RFP와 결과물은 공개 저장소에 올리지 않아요.** `work/`는 `.gitignore`에 들어 있어요.

## 폴더

```text
skills/proposal-cover/SKILL.md   하네스 본체: 단계, 관문, 검수 체크리스트
scripts/rfp_text.py              RFP(hwpx·pdf·txt) → 텍스트
scripts/gen_element.py           brief → GPT 프롬프트 → 요소 이미지 (Codex / 수동)
scripts/compose.py               brief + 요소 + 레이아웃 → 3508×2480 PNG (Chrome 헤드리스)
prompts/                         이미지 프롬프트 프리셋 ({칸} 채우기)
layouts/                         기본 레이아웃 3개 + 레이아웃 약속(README)
examples/sample/                 예시 brief와 GPT 요소 이미지
tests/                           Chrome·Codex 없이 도는 단위 검사
```

## 라이선스

MIT. 글꼴 [Pretendard](https://github.com/orioncactus/pretendard)(SIL OFL)는 렌더링할 때 CDN이나 설치된 글꼴에서 불러오고, 저장소에는 넣지 않았어요. 예시 이미지는 이 하네스로 GPT(Codex 이미지 생성)에서 뽑은 거예요.

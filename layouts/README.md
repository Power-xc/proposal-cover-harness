# 레이아웃 약속

레이아웃은 HTML 한 장이에요. 기본으로 세 개를 넣어 두었지만 **정답 틀은 아니에요.** RFP 방향에 맞지 않으면 작업 폴더에 새 HTML을 쓰고 `brief.json`의 `layout`에 그 경로를 적으면 돼요. `compose.py`는 아래 약속만 지키면 어떤 레이아웃이든 같은 방식으로 뽑아요.

| 레이아웃 | 어울리는 방향 | 요소 이미지 |
|---|---|---|
| `illustration` | 정돈된 3D 오브젝트 하나와 강조색 하나. 서비스·보안·플랫폼 사업 | 흰 바탕 무광 3D 일러스트 (가로) |
| `photo-mosaic` | 차분하고 신뢰감 있는 안. 기관·캠퍼스·시설 사업 | 건물·현장 사진 (세로) |
| `full-bleed` | 무게감 있는 다크 표지. 최종 발표·심사용 | 화면 가득 쓸 사진·그림 (가로) |

## 지켜야 할 것

1. **캔버스는 1754×1240 CSS px예요.** `compose.py`가 2배로 찍어 3508×2480(A4 가로 300dpi)을 만들어요. `body`의 크기를 바꾸지 마세요.
2. **치환 자리.** `string.Template` 문법(`$이름`)이에요. CSS·JS 안에서 `$` 글자가 필요하면 `$$`로 써요.

   | 자리 | 들어가는 것 |
   |---|---|
   | `$common_css` · `$fit_js` | `_shared/`의 공통 스타일과 글 맞춤 스크립트 |
   | `$palette_css` | `direction.palette`로 덮어쓴 CSS 변수. 기본 변수 정의 **뒤에** 두세요 |
   | `$mode` | `bg`(배경만) 또는 `full`(글 포함). `body` class에 넣어요 |
   | `$element_uri` | 요소 이미지 data URI |
   | `$client` · `$title_html` · `$concept` · `$event` · `$date` | 표지 글. `$title_html`은 줄마다 `<div class="line">`이에요 |
   | `$client_ci` · `$client_ci_class` · `$company_ci` · `$company_ci_class` | 로고 이미지 또는 "발주기관 CI"·"제안사 CI" 자리 표시 |

3. **글은 모두 `.text` 안에 넣어요.** `body.bg`일 때 `.text`가 숨겨져서 "배경(글없음)" 판이 나와요. 배경판에 남아야 하는 장식은 `.text` 밖에 두세요.
4. **글 맞춤 검사.** `.text[data-max]`에 글 영역 너비(px)를 적어요. `fit.js`가 `.title .line`과 `.concept`가 이 너비를 넘으면 글자를 줄이고, 그래도 넘치면 `compose.py`가 실패로 알려요.
5. **이미지 안에는 글자를 넣지 않아요.** 한글은 모두 HTML로 조판해요. GPT가 그린 글자는 깨지고, 고칠 수도 없어요.
6. 외부 자원은 Pretendard CDN만 써요. 나머지는 인라인으로 넣어요.

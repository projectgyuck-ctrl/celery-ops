# 소장품 카드 (A안) — 인스타 이미지 만들기

셀러리 대표 이미지 형식. 물건을 박물관 소장품처럼 보여 준다: 오려 낸 실제 제품 사진, `No.` 번호, 라벨, "기록" 도장.

## 장 구성
- `cover`: 표지. 제품 컷아웃 + 품명 / 제조 / 사용 기록
- `story`: 이야기 카드 (기본). 본인 말 헤드라인 + 제품 사진 + 이야기 3~4줄 + 맨 아래 작은 한 줄(물건 · 브랜드 · 유료광고 표기 여부)
- `record`: 칸으로 나눈 기록지 (예전 형식, 필요할 때만)
- `pair`: 같은 브랜드 기록 두 개를 나란히

## 만드는 법
1. 제품 사진(브랜드 공식) 배경 지우기: `python3 -c "from rembg import remove; from PIL import Image; im=remove(Image.open('in.jpg')); im.crop(im.getbbox()).save('cut/slug.png')"`
2. `example_2026-12-12.json`처럼 장마다 내용 적기 (`imgW`/`imgH`로 제품 크기 조절)
3. `node kit/card/card.js 내용.json 저장폴더` → 1080×1350 PNG

## 지킬 것
- 제품은 실제 사진만 (AI로 다시 그리지 않음). 셀럽 얼굴·방송 캡처 금지
- 가격·판매처 칸은 넣지 않는다 (가치 우선). 협찬 여부 칸은 항상 넣는다
- 이야기 우선: 사양·모델명은 넣지 않거나 아주 짧게. 이야기는 장면 → 그 사람의 말 → 브랜드 이야기 순서
- `story` 내용 칸: `quote`, `qsrc`, `story`(줄바꿈은 `<br>`), `meta`, 사진 크기는 `photoW`/`photoH`

# 캐러셀 (4색, 12/14부터 인스타 기본)

기본은 방 이동 투어 (`example_tour_louispoulsen.json`): `cover`(+`scene`) → `room` 방 카드 3장 → `grid` → `heritage`(`tone: light`, `lead`에 브랜드 감성 한 문장) → `summary` 요약표. 리빙 인기 게시물은 실제 공간·방 이동이 주류라서 (12/14 100개 분석). 아래 7장 구성은 예비안.

`scene` (위치 그림): 실제 제품 사진 + 출처에 나온 위치만 평면 도형으로.
- `anchor`: `hang`(펜던트, 테이블 위에 매달림) / `table`(테이블 위에 놓임) / `floor`(바닥에 섬)
- `imgH` 제품 높이, `tableTop` 바닥에서 테이블 높이, `tableW` 테이블 길이, `wood: true`는 출처에 '나무'라고 나온 가구에만
- `shade` 빛이 시작하는 높이(제품 높이 대비), `lightTop`/`lightW` 빛 모양, `cord` 펜던트 줄 길이
- `sticker`: 이름 · 장소 · 물건 라벨 (얼굴 대신)

`carousel.js`. 색은 네 가지만 쓴다: 아이보리 `#F4F1EA`, 셀러리 그린 `#20301F`, 연한 셀러리 `#DCE8D2`, 먹색 `#1D1D1B`. 그림자, 그라데이션, 이모지, 가격표처럼 보이는 배치는 넣지 않는다. 사이트 색은 바꾸지 않는다 (이 색은 SNS 카드에만).

## 7장 구성 (브랜드 한 편)
1. `cover` 매거진 표지형: 대표 제품 + 브랜드가 파는 감성 한 문장
2. `heritage` 헤리티지 포스터형 (그린 바탕): 연도 2개 + 원칙 한 줄
3~5. `label` 박물관 라벨형: `No.` 번호 + 제품 + OBJECT / PLACE / (NOTE) / SOURCE
6. `grid` 스위스 그리드형 (연한 셀러리 바탕): 연결 문장 + 장소별 3칸
7. `index` 인덱스형: 기록 번호 목록 + 독자의 집을 묻는 질문

## 만드는 법
`example_carousel_louispoulsen.json`처럼 적고 `node kit/card/carousel.js 내용.json 저장폴더`. 이미지 경로는 내용 파일 기준 (`cut/슬러그.png`). 글이 넘치면 `OVERFLOW`가 찍힌다.
- `No.`는 사이트 기록 번호 (ITEMS 순서) 그대로. 확인 안 된 번호는 넣지 않는다
- PLACE는 출처에 나온 장소만

# 소장품 카드 (A안) — 인스타 이미지 만들기

셀러리 대표 이미지 형식. 물건을 박물관 소장품처럼 보여 준다: 오려 낸 실제 제품 사진, `No.` 번호, 라벨, "기록" 도장.

## 장 구성
- `cover`: 표지. 제품 컷아웃 + 품명 / 제조 / 사용 기록
- `record`: 기록지. 본인 말(또는 브랜드 사실) 헤드라인 + 나온 장면 / 사양 / 가격·확인일 / 협찬 여부 / 출처
- `pair`: 같은 브랜드 기록 두 개를 나란히

## 만드는 법
1. 제품 사진(브랜드 공식) 배경 지우기: `python3 -c "from rembg import remove; from PIL import Image; im=remove(Image.open('in.jpg')); im.crop(im.getbbox()).save('cut/slug.png')"`
2. `example_2026-12-12.json`처럼 장마다 내용 적기 (`imgW`/`imgH`로 제품 크기 조절)
3. `node kit/card/card.js 내용.json 저장폴더` → 1080×1350 PNG

## 지킬 것
- 제품은 실제 사진만 (AI로 다시 그리지 않음). 셀럽 얼굴·방송 캡처 금지
- 가격에는 확인일, 협찬 여부 칸은 항상 넣는다 (셀러리의 '정찰제')

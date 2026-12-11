# GitHub로 일하는 방법

## 역할
| 누구 | 맡는 일 |
|---|---|
| 피클 | 방송·SNS 감시, 제품 특정, 출처·PPL 확인, 양식 제출, 사이트 반영·배포, 게시 기록 |
| Claude | 관리감독(사실·규칙 검토, 승인 판정), 브랜딩 코치(BRAND.md), 도구 관리(kit/), 숫자 분석·판단, 피클이 못 하는 일 |
| 운영자 | 최종 확인, 방향 결정 |

## 아이템 하나가 지나가는 길
1. **피클** `items/YYYY-MM/{slug}.json` 제출 (다음 날 오전 7시까지)
2. **GitHub 자동 검사** 출처 2개·PPL·협찬·추측·과장·방송 캡처를 검사. 빨간 X면 피클이 고친다
3. **Claude 검토** `reviews/{slug}.md` 첫 줄에 승인 / 보완 / 보류
4. **피클** 승인된 것만 `python kit/celery_kit.py items/.../{slug}.json --out out` 실행
   - `search_index_entry.json` → 사이트 `search-index.json` 형식 그대로
   - `site_entry.json` → 상세 페이지 내용 (PPL 줄 포함)
   - `blog.md`, `threads.txt` → 첫 줄 제휴 고지 포함
5. **피클** 사이트 반영·배포 후 `log/published.csv`에 한 줄 (게시 시각 포함, 오전 9시 마감)
6. **피클** 1일·7일 숫자를 `log/metrics.csv`에 기록
7. **Claude** 주 1회 숫자를 읽고 판단·코칭 메모를 남긴다

## Claude가 저장소를 보는 방법
- 이 저장소는 공개라 Claude가 언제든 읽는다. 테스트 기간에는 매일 오전 7시 15분에 새 제출을 확인한다.
- Claude는 아직 쓰기 권한이 없다. 검토문은 운영자가 `reviews/`에 붙여 넣는다.
  Claude GitHub 앱을 이 저장소에 설치하면 Claude가 직접 남긴다.

## 커밋 메시지
`[아이템] 셀럽 제품` · `[게시] slug` · `[숫자] 날짜` · `[수정] 내용`

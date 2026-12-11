# celery-ops — 셀러리 운영 도구

사이트(https://celeryzip.com, 저장소 projectgyuck)에 올릴 화제템을 같은 규칙으로 빠르게 만들고, 숫자로 판단하기 위한 도구 모음입니다.

## 지금 하는 일: 2주 테스트 (12/11 ~ 12/25)
방송·셀럽 SNS에 나온 리빙템을 방송 다음 날 오전 9시까지 올리고, 건당 7일 방문자를 잰다.
6건 이상 기록 후 7일 방문 중앙값이 1,000명 이상이면 키우고, 300명 미만이면 접는다.

| 파일 | 용도 |
|---|---|
| `WORKFLOW.md` | 누가 무엇을, 아이템이 지나가는 길 (먼저 읽기) |
| `BRAND.md` | 브랜드 기준과 사이트 점검 메모 |
| `items/` · `reviews/` · `log/` | 피클 제출 · Claude 검토 · 게시와 숫자 기록 |
| `pickle_handoff.md` | 피클 역할·마감·규칙·전달 양식 |
| `runbook.md` | 방송 → 다음 날 9시 순서, 이번 주 감시 목록 |
| `kit/template.json` | 아이템 1개 사실 확인 양식 |
| `kit/celery_kit.py` | 양식 → 사이트 항목·블로그·스레드 글. 출처 2개 미만·PPL 미기재·협찬·추측·과장·방송 캡처면 차단 |
| `kit/validate_items.py` | items/ 전체 검사 (GitHub이 올릴 때마다 자동 실행) |
| `kit/audit_site.py` | 사이트 저장소 전체를 수록 규칙으로 점검 → CSV |
| `audit/2026-12-11-items.csv` | 점검 결과: 212개 중 출처 부족 140개, PPL 표기 없음 212개 |
| `tracker.xlsx` | 기록하면 걸린 시간·9시 마감·판단이 자동 계산 |

## 실행
```bash
python kit/celery_kit.py 항목.json --out out        # 규칙 위반이면 게시 불가 이유를 출력
python kit/celery_kit.py 항목.json --draft --out out # 위반이어도 초안 확인용으로 생성
python kit/audit_site.py ../projectgyuck audit/오늘날짜-items.csv
cd kit && python -m pytest -q                       # 규칙 검사 테스트
```

## 수록 규칙 (사이트 README와 동일)
1. 출처 2개 이상 (판매처 페이지는 출처로 세지 않음)
2. PPL은 협찬/비협찬/미확인 중 하나, 협찬이면 싣지 않음
3. 화면에 실제로 보인 것만, 추측 금지
4. 방송 캡처·셀럽 얼굴 이미지 금지
5. 할인 과장 표현 금지
6. 가격은 확인 날짜·판매처와 함께

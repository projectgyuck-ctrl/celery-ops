"""picks/YYYY-MM-DD.json — 피클이 매일 넘기는 '오늘의 마케팅 후보'를 검사한다.
사실(출처·PPL·가격·링크)은 items/**/{slug}.json에 있고, 여기에는 마케팅에 필요한 것만 더한다:
트래픽 근거, 지금 찾는 이유, 셀럽 본인 말, 브랜드 사실, 이미지.
사용법: python kit/validate_picks.py picks/2026-12-12.json   (폴더를 주면 안의 날짜 파일 전부)"""
import json, sys, pathlib
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from celery_kit import validate, HYPE, SPECULATION, sales_words

MIN_PICKS = 2
SITE_PREFIX = "https://celeryzip.com/item/"

def _date_errs(name, d, today):
    try:
        if datetime.strptime(d, "%Y-%m-%d").date() > today:
            return [f"{name}이 미래 날짜: {d} (오늘 {today})"]
    except ValueError:
        return [f"{name} 형식 오류: {d} (YYYY-MM-DD)"]
    return []

def validate_pick(p, items, today):
    slug = p.get("slug", "")
    tag = f"[{slug or '슬러그 없음'}] "
    errs = []
    it = items.get(slug)
    if it is None:
        errs.append(f"items/ 폴더에 {slug}.json이 없음 (출처·PPL·가격·링크는 아이템 양식에 적는다)")
    else:
        errs += [f"아이템 규칙: {e}" for e in validate(it, today)]
    if not p.get("site_url", "").startswith(SITE_PREFIX):
        errs.append(f"site_url은 {SITE_PREFIX}{{slug}}/ 형식의 아이템 페이지 주소여야 함")
    t = p.get("traffic", {})
    for k in ("metric", "value", "measured_at", "source"):
        if not str(t.get(k, "")).strip():
            errs.append(f"트래픽 근거 빈칸: traffic.{k} (숫자·측정일·어디서 쟀는지)")
    if t.get("measured_at"):
        errs += _date_errs("트래픽 측정일", t["measured_at"], today)
    why = p.get("why_now", "")
    if not why.strip():
        errs.append("why_now 빈칸: 지금 사람들이 찾는 이유 한 줄 (사실만)")
    errs += [f"과장 표현 금지(why_now): '{w}'" for w in HYPE if w in why]
    errs += [f"추측 표현 금지(why_now): '{w}'" for w in SPECULATION if w in why]
    errs += [f"판매·가격 이야기 금지(why_now): '{w}' — 지금 찾는 이유는 방송·검색·등장 사실로" for w in sales_words(why)]
    q = p.get("quote", {})
    if q.get("text", "").strip() and not (q.get("source_url", "").strip() and q.get("timestamp", "").strip()):
        errs.append("셀럽 본인 말(quote)에는 source_url과 timestamp(영상 시각 또는 기사 날짜)가 있어야 함")
    for f in p.get("brand_facts", []):
        if f.get("fact", "").strip() and not f.get("source_url", "").strip():
            errs.append(f"브랜드 사실에 출처 없음: {f['fact']}")
        errs += [f"판매·가격 이야기 금지(brand_facts): '{w}' — 브랜드 역사·만드는 방식·디자이너로" for w in sales_words(f.get("fact", ""))]
    img = p.get("image", {})
    if img.get("source") == "방송 캡처":
        errs.append("방송 캡처 이미지는 쓸 수 없음 (브랜드 공식·직접 촬영만)")
    elif not img.get("url", "").strip():
        errs.append("image.url 빈칸 (브랜드 공식 이미지 주소)")
    return [tag + e for e in errs]

def load_items(items_dir):
    items = {}
    for f in pathlib.Path(items_dir).rglob("*.json"):
        if f.name == "template.json":
            continue
        try:
            it = json.loads(f.read_text(encoding="utf-8"))
            items[it.get("slug", f.stem)] = it
        except json.JSONDecodeError:
            pass
    return items

def check_day(day_file, items_dir, today=None):
    today = today or datetime.now(ZoneInfo("Asia/Seoul")).date()
    try:
        day = json.loads(pathlib.Path(day_file).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"JSON 형식 오류: {e}"]
    picks = day.get("picks", [])
    errs = [] if len(picks) >= MIN_PICKS else [f"하루 후보는 {MIN_PICKS}개 이상 (현재 {len(picks)}개, 권장 3개)"]
    items = load_items(items_dir)
    for p in picks:
        errs += validate_pick(p, items, today)
    return errs

if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    target = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root / "picks")
    files = [target] if target.is_file() else sorted(f for f in target.glob("*.json") if f.name != "template.json")
    bad = 0
    for f in files:
        errs = check_day(f, root / "items")
        bad += bool(errs)
        print(("통과  " if not errs else "차단  ") + f.name + ("" if not errs else "\n      - " + "\n      - ".join(errs)))
    print(f"\n{len(files)}일치 중 통과 {len(files) - bad}, 차단 {bad}")
    sys.exit(1 if bad else 0)

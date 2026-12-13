import copy, json
from datetime import date
from test_celery_kit import BASE
from validate_picks import validate_pick, check_day

TODAY = date(2026, 12, 12)

PICK = {
    "rank": 1, "slug": "sample-bowl",
    "site_url": "https://celeryzip.com/item/sample-bowl/",
    "traffic": {"metric": "사이트 방문", "value": "1,240회", "period": "최근 24시간",
                "measured_at": "2026-12-12", "source": "Cloudflare Web Analytics"},
    "why_now": "12월 11일 나 혼자 산다 방송 다음 날 브랜드명 검색이 늘었다.",
    "quote": {"text": "", "source_url": "", "timestamp": ""},
    "brand_facts": [{"fact": "1990년 서울에서 시작한 공방이다.", "source_url": "https://brand.example/about"}],
    "image": {"url": "https://brand.example/bowl.jpg", "source": "브랜드 공식"},
}

def pick(**kw):
    d = copy.deepcopy(PICK); d.update(kw); return d

def items_with(*slugs):
    return {s: dict(copy.deepcopy(BASE), slug=s) for s in slugs}

def test_valid_pick_passes():
    assert validate_pick(pick(), items_with("sample-bowl"), TODAY) == []

def test_pick_needs_a_matching_item_file():
    errs = validate_pick(pick(), {}, TODAY)
    assert any("items/" in e for e in errs)

def test_item_that_breaks_site_rules_blocks_the_pick():
    items = items_with("sample-bowl"); items["sample-bowl"]["ppl"] = "협찬"
    assert any("협찬" in e for e in validate_pick(pick(), items, TODAY))

def test_traffic_needs_number_date_and_source():
    p = pick(traffic={"metric": "사이트 방문", "value": "", "period": "", "measured_at": "", "source": ""})
    errs = validate_pick(p, items_with("sample-bowl"), TODAY)
    assert any("트래픽" in e and "value" in e for e in errs)
    assert any("measured_at" in e for e in errs) and any("source" in e for e in errs)

def test_traffic_date_in_future_is_blocked():
    p = pick(); p["traffic"]["measured_at"] = "2026-12-13"
    assert any("미래" in e for e in validate_pick(p, items_with("sample-bowl"), TODAY))

def test_why_now_rejects_hype_and_guessing():
    errs = validate_pick(pick(why_now="역대급 반응, 아마 품절될 듯해"), items_with("sample-bowl"), TODAY)
    assert any("과장" in e for e in errs) and any("추측" in e for e in errs)

def test_quote_text_needs_source_and_timestamp():
    p = pick(quote={"text": "이건 10년째 써요", "source_url": "", "timestamp": ""})
    errs = validate_pick(p, items_with("sample-bowl"), TODAY)
    assert any("본인 말" in e for e in errs)

def test_brand_fact_needs_source():
    p = pick(brand_facts=[{"fact": "1990년 시작", "source_url": ""}])
    assert any("브랜드" in e for e in validate_pick(p, items_with("sample-bowl"), TODAY))

def test_broadcast_capture_image_is_blocked():
    p = pick(image={"url": "https://x.example/cap.jpg", "source": "방송 캡처"})
    assert any("방송 캡처" in e for e in validate_pick(p, items_with("sample-bowl"), TODAY))

def test_site_url_must_point_to_item_page():
    p = pick(site_url="https://celeryzip.com/")
    assert any("site_url" in e for e in validate_pick(p, items_with("sample-bowl"), TODAY))

def test_day_needs_at_least_two_picks(tmp_path):
    (tmp_path / "items").mkdir()
    (tmp_path / "items" / "sample-bowl.json").write_text(json.dumps(BASE, ensure_ascii=False), encoding="utf-8")
    day = tmp_path / "2026-12-12.json"
    day.write_text(json.dumps({"date": "2026-12-12", "picks": [PICK]}, ensure_ascii=False), encoding="utf-8")
    errs = check_day(day, tmp_path / "items", TODAY)
    assert any("2개" in e for e in errs)

def test_day_with_two_valid_picks_passes(tmp_path):
    (tmp_path / "items" / "2026-12").mkdir(parents=True)
    for s in ("sample-bowl", "sample-cup"):
        (tmp_path / "items" / "2026-12" / f"{s}.json").write_text(
            json.dumps(dict(BASE, slug=s), ensure_ascii=False), encoding="utf-8")
    second = dict(copy.deepcopy(PICK), rank=2, slug="sample-cup", site_url="https://celeryzip.com/item/sample-cup/")
    day = tmp_path / "2026-12-12.json"
    day.write_text(json.dumps({"date": "2026-12-12", "picks": [PICK, second]}, ensure_ascii=False), encoding="utf-8")
    assert check_day(day, tmp_path / "items", TODAY) == []


def test_why_now_cannot_talk_about_price_or_sales():
    errs = validate_pick(pick(why_now="공식몰이 12월 12일 75,650원에 팔고 있다."), items_with("sample-bowl"), TODAY)
    assert any("판매·가격" in e for e in errs)
    errs = validate_pick(pick(why_now="정가에서 50% 할인된 가격에 팔린다."), items_with("sample-bowl"), TODAY)
    assert any("판매·가격" in e for e in errs)

def test_brand_facts_are_about_the_brand_not_the_shop():
    p = pick(brand_facts=[{"fact": "마켓컬리에서 97,000원에 판매한다.", "source_url": "https://x.example"}])
    assert any("brand_facts" in e for e in validate_pick(p, items_with("sample-bowl"), TODAY))

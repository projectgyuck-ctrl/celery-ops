import copy, json, pathlib, pytest
from celery_kit import validate, build, subid, lead_time_hours, DISCLOSURE, SITE_NOTICE

BASE = {
    "slug": "sample-bowl", "no": 300, "category": "주방·실생활", "celeb": "홍길동",
    "show": "나 혼자 산다", "episode": "700회", "broadcast_date": "2026-12-08",
    "brand": "예시브랜드", "product": "예시 그릇",
    "price": {"list_price": "29,000원", "checked_price": "25,000원", "checked_at": "2026-12-09", "store": "쿠팡"},
    "description": "홍길동이 아침상에 올린 흰색 그릇.",
    "sources": [
        {"outlet": "A일보", "date": "2026-12-09", "title": "기사1", "url": "https://a.example/1"},
        {"outlet": "B뉴스", "date": "2026-12-09", "title": "기사2", "url": "https://b.example/2"}],
    "ppl": "미확인", "image_source": "브랜드 공식",
    "links": [{"label": "쿠팡", "url": "https://link.coupang.com/a/xyz", "affiliate": True}],
}
def item(**kw):
    d = copy.deepcopy(BASE); d.update(kw); return d

def test_valid_item_has_no_errors():
    assert validate(item()) == []

def test_requires_two_sources():
    errs = validate(item(sources=BASE["sources"][:1]))
    assert any("출처" in e for e in errs)

@pytest.mark.parametrize("word", ["최저가", "역대급", "핫딜", "특가", "강추", "대박", "찐템", "꿀템"])
def test_blocks_hype_words(word):
    assert any("과장" in e for e in validate(item(description=f"{word} 그릇.")))

@pytest.mark.parametrize("phrase", ["좋아하는 것 같아요", "아마 매일 쓸", "이유였을 거예요", "추정"])
def test_blocks_speculation(phrase):
    assert any("추측" in e for e in validate(item(description=phrase)))

def test_ppl_status_required():
    assert any("PPL" in e for e in validate(item(ppl="")))
    assert any("PPL" in e for e in validate(item(ppl="모름")))

def test_blocks_broadcast_capture_image():
    assert any("방송 캡처" in e for e in validate(item(image_source="방송 캡처")))

def test_checked_price_needs_date():
    p = dict(BASE["price"]); p["checked_at"] = ""
    assert any("확인일" in e for e in validate(item(price=p)))

def test_posts_have_no_disclosure_line_because_they_carry_no_purchase_link():
    out = build(item())
    assert DISCLOSURE not in out["blog"] and DISCLOSURE not in out["threads"]
    assert "link.coupang.com" not in out["blog"] and "link.coupang.com" not in out["threads"]

def test_no_disclosure_without_affiliate_links():
    out = build(item(links=[{"label": "공식몰", "url": "https://brand.example", "affiliate": False}]))
    assert DISCLOSURE not in out["blog"]

def test_site_entry_matches_site_format():
    s = build(item())["site"]
    assert s["header"] == "No. 300 · 주방·실생활 · 홍길동 리빙템 기록"
    assert s["brand_line"] == "예시브랜드 · 나 혼자 산다 700회"
    assert s["price_line"] == "정가 29,000원 · 확인가 25,000원 (쿠팡, 2026-12-09 확인가 기준)"  # 사이트는 그대로
    assert s["notice"] == SITE_NOTICE
    assert s["sources"][0] == "A일보(2026.12.9) — 기사1"
    assert s["ppl_line"] == "PPL(협찬) 여부: 확인 중"

def test_ppl_line_variants():
    assert build(item(ppl="비협찬"))["site"]["ppl_line"] == "PPL(협찬) 여부: 협찬 아님 (확인됨)"

def test_sponsored_items_are_blocked():
    assert any("싣지 않음" in e for e in validate(item(ppl="협찬")))

def test_subid_per_channel():
    assert subid("blog", "sample-bowl") == "blog_sample-bowl"
    out = build(item())
    assert "blog_sample-bowl" in out["blog"] and "threads_sample-bowl" in out["threads"]
    assert out["site"]["links"][0]["subid"] == "site_sample-bowl"

def test_threads_within_500_chars():
    assert len(build(item())["threads"]) <= 500

def test_build_refuses_invalid_item():
    with pytest.raises(ValueError):
        build(item(sources=[]))

def test_draft_mode_stamps_blocking_reasons():
    out = build(item(sources=BASE["sources"][:1]), draft=True)
    assert out["blog"].startswith("[게시 불가 · 초안]")

def test_lead_time_hours():
    assert lead_time_hours("2026-12-11 23:10", "2026-12-12 08:40") == 9.5

def test_quoting_hype_in_a_source_title_is_allowed():
    srcs = [dict(BASE["sources"][0], title="내돈내산 찐템"), BASE["sources"][1]]
    assert validate(item(sources=srcs)) == []

def test_search_index_entry_matches_site_index_format():
    e = build(item(brand_ko="예시"))["index_entry"]
    assert e == {"u": "/item/sample-bowl/", "n": "예시 그릇", "b": "예시브랜드", "s": "예시브랜드 (예시)",
                 "c": "홍길동", "k": "주방·실생활", "p": "25,000원", "i": "/products/sample-bowl.jpg"}

from datetime import date
def test_future_checked_date_is_blocked():
    errs = validate(item(), today=date(2026, 12, 8))
    assert any("가격 확인일이 미래 날짜" in e for e in errs)

def test_dates_on_or_before_today_pass():
    assert validate(item(), today=date(2026, 12, 12)) == []

def test_bad_date_format_is_reported():
    assert any("형식 오류" in e for e in validate(item(broadcast_date="12/11"), today=date(2026, 12, 12)))

def test_default_today_uses_korean_date(monkeypatch):
    import celery_kit
    class FakeDT(celery_kit.datetime):
        @classmethod
        def now(cls, tz=None):
            return celery_kit.datetime(2026, 12, 11, 21, 45, tzinfo=celery_kit.ZoneInfo("UTC")).astimezone(tz)
    monkeypatch.setattr(celery_kit, "datetime", FakeDT)
    p = dict(BASE["price"]); p["checked_at"] = "2026-12-12"
    assert not any("미래" in e for e in celery_kit.validate(item(price=p)))  # UTC 12/11 21:45 = KST 12/12 06:45


def test_posts_carry_no_price_or_sales_words():
    from celery_kit import sales_words
    out = build(item())
    for text in (out["blog"], out["threads"]):
        assert "25,000원" not in text and "29,000원" not in text
        assert sales_words(text) == []

def test_sales_words_catch_prices_and_discount_talk():
    from celery_kit import sales_words
    assert sales_words("공식몰이 75,650원에 팔고 있다") == ["가격 숫자"]
    assert "할인" in sales_words("50% 할인 중")
    assert sales_words("1919년 독일 울름에서 시작했다") == []

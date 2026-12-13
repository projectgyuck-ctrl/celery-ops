import json, pathlib
from validate_brands import validate_brand

ROOT = pathlib.Path(__file__).parent.parent
OK = json.loads((ROOT / "brands" / "beurer.json").read_text(encoding="utf-8"))

def test_beurer_sample_passes():
    assert validate_brand(OK) == []

def test_missing_feeling_blocked():
    assert any("feeling" in e for e in validate_brand(dict(OK, feeling="")))

def test_price_talk_in_story_blocked():
    errs = validate_brand(dict(OK, story=OK["story"] + " 지금 쿠팡에서 75,650원이다."))
    assert any("판매·가격" in e for e in errs)

def test_speculation_in_story_blocked():
    errs = validate_brand(dict(OK, story="창업자는 아마 추위를 싫어했을 것이다."))
    assert any("추측" in e for e in errs)

def test_source_needs_url():
    assert any("url" in e for e in validate_brand(dict(OK, sources=[{"label": "연혁", "url": ""}])))

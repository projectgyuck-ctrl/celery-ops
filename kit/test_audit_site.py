import json
from audit_site import audit_item_html, audit_repo

PAGE = """<html><body><h1>x</h1><p>등장 출처</p><p>여성조선 '기사' 2024.9.3 · 쿠팡 공식수입원 2026.12.6</p>
<p>같은 자리, 지금 살 수 있는 기록</p></body></html>"""
PAGE2 = """<html><body><p>등장 출처</p><p>나 혼자 산다 642회 · 아시아경제(2026.4.13) · 오늘의집 2026.12.1</p><p>PPL(협찬) 여부: 협찬 아님 (확인됨)</p>
<p>같은 자리</p></body></html>"""

def test_store_listings_do_not_count_as_sources():
    r = audit_item_html(PAGE)
    assert r["appearance_sources"] == ["여성조선 '기사' 2024.9.3"]
    assert r["has_ppl_label"] is False
    assert r["needs"] == ["출처 1개 더", "PPL 표기"]

def test_item_meeting_rules_needs_nothing():
    r = audit_item_html(PAGE2)
    assert len(r["appearance_sources"]) == 2 and r["has_ppl_label"] and r["needs"] == []

def test_audit_repo_reads_index(tmp_path):
    (tmp_path / "item" / "a").mkdir(parents=True)
    (tmp_path / "item" / "a" / "index.html").write_text(PAGE, encoding="utf-8")
    (tmp_path / "search-index.json").write_text(json.dumps({"items": [{"u": "/item/a/", "n": "스푼", "c": "최화정"}]}), encoding="utf-8")
    rows = audit_repo(tmp_path)
    assert rows[0]["slug"] == "a" and rows[0]["celeb"] == "최화정" and rows[0]["needs"] == "출처 1개 더 / PPL 표기"

def test_stops_at_same_category_block():
    page = "<body><p>등장 출처</p><p>MBC 나 혼자 산다 618회 · LG전자 뉴스룸</p><p>같은 카테고리</p><p>No. 001 · 다른 제품 · 출처 · 여성조선</p></body>"
    assert audit_item_html(page)["appearance_sources"] == ["MBC 나 혼자 산다 618회", "LG전자 뉴스룸"]

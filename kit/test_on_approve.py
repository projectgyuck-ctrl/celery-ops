import json
from test_celery_kit import BASE
from on_approve import pending_approvals, run

def setup(tmp_path, verdict="승인 — 출처 확인 완료", with_out=False):
    (tmp_path / "items" / "2026-12").mkdir(parents=True); (tmp_path / "reviews").mkdir()
    (tmp_path / "items" / "2026-12" / "sample-bowl.json").write_text(json.dumps(BASE, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "reviews" / "sample-bowl.md").write_text(verdict + "\n\n메모", encoding="utf-8")
    if with_out: (tmp_path / "out" / "sample-bowl").mkdir(parents=True)
    return tmp_path

def test_approved_review_without_output_is_pending(tmp_path):
    assert pending_approvals(setup(tmp_path)) == ["sample-bowl"]

def test_non_approved_reviews_are_ignored(tmp_path):
    assert pending_approvals(setup(tmp_path, verdict="보완 — 출처 1개 더")) == []

def test_already_built_items_are_skipped(tmp_path):
    assert pending_approvals(setup(tmp_path, with_out=True)) == []

def test_run_builds_outputs_for_pending(tmp_path):
    root = setup(tmp_path)
    assert run(root) == ["sample-bowl"]
    for f in ["site_entry.json", "search_index_entry.json", "blog.md", "threads.txt"]:
        assert (root / "out" / "sample-bowl" / f).exists()

def test_approved_review_with_missing_item_is_reported(tmp_path):
    root = setup(tmp_path); (root / "reviews" / "ghost.md").write_text("승인", encoding="utf-8")
    assert "ghost" not in run(root)

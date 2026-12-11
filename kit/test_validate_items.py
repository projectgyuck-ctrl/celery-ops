import json
from test_celery_kit import BASE
from validate_items import check_folder

def test_reports_each_failing_file(tmp_path):
    good = dict(BASE); bad = dict(BASE, slug="bad", sources=[])
    (tmp_path / "2026-12").mkdir()
    (tmp_path / "2026-12" / "good.json").write_text(json.dumps(good, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "2026-12" / "bad.json").write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
    res = check_folder(tmp_path)
    assert res["2026-12/good.json"] == [] and any("출처" in e for e in res["2026-12/bad.json"])

def test_broken_json_is_reported_not_crashed(tmp_path):
    (tmp_path / "x.json").write_text("{ not json", encoding="utf-8")
    assert any("JSON" in e for e in check_folder(tmp_path)["x.json"])

def test_template_and_readme_files_are_skipped(tmp_path):
    (tmp_path / "template.json").write_text("{}", encoding="utf-8")
    assert check_folder(tmp_path) == {}

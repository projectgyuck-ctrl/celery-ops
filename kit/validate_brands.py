"""brands/*.json 검사. 사용: python kit/validate_brands.py brands/*.json"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from celery_kit import sales_words, HYPE, SPECULATION

REQUIRED = ["slug", "name", "name_ko", "feeling", "story", "records", "sources"]

def validate_brand(b):
    errs = [f"필수 항목 없음: {k}" for k in REQUIRED if not b.get(k)]
    for k in ("feeling", "story"):
        t = b.get(k, "")
        if w := sales_words(t):
            errs.append(f"판매·가격 이야기 금지({k}): {', '.join(w)}")
        if w := [h for h in HYPE if h in t]:
            errs.append(f"과장 표현({k}): {', '.join(w)}")
        if w := [s for s in SPECULATION if s in t]:
            errs.append(f"추측 표현({k}): {', '.join(w)} — 이야기는 출처 있는 사실로")
    for i, s in enumerate(b.get("sources", [])):
        if not str(s.get("url", "")).startswith("http"):
            errs.append(f"출처 {i + 1}: url 없음")
    return errs

def main(paths):
    bad = 0
    for p in paths:
        errs = validate_brand(json.loads(pathlib.Path(p).read_text(encoding="utf-8")))
        print(("차단  " if errs else "통과  ") + pathlib.Path(p).name)
        for e in errs:
            print("      - " + e)
        bad += bool(errs)
    print(f"\n{len(paths)}개 중 통과 {len(paths) - bad}, 차단 {bad}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

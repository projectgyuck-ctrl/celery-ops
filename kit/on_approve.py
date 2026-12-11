"""reviews/{slug}.md 첫 줄이 '승인'이고 아직 out/{slug}/ 가 없으면, 키트로 게시용 결과를 만든다.
GitHub Actions(on-approve.yml)가 reviews/ 가 바뀔 때마다 실행한다. 만든 slug 목록을 한 줄씩 출력."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from celery_kit import build

def _item_path(root, slug):
    hits = sorted((root / "items").rglob(f"{slug}.json"))
    return hits[0] if hits else None

def pending_approvals(root):
    root = pathlib.Path(root); out = []
    for r in sorted((root / "reviews").glob("*.md")):
        if r.name == "README.md":
            continue
        first = r.read_text(encoding="utf-8").strip().splitlines()[:1]
        if first and first[0].startswith("승인") and not (root / "out" / r.stem).exists() and _item_path(root, r.stem):
            out.append(r.stem)
    return out

def run(root):
    root = pathlib.Path(root); done = []
    for slug in pending_approvals(root):
        o = build(json.loads(_item_path(root, slug).read_text(encoding="utf-8")))
        d = root / "out" / slug; d.mkdir(parents=True)
        (d / "site_entry.json").write_text(json.dumps(o["site"], ensure_ascii=False, indent=2), encoding="utf-8")
        (d / "search_index_entry.json").write_text(json.dumps(o["index_entry"], ensure_ascii=False, indent=2), encoding="utf-8")
        (d / "blog.md").write_text(o["blog"], encoding="utf-8"); (d / "threads.txt").write_text(o["threads"], encoding="utf-8")
        done.append(slug)
    return done

if __name__ == "__main__":
    for s in run(sys.argv[1] if len(sys.argv) > 1 else "."):
        print(s)

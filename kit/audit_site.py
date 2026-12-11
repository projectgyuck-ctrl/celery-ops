"""사이트 저장소(projectgyuck)의 아이템 페이지가 수록 규칙(출처 2개 이상, PPL 표기)을 지키는지 점검한다.
사용법: python audit_site.py /path/to/projectgyuck out.csv"""
import csv, json, re, sys, pathlib

STORE = re.compile(r"쿠팡|오늘의집|공식몰|공식수입원|판매처|스토어|29CM|무신사|컬리|SSG|롯데온|11번가|G마켓|네이버쇼핑|아마존|라쿠텐")
STOPS = ["같은 자리", "같은 결", "다른 아이템", "같은 카테고리"]

def _text(html):
    body = html[html.find("<body"):] if "<body" in html else html
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()

def audit_item_html(html):
    txt = _text(html); i = txt.find("등장 출처")
    seg = txt[i + len("등장 출처"):] if i >= 0 else ""
    for s in STOPS:
        j = seg.find(s); seg = seg[:j] if j > 0 else seg
    seg = seg.split("PPL")[0]
    parts = [p.strip() for p in seg.split(" · ") if p.strip()]
    appear = [p for p in parts if not STORE.search(p)]
    has_ppl = "PPL(협찬) 여부" in txt
    needs = ([f"출처 {2 - len(appear)}개 더"] if len(appear) < 2 else []) + ([] if has_ppl else ["PPL 표기"])
    return {"appearance_sources": appear, "has_ppl_label": has_ppl, "needs": needs}

def audit_repo(root):
    root = pathlib.Path(root); rows = []
    for it in json.loads((root / "search-index.json").read_text(encoding="utf-8"))["items"]:
        slug = it["u"].strip("/").split("/")[-1]
        r = audit_item_html((root / "item" / slug / "index.html").read_text(encoding="utf-8"))
        rows.append({"slug": slug, "celeb": it.get("c", ""), "product": it.get("n", ""),
                     "source_count": len(r["appearance_sources"]), "sources": " | ".join(r["appearance_sources"]),
                     "needs": " / ".join(r["needs"])})
    return rows

if __name__ == "__main__":
    rows = audit_repo(sys.argv[1])
    with open(sys.argv[2], "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)}개 점검 · 출처 부족 {sum(r['source_count'] < 2 for r in rows)}개 · PPL 표기 없음 {sum('PPL' in r['needs'] for r in rows)}개")

"""셀러리 화제템 키트: 사실 확인 양식(JSON) 하나로 사이트 항목·블로그 글·스레드 글을 만든다.
규칙을 어기면 게시용 결과를 만들지 않는다.  사용법: python celery_kit.py item.json [--draft] [--out DIR]"""
import json, sys, pathlib, argparse, re
from datetime import datetime, date
from zoneinfo import ZoneInfo

DISCLOSURE = "[제휴 링크 포함] 이 글의 링크로 구매하면 셀러리가 수수료를 받을 수 있어요."
SITE_NOTICE = "가격·재고는 항목별 확인 시점 기준 · 쿠폰·옵션·배송비에 따라 달라질 수 있습니다."  # 사이트 전용. 블로그·SNS 글에는 쓰지 않는다
# 게시물(블로그·스레드·인스타·카드)과 사이트 화면에 쓰면 안 되는 판매 문구
SALES = ["할인", "특가", "세일", "쿠폰", "행사가", "최저", "판매가", "확인가", "정가"]
PRICE_RE = re.compile(r"\d[\d,]*\s*(원|만\s*원)")

def sales_words(text):
    found = [w for w in SALES if w in text]
    if PRICE_RE.search(text):
        found.append("가격 숫자")
    return found
HYPE = ["최저가", "역대급", "핫딜", "특가", "강추", "대박", "무조건", "미친 가격", "찐템", "꿀템", "인생템"]
SPECULATION = ["것 같", "아마", "였을 거", "일 거", "추정", "듯해", "듯한"]
PPL_LINE = {"협찬": "방송 협찬 제품", "비협찬": "협찬 아님 (확인됨)", "미확인": "확인 중"}
REQUIRED = ["slug", "no", "category", "celeb", "show", "broadcast_date", "brand", "product", "description"]

def subid(channel, slug):
    return f"{channel}_{slug}"

def _texts(it):
    return [it.get("description", ""), it.get("product", "")] + [l.get("label", "") for l in it.get("links", [])]

def _future_dates(it, today):
    found = [("방송일", it.get("broadcast_date", "")), ("가격 확인일", it.get("price", {}).get("checked_at", ""))]
    found += [(f"출처 날짜({s.get('outlet', '')})", s.get("date", "")) for s in it.get("sources", [])]
    errs = []
    for name, d in found:
        try:
            if d and datetime.strptime(d, "%Y-%m-%d").date() > today:
                errs.append(f"{name}이 미래 날짜: {d} (오늘 {today})")
        except ValueError:
            errs.append(f"{name} 형식 오류: {d} (YYYY-MM-DD)")
    return errs

def validate(it, today=None):
    errs = [f"필수 항목 없음: {k}" for k in REQUIRED if not str(it.get(k, "")).strip()]
    errs += _future_dates(it, today or datetime.now(ZoneInfo("Asia/Seoul")).date())  # 한국 날짜 기준
    if len(it.get("sources", [])) < 2:
        errs.append(f"출처 2개 이상 필요 (현재 {len(it.get('sources', []))}개)")
    if it.get("ppl") not in PPL_LINE:
        errs.append("PPL(협찬) 여부를 협찬/비협찬/미확인 중 하나로 적어야 함")
    elif it.get("ppl") == "협찬":
        errs.append("PPL(협찬) 제품은 싣지 않음 (유료광고·협찬·모델/앰배서더·홈쇼핑·화보 제외 규칙)")
    if it.get("image_source") == "방송 캡처":
        errs.append("방송 캡처 이미지는 쓸 수 없음 (브랜드 공식·직접 촬영만)")
    p = it.get("price", {})
    if p.get("checked_price") and not p.get("checked_at"):
        errs.append("확인가에는 확인일이 있어야 함")
    for t in _texts(it):
        errs += [f"과장 표현 금지: '{w}'" for w in HYPE if w in t]
        errs += [f"추측 표현 금지(팩트만): '{w}'" for w in SPECULATION if w in t]
    return errs

def _dot(d):  # 2026-12-12 -> 2026.12.12
    y, m, dd = d.split("-"); return f"{y}.{int(m)}.{int(dd)}"

def _price_line(p):
    s = f"정가 {p['list_price']}" if p.get("list_price") else ""
    if p.get("checked_price"):
        s += f" · 확인가 {p['checked_price']} ({p.get('store', '')}, {p['checked_at']} 확인가 기준)"
    if p.get("status"):
        s += f" {p['status']}"
    return s.strip(" ·")

def build(it, draft=False):
    errs = validate(it)
    if errs and not draft:
        raise ValueError("; ".join(errs))
    affiliate = any(l.get("affiliate") for l in it.get("links", []))
    ep = f" {it['episode']}" if it.get("episode") else ""
    srcs = [f"{s['outlet']}({_dot(s['date'])}) — {s['title']}" for s in it.get("sources", [])]
    ppl = f"PPL(협찬) 여부: {PPL_LINE.get(it.get('ppl'), '확인 필요')}"
    def links(ch):
        return [dict(l, subid=subid(ch, it["slug"])) for l in it.get("links", [])]
    site = {"slug": it["slug"], "url": f"/item/{it['slug']}/",
            "header": f"No. {it['no']} · {it['category']} · {it['celeb']} 리빙템 기록",
            "brand_line": f"{it['brand']} · {it['show']}{ep}", "product": it["product"],
            "description": it["description"], "ppl_line": ppl,
            "source_label": "등장 출처", "sources": srcs,
            # 사이트는 지금 형식 그대로 둔다 (2026-12-13 운영자 결정). 가격을 빼는 건 블로그·SNS 글에만.
            "price_line": _price_line(it.get("price", {})), "notice": SITE_NOTICE,
            "links": links("site")}
    title = f"{it['celeb']}의 {it['product']} | {it['brand']} 기록"
    blog = ([DISCLOSURE, ""] if affiliate else []) + [
        f"# {title}", "", "## 나온 장면", it["description"], f"({it['show']}{ep}, {_dot(it['broadcast_date'])})", "",
        "## 기록 카드", f"- 브랜드: {it['brand']}", f"- 제품명: {it['product']}", f"- {ppl}", "",
        "## 출처", *[f"- {s} {src['url']}" for s, src in zip(srcs, it.get("sources", []))], "",
        f"셀러리 기록 전체: /item/{it['slug']}/?src={subid('blog', it['slug'])}"]
    threads = ([DISCLOSURE] if affiliate else []) + [
        f"{it['celeb']}의 {it['product']} ({it['brand']}).", it["description"],
        f"출처: {srcs[0] if srcs else '확인 필요'}",
        f"기록: /item/{it['slug']}/?src={subid('threads', it['slug'])}"]
    p = it.get("price", {})
    index_entry = {"u": f"/item/{it['slug']}/", "n": it["product"], "b": it["brand"],
                   "s": f"{it['brand']} ({it['brand_ko']})" if it.get("brand_ko") else it["brand"],
                   "c": it["celeb"], "k": it["category"], "p": p.get("checked_price") or p.get("list_price", ""),
                   "i": f"/products/{it['slug']}.jpg"}
    out = {"site": site, "index_entry": index_entry, "blog": "\n".join(blog), "threads": "\n".join(threads)}
    if errs:
        stamp = "[게시 불가 · 초안] " + " / ".join(errs)
        out["blog"] = stamp + "\n\n" + out["blog"]; out["threads"] = stamp + "\n\n" + out["threads"]; site["blocked"] = errs
    return out

def lead_time_hours(aired, published):
    f = "%Y-%m-%d %H:%M"
    return round((datetime.strptime(published, f) - datetime.strptime(aired, f)).total_seconds() / 3600, 1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("item"); ap.add_argument("--draft", action="store_true"); ap.add_argument("--out", default=".")
    a = ap.parse_args(); it = json.loads(pathlib.Path(a.item).read_text(encoding="utf-8"))
    errs = validate(it)
    if errs and not a.draft:
        print("게시 불가:\n- " + "\n- ".join(errs)); sys.exit(1)
    o = build(it, draft=a.draft); d = pathlib.Path(a.out) / it["slug"]; d.mkdir(parents=True, exist_ok=True)
    (d / "site_entry.json").write_text(json.dumps(o["site"], ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "search_index_entry.json").write_text(json.dumps(o["index_entry"], ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "blog.md").write_text(o["blog"], encoding="utf-8"); (d / "threads.txt").write_text(o["threads"], encoding="utf-8")
    print(("초안(게시 불가) " if errs else "게시 가능 ") + str(d))

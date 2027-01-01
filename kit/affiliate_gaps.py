#!/usr/bin/env python3
"""매주 월요일 '방문 많은데 구매 링크 없는 아이템 10개' 목록 생성 (T-20261230-04).

- 입력: Cloudflare Web Analytics 최근 7일 페이지별 PV(봇 제외) + 사이트 데이터(420선·제휴 맵)
- 출력: log/affiliate_gaps/{YYYY-MM-DD}.md
- 쿠팡 파트너스 Open API 호출 0회. 판매처 후보는 검색 결과 링크만 만든다.

Cloudflare 데이터 얻는 방법(둘 중 하나):
  1) CF_TOKEN 환경변수 + /workspace/work/seo/cf_rum.json ({"account": "...", "site_tag": "..."})
     → GraphQL rumPageloadEventsAdaptiveGroups 를 직접 조회(토큰 권한: Account Analytics Read)
  2) --top-json FILE : [{"path": "/item/..", "pv": 12}, ...] 또는 {"path": pv} JSON

사용:
  python3 kit/affiliate_gaps.py --date 2027-01-04
  python3 kit/affiliate_gaps.py --date 2027-01-04 --top-json /tmp/cf_top.json
"""
import argparse
import datetime as dt
import json
import re
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SITE_INDEX = Path("/workspace/mini-apps/celeb-picks/index.html")
CF_RUM_CONFIG = Path("/workspace/work/seo/cf_rum.json")
DOMAIN = "https://celeryzip.com"
KST = dt.timezone(dt.timedelta(hours=9))


def grab(s, marker):
    """`const NAME = [...]` / `{...}` JSON 리터럴을 괄호 매칭으로 읽는다."""
    i = s.index(marker)
    k = i + len(marker)
    while s[k] in " \n":
        k += 1
    oc = s[k]
    cc = "]" if oc == "[" else "}"
    depth = 0
    strch = None
    esc = False
    for p in range(k, len(s)):
        c = s[p]
        if strch:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == strch:
                strch = None
        else:
            if c in "\"'`":
                strch = c
            elif c == oc:
                depth += 1
            elif c == cc:
                depth -= 1
                if depth == 0:
                    return json.loads(s[k:p + 1])
    raise ValueError("unterminated literal: " + marker)


def load_site(index_path: Path):
    src = index_path.read_text(encoding="utf-8")
    items = grab(src, "const ITEMS =")
    maps = {
        "coupang": grab(src, "const COUPANG_LINKS ="),
        "ohouse": grab(src, "const OHOUSE_LINKS ="),
        "naver": grab(src, "const NAVER_LINKS ="),
    }
    try:
        maps["ohouse_dupe"] = grab(src, "const OHOUSE_DUPE_LINKS =")
    except Exception:
        maps["ohouse_dupe"] = {}
    return items, maps


def cf_query_top_paths(days: int, end_date: str):
    """Cloudflare Web Analytics GraphQL — 최근 days일 경로별 PV(count)·방문(visits)."""
    import os
    import requests

    token = os.environ.get("CF_TOKEN")
    if not token:
        raise SystemExit("CF_TOKEN 환경변수가 없습니다. --top-json 을 넘기거나 임시 토큰을 CF_TOKEN으로 넣으세요.")
    cfg = {}
    if CF_RUM_CONFIG.is_file():
        cfg = json.loads(CF_RUM_CONFIG.read_text(encoding="utf-8"))
    account = cfg.get("account") or "c10cfbc5ae7b5eeb50d50347d4c9010b"
    site_tag = cfg.get("site_tag")
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}

    if not site_tag:
        r = requests.get(
            f"https://api.cloudflare.com/client/v4/accounts/{account}/rum/site_info/list",
            headers={"Authorization": "Bearer " + token}, timeout=60,
        )
        j = r.json()
        if not j.get("success"):
            raise SystemExit(f"RUM site_info/list 실패 {r.status_code}: {str(j)[:300]}")
        for s in j.get("result", []):
            if "celeryzip.com" in str(s.get("rules", "")) + str(s.get("host", "")) or s.get("site_tag"):
                cand = s
                # rules 에 celeryzip.com 이 있는 사이트를 우선 선택
                if "celeryzip.com" in json.dumps(s, ensure_ascii=False):
                    site_tag = s.get("site_tag")
                    break
        if not site_tag:
            raise SystemExit("site_tag 를 찾지 못했습니다: " + str(j)[:300])
        CF_RUM_CONFIG.parent.mkdir(parents=True, exist_ok=True)
        cfg.update({"account": account, "site_tag": site_tag})
        CF_RUM_CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    end = dt.date.fromisoformat(end_date)
    start = end - dt.timedelta(days=days - 1)
    query = (
        "query TopPaths($accountTag: String!, $siteTag: String!, $start: Date!, $end: Date!) {"
        " viewer { accounts(filter: { accountTag: $accountTag }) {"
        " topPaths: rumPageloadEventsAdaptiveGroups("
        " filter: { siteTag: $siteTag, bot: 0, date_geq: $start, date_leq: $end }"
        " limit: 1000 orderBy: [count_DESC]) {"
        " count sum { visits } avg { sampleInterval } dimensions { requestPath }"
        " } } } }"
    )
    variables = {
        "accountTag": account, "siteTag": site_tag,
        "start": start.isoformat(), "end": end.isoformat(),
    }
    r = requests.post("https://api.cloudflare.com/client/v4/graphql", headers=headers,
                      data=json.dumps({"query": query, "variables": variables}), timeout=90)
    j = r.json()
    if j.get("errors"):
        raise SystemExit("GraphQL 오류: " + json.dumps(j["errors"], ensure_ascii=False)[:400])
    rows = j["data"]["viewer"]["accounts"][0]["topPaths"]
    top = []
    meta = {"sampleIntervals": set(), "visits": 0}
    for row in rows:
        path = row["dimensions"]["requestPath"]
        top.append({"path": path, "pv": int(row["count"]), "visits": int(row.get("sum", {}).get("visits", 0))})
        si = row.get("avg", {}).get("sampleInterval")
        if si is not None:
            meta["sampleIntervals"].add(si)
    return top, {
        "source": "Cloudflare Web Analytics GraphQL rumPageloadEventsAdaptiveGroups",
        "start": start.isoformat(), "end": end.isoformat(),
        "sample_interval": sorted(meta["sampleIntervals"]),
    }


def load_top_json(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    top = []
    if isinstance(data, dict) and "result" in data:  # raw-ish
        data = data["result"]
    if isinstance(data, dict):
        for p, v in data.items():
            top.append({"path": p, "pv": int(v)})
    elif isinstance(data, list):
        for row in data:
            if isinstance(row, dict):
                p = row.get("path") or row.get("requestPath") or row.get("dimensions", {}).get("requestPath")
                pv = row.get("pv", row.get("count", 0))
                top.append({"path": p, "pv": int(pv)})
            elif isinstance(row, (list, tuple)) and len(row) >= 2:
                top.append({"path": row[0], "pv": int(row[1])})
    return top, {"source": str(path)}


def brand_short(brand):
    return re.sub(r"\s*\(.*?\)\s*", "", str(brand or "")).strip() or str(brand or "")


MEDIA_HINTS = (
    "chosun", "elle", "bazaar", "vogue", "allure", "cosmo", "womansense", "newsen", "insight",
    "mt.co.kr", "joongang", "donga", "hani", "seoul", "hankyung", "sports", "osen", "tvreport",
    "xports", "dispatch", "wkorea", "gq.", "esquire", "marieclaire", "woman", "sisa", "weekly",
    "news1", "yna", "segye", "edaily", "etnews", "newsis", "fnnews", "mk.co.kr", "herald", "asiae",
    "youtube.com", "youtu.be", "topstarnews", "newsen.com", "tistory", "blog.naver",
)


def official_link(it):
    """브랜드·판매처 공식 페이지 후보. 언론·매거진 기사·유튜브는 공식몰로 쓰지 않는다."""
    for key in ("source2Url", "sourceUrl"):
        u = str(it.get(key) or "")
        if not u.startswith("http"):
            continue
        host = urllib.parse.urlparse(u).netloc.lower()
        if any(h in host for h in MEDIA_HINTS) or "articleView" in u:
            continue
        return u
    return None


def search_links(it):
    brand = brand_short(it["brand"])
    q = f"{brand} {it['name']}"
    return {
        "naver": "https://search.naver.com/search.naver?query=" + urllib.parse.quote(q),
        "coupang": "https://www.coupang.com/np/search?q=" + urllib.parse.quote(q),
        "ohouse": "https://ohou.se/search?query=" + urllib.parse.quote(q),
    }


def build_report(date_str, days, top, meta, items, maps, limit=10):
    by_id = {it["id"]: it for it in items}
    linked = set(maps["coupang"]) | set(maps["ohouse"]) | set(maps["naver"]) | set(maps["ohouse_dupe"])
    gaps = [it for it in items if it["id"] not in linked]

    item_hits = {}
    for row in top:
        path = row.get("path") or ""
        m = re.match(r"^/item/([^/?#]+)/?$", path)
        if not m:
            continue
        iid = m.group(1)
        if iid in by_id and iid not in linked:
            item_hits[iid] = item_hits.get(iid, 0) + row.get("pv", 0)

    ranked = sorted(item_hits.items(), key=lambda kv: (-kv[1], by_id[kv[0]]["celeb"], kv[0]))[:limit]

    end = dt.date.fromisoformat(date_str)
    start = end - dt.timedelta(days=days - 1)
    lines = []
    lines.append(f"# 제휴 링크 없는 방문 상위 아이템 · {date_str}")
    lines.append("")
    lines.append(f"- 기준: Cloudflare Web Analytics 최근 {days}일({start.isoformat()} ~ {end.isoformat()}) 페이지 조회수(PV·봇 제외)")
    lines.append(f"- 사이트 420선 중 쿠팡·오늘의집·네이버 제휴 링크가 없는 아이템 **{len(gaps)}종** · 이 중 최근 {days}일 방문이 잡힌 아이템 **{len(item_hits)}종** · 상위 {len(ranked)}개 표시")
    lines.append(f"- 데이터 출처: {meta.get('source')}" + (f" · sampleInterval {meta.get('sample_interval')}" if meta.get("sample_interval") else ""))
    lines.append("- 쿠팡 파트너스 Open API 호출 0회 — 아래 판매처 후보는 검색 결과 주소이며, 운영자가 쿠팡·오늘의집·브랜드커넥트에서 직접 발급한 링크로 연결한다.")
    lines.append("")
    lines.append("| 순위 | 아이템 페이지 | 셀럽 | 브랜드 | 제품명 | 7일 PV | 판매처 후보(공식몰/쿠팡/오늘의집 검색) |")
    lines.append("|---|---|---|---|---|---|---|")
    for n, (iid, pv) in enumerate(ranked, 1):
        it = by_id[iid]
        url = f"{DOMAIN}/item/{iid}/"
        off = official_link(it)
        s = search_links(it)
        parts = [f"[공식몰 검색]({s['naver']})"]
        if off:
            parts.append(f"[공식 페이지]({off})")
        parts.append(f"[쿠팡 검색]({s['coupang']})")
        parts.append(f"[오늘의집 검색]({s['ohouse']})")
        cand = " · ".join(parts)
        name = str(it["name"]).replace("|", "\\|")
        brand = brand_short(it["brand"]).replace("|", "\\|")
        lines.append(
            f"| {n} | [/item/{iid}/]({url}) | {it['celeb']} | {brand} | {name} | {pv} | {cand} |"
        )
    if not ranked:
        lines.append("| - | 최근 7일 방문이 잡힌 제휴 미연동 아이템이 없습니다 | - | - | - | - | - |")
    lines.append("")
    lines.append("## 참고")
    lines.append("- 다음 주 월요일 아침에 같은 파일이 날짜만 바뀌어 새로 생성됩니다.")
    lines.append("- 아이템 페이지에 방문이 몰리는데 제휴 링크가 없으면 구매로 이어질 길이 끊긴 곳이므로, 위 순서대로 운영자가 링크를 찾아 연결합니다.")
    lines.append("")
    return "\n".join(lines), len(gaps), len(item_hits), len(ranked)


def main():
    ap = argparse.ArgumentParser(description="방문 많은데 구매 링크 없는 아이템 10개 (주간)")
    ap.add_argument("--date", default=dt.datetime.now(KST).strftime("%Y-%m-%d"))
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--top-json", default=None)
    ap.add_argument("--site-index", default=str(SITE_INDEX))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    items, maps = load_site(Path(args.site_index))
    if args.top_json:
        top, meta = load_top_json(Path(args.top_json))
    else:
        top, meta = cf_query_top_paths(args.days, args.date)

    md, n_gaps, n_hits, n_rows = build_report(args.date, args.days, top, meta, items, maps)
    out = Path(args.out) if args.out else REPO / "log" / "affiliate_gaps" / f"{args.date}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print(f"wrote {out} · 제휴 미연동 {n_gaps}종 · 7일 방문 {n_hits}종 · 표시 {n_rows}개 (raw top paths {len(top)}개)")


if __name__ == "__main__":
    main()

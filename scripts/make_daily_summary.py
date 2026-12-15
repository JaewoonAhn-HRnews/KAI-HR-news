"""일일 요약 생성기: data/news.json에서 지정 날짜들의 기사를 모아 daily-news/YYYYMMDD.md를 만들고
daily-news/README.md 목록 맨 위에 링크를 추가한다.

사용법: python3 scripts/make_daily_summary.py 2026-12-16 [추가 날짜 ...]
첫 번째 날짜가 파일 이름(실행일)이 되고, 지정한 모든 날짜의 기사가 요약에 들어간다.
"""
import json, os, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://jaewoonahn-hrnews.github.io/KAI-HR-news/"
CATS = ["노동법", "채용", "산학협력", "인재관리", "인사제도", "조직문화", "기타"]


def main(dates):
    run = dates[0]
    dates = sorted(set(dates), reverse=True)
    news = json.load(open(os.path.join(ROOT, "data", "news.json"), encoding="utf-8"))
    items = [x for x in news if x["date"] in dates]
    if not items:
        print("해당 날짜 기사 없음")
        return
    by_date = Counter(x["date"] for x in items)
    by_cat = Counter(x["category"] for x in items)
    core = [x for x in items if x.get("core")]

    L = [f"# HR·채용·노동법 일일 요약 ({run})", ""]
    L.append(f"- 수록 기사: 총 {len(items)}건 (" + " · ".join(f"{d[5:]} {by_date[d]}건" for d in dates if by_date[d]) + ")")
    L.append("- 분야별: " + " · ".join(f"{c} {by_cat[c]}" for c in CATS if by_cat[c]))
    L.append(f"- 핵심(방산·산학협력·HRD) 기사: {len(core)}건")
    L.append(f"- 사이트: {SITE}")
    L.append("")
    if core:
        L.append("## 핵심 기사")
        L.append("")
        for x in core:
            L.append(f"- **[{x['title']}]({x['link']})** — {x['source']} ({x['date'][5:]}, {x['category']})")
        L.append("")
    for c in CATS:
        group = [x for x in items if x["category"] == c]
        if not group:
            continue
        L.append(f"## {c} ({len(group)}건)")
        L.append("")
        for x in group:
            L.append(f"### [{x['title']}]({x['link']})")
            L.append(f"{x['source']} · {x['date']} · {x['industry']}{' · ★핵심' if x.get('core') else ''}")
            L.append("")
            for line in (x.get("summary") or "").split("\n"):
                if line.strip():
                    L.append(f"- {line.strip()}")
            L.append("")

    d = os.path.join(ROOT, "daily-news")
    os.makedirs(d, exist_ok=True)
    fname = run.replace("-", "") + ".md"
    open(os.path.join(d, fname), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")

    readme = os.path.join(d, "README.md")
    head = "# 일일 요약 보관함\n\n매일 수집한 HR·채용·노동법 뉴스 요약을 날짜별로 보관합니다. 전체 기사는 " + SITE + " 에서 볼 수 있습니다.\n\n"
    entries = []
    if os.path.exists(readme):
        entries = [l for l in open(readme, encoding="utf-8").read().splitlines() if l.startswith("- [")]
    entry = f"- [{run}]({fname}) · {len(items)}건 (노동법 {by_cat['노동법']} · 채용 {by_cat['채용']} · 산학협력 {by_cat['산학협력']})"
    entries = [entry] + [e for e in entries if f"({fname})" not in e]
    open(readme, "w", encoding="utf-8").write(head + "\n".join(entries) + "\n")
    print(f"daily-news/{fname} 작성: {len(items)}건")


if __name__ == "__main__":
    main(sys.argv[1:])

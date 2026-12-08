"""Draw the GitHub activity card (dist/stats.svg) from the GitHub GraphQL API.

Runs daily in .github/workflows/profile.yml. Locally:

    GITHUB_TOKEN=... python scripts/stats.py Gauravkkaushal dist/stats.svg
    python scripts/stats.py --mock dist/stats.svg
"""

from __future__ import annotations

import datetime as dt
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

from svgtext import text, width
from theme import BG, DIM, LINE, MUTED, REDUCED_MOTION, SAFFRON, TEAL, TEXT

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    pullRequests(states: MERGED) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""

LANG_COLORS = [SAFFRON, TEAL, "#E9C46A", "#8EA8FF", "#C9C5BC", "#5C616C"]
SKIP_LANGS = {"Jupyter Notebook", "HTML", "CSS", "Dockerfile", "Makefile", "Batchfile",
              "PowerShell", "Shell", "Procfile", "Mako", "PLpgSQL"}


def fetch(login: str, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": f"{login}-profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GraphQL errors: {body['errors']}")
    return body["data"]["user"]


def mock() -> dict:
    rnd = random.Random(1)
    start = dt.date.today() - dt.timedelta(days=370)
    weeks = []
    for w in range(53):
        days = []
        for d in range(7):
            day = start + dt.timedelta(days=w * 7 + d)
            days.append({"date": day.isoformat(), "contributionCount": max(0, int(rnd.gauss(3 + w / 8, 4)))})
        weeks.append({"contributionDays": days})
    return {
        "contributionsCollection": {
            "totalCommitContributions": 812,
            "contributionCalendar": {"totalContributions": sum(d["contributionCount"] for w in weeks for d in w["contributionDays"]),
                                     "weeks": weeks},
        },
        "pullRequests": {"totalCount": 64},
        "repositories": {"totalCount": 14, "nodes": [
            {"languages": {"edges": [{"size": 900_000, "node": {"name": "TypeScript"}},
                                                          {"size": 600_000, "node": {"name": "Python"}}]}},
            {"languages": {"edges": [{"size": 200_000, "node": {"name": "JavaScript"}},
                                                          {"size": 90_000, "node": {"name": "Java"}},
                                                          {"size": 40_000, "node": {"name": "C++"}}]}},
        ]},
    }



def render(u: dict) -> str:
    W, H = 1200, 380
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]][-52:]
    repos = u["repositories"]["nodes"]

    langs: dict[str, int] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            if e["node"]["name"] not in SKIP_LANGS:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1])
    if len(top) > 5:
        top = top[:5] + [("Other", sum(v for _, v in top[5:]))]
    total = sum(v for _, v in top) or 1

    p = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="22" fill="{BG}" stroke="{LINE}"/>']
    p.append(f'<rect x="40" y="38" width="10" height="10" rx="2" fill="{SAFFRON}"/>')
    p.append(text("activity · last 12 months", "mono", 16, 62, 48, MUTED))
    p.append(text(f"updated {dt.date.today():%d %b %Y}", "mono", 14, W - 40, 48, DIM, anchor="end"))

    nums = [(f"{cal['totalContributions']:,}", "contributions"),
            (f"{u['contributionsCollection']['totalCommitContributions']:,}", "commits"),
            (f"{u['pullRequests']['totalCount']:,}", "merged PRs, all time"),
            (f"{sum(1 for d in days if d['contributionCount'])}", "active days"),
            (f"{u['repositories']['totalCount']}", "public repos")]
    colw = (W - 80) / len(nums)
    for i, (n, lab) in enumerate(nums):
        x = 40 + i * colw
        p.append(text(n, "display", 48, x, 118, TEXT if i else SAFFRON, tracking=-0.5))
        p.append(text(lab, "mono", 14, x + 2, 144, MUTED))

    # weekly bars
    top_y, base_y = 180, 262
    peak = max(weekly) or 1
    bw = (W - 80) / len(weekly)
    for i, v in enumerate(weekly):
        h = max(2, (base_y - top_y) * v / peak)
        col = SAFFRON if i >= len(weekly) - 4 else "#5E3A22" if v else LINE
        p.append(f'<rect class="b" style="animation-delay:{i*12}ms" x="{40 + i*bw + 1.5:.1f}" y="{base_y-h:.1f}" '
                 f'width="{bw-3:.1f}" height="{h:.1f}" rx="2" fill="{col}"/>')
    p.append(f'<line x1="40" y1="{base_y+0.5}" x2="{W-40}" y2="{base_y+0.5}" stroke="{LINE}"/>')
    p.append(text("contributions per week", "mono", 13, 40, base_y + 22, DIM))
    p.append(text("last 4 weeks", "mono", 13, W - 40, base_y + 22, SAFFRON, anchor="end"))

    # languages
    ly = 316
    x = 40.0
    for i, (name, v) in enumerate(top):
        w = (W - 80) * v / total
        p.append(f'<rect x="{x:.1f}" y="{ly}" width="{max(w-3, 2):.1f}" height="10" rx="5" fill="{LANG_COLORS[i]}"/>')
        x += w
    x = 40.0
    for i, (name, v) in enumerate(top):
        label = f"{name} {v/total*100:.0f}%"
        p.append(f'<circle cx="{x+5}" cy="{ly+38}" r="5" fill="{LANG_COLORS[i]}"/>')
        p.append(text(label, "mono", 14, x + 16, ly + 43, MUTED))
        x += width(label, "mono", 14) + 44

    style = ("@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
             ".b{transform-box:fill-box;transform-origin:bottom;animation:grow .6s ease-out both}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" fill="none"><title>GitHub activity over the last 12 months</title>'
            f'<style>{style}{REDUCED_MOTION}</style>{"".join(p)}</svg>\n')


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "--mock":
        data, out = mock(), args[1]
    else:
        login, out = args
        token = os.environ.get("GITHUB_TOKEN") or sys.exit("GITHUB_TOKEN is not set")
        data = fetch(login, token)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(render(data))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

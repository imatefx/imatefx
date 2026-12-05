"""Generates assets/stats.svg: a GitHub stats card styled like the header.

Run: GITHUB_TOKEN=... python3 assets/build_stats.py
(locally: GITHUB_TOKEN=$(gh auth token) python3 assets/build_stats.py)
Standard library only, so the workflow needs no install step.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

USER = "imatefx"
ACCENT = "#F97316"
BG = "#0D0B0A"
W, H = 1200, 220

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    contributionsCollection {
      contributionCalendar { totalContributions }
      restrictedContributionsCount
    }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def fetch() -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def build(u: dict) -> str:
    repos = u["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    cc = u["contributionsCollection"]
    contrib = cc["contributionCalendar"]["totalContributions"]
    years = (datetime.now(timezone.utc) - datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))).days // 365

    langs: dict[str, list] = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            name = e["node"]["name"]
            langs.setdefault(name, [0, e["node"]["color"] or "#78716C"])[0] += e["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in top) or 1

    kpis = [
        (f"{contrib:,}", "contributions,last 12 months"),
        (f"{stars}", "stars,on public repos"),
        (f"{repos['totalCount']}", "public,repositories"),
        (f"{years}", "years,on GitHub"),
    ]
    kpi_svg = []
    for i, (value, label) in enumerate(kpis):
        x = (48, 238, 384, 530)[i]  # first column is wider: 4–5 digit number
        kpi_svg.append(
            f'<g class="rise" style="animation-delay:{i * 0.12:.2f}s">'
            f'<text x="{x}" y="126" font-size="48" font-weight="800" fill="#FFF7ED" letter-spacing="-1">{escape(value)}</text>'
            f'<text x="{x}" y="154" font-size="16" fill="#A8A29E">{escape(label.split(",")[0])}</text>'
            f'<text x="{x}" y="174" font-size="16" fill="#A8A29E">{escape(label.split(",")[1])}</text></g>'
        )

    bar_x, bar_y, bar_w = 700, 92, 452
    bar, legend, x = [], [], bar_x
    for i, (name, (size, color)) in enumerate(top):
        w = bar_w * size / total
        bar.append(f'<rect x="{x:.1f}" y="{bar_y}" width="{max(w - 2, 1):.1f}" height="12" fill="{color}"/>')
        x += w
        lx, ly = bar_x + (i % 3) * 152, 142 + (i // 3) * 30
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-size="17" fill="#E7E5E4">{escape(name)} '
            f'<tspan fill="#78716C">{size / total * 100:.0f}%</tspan></text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub stats for {USER}: {contrib} contributions in the last year, {stars} stars, {repos['totalCount']} public repositories">
<defs>
  <radialGradient id="glow" cx="1" cy="0" r="0.8">
    <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.2"/>
    <stop offset="1" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="12" rx="6"/></clipPath>
</defs>
<style>
  text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Helvetica,Arial,sans-serif}}
  .mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
  .rise{{animation:rise .8s ease-out both}}
  @keyframes rise{{from{{opacity:0;transform:translateY(8px)}}}}
  .grow{{transform-origin:{bar_x}px 0;animation:grow 1.2s .3s cubic-bezier(.2,.8,.2,1) both}}
  @keyframes grow{{from{{transform:scaleX(0)}}}}
  @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="{W}" height="{H}" rx="22" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="22" fill="url(#glow)"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="#FFFFFF" stroke-opacity="0.08"/>
<text x="48" y="58" class="mono" font-size="17" fill="{ACCENT}">❯ <tspan fill="#A8A29E">gh stats {USER}</tspan></text>
<text x="700" y="58" class="mono" font-size="17" fill="{ACCENT}">❯ <tspan fill="#A8A29E">top languages</tspan></text>
<line x1="660" y1="40" x2="660" y2="180" stroke="#FFFFFF" stroke-opacity="0.08"/>
{''.join(kpi_svg)}
<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="12" rx="6" fill="#FFFFFF" fill-opacity="0.06"/>
<g clip-path="url(#bar)"><g class="grow">{''.join(bar)}</g></g>
<g class="rise" style="animation-delay:.5s">{''.join(legend)}</g>
</svg>
"""


if __name__ == "__main__":
    out = Path(__file__).with_name("stats.svg")
    out.write_text(build(fetch()), encoding="utf-8")
    print(f"wrote {out}")

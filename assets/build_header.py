"""Generates assets/header.svg: the animated banner at the top of the profile README.

Run: python3 assets/build_header.py
Pure SVG + CSS (GitHub strips scripts from images), system fonts only.
"""
from html import escape
from pathlib import Path

W, H = 1200, 400
ACCENT = "#F97316"      # warm orange, a lighter cousin of the blog's #C2410C
BG = "#0D0B0A"
CYCLE = 16.0            # seconds for one full terminal loop

# (kind, text): "cmd" lines are typed, "out" lines fade in after their command
LINES = [
    ("cmd", "whoami"),
    ("out", "stalin · chief software architect"),
    ("cmd", "cat focus.txt"),
    ("out", "distributed systems · AI engineering · DX"),
    ("cmd", "uptime"),
    ("out", "13+ years · shipping since the SVN days"),
    ("cmd", "./ship --pair claude --to prod"),
    ("out", "✓ designed  ✓ tested  ✓ deployed"),
]

CHAR_W = 10.8           # generous advance of 17px monospace (wide fallback fonts)
TERM_X, TERM_Y, TERM_W, TERM_H = 650, 70, 500, 270
LINE_X, LINE_Y0, LINE_DY = TERM_X + 26, TERM_Y + 76, 23


def pct(t: float) -> str:
    return f"{max(0.0, min(100.0, t / CYCLE * 100)):.2f}%"


def terminal_lines() -> tuple[str, str]:
    css, svg = [], []
    t = 0.6
    for i, (kind, text) in enumerate(LINES):
        y = LINE_Y0 + i * LINE_DY
        if kind == "cmd":
            typed = len(text) * 0.055
            start, end = t, t + typed
            width = (len(text) + 3) * CHAR_W
            # a cover rect that slides right in character-sized steps = typing
            # the start keyframe carries steps(n) so start→end advances one char at a time
            css.append(
                f"@keyframes l{i}{{0%,{pct(start)}{{transform:translateX(0);animation-timing-function:steps({len(text) + 2})}}"
                f"{pct(end)},96%{{transform:translateX({width + 4:.0f}px)}}"
                f"100%{{transform:translateX(0)}}}}"
                f".l{i}{{animation:l{i} {CYCLE}s steps(1) infinite}}"
            )
            svg.append(
                f'<text x="{LINE_X}" y="{y}" class="mono"><tspan fill="{ACCENT}">❯</tspan> '
                f'<tspan fill="#F5EFE9">{escape(text)}</tspan></text>'
                f'<rect class="l{i}" x="{LINE_X - 2}" y="{y - 17}" width="{width + 8:.0f}" height="23" fill="#15110F"/>'
            )
            t = end + 0.35
        else:
            start = t
            css.append(
                f"@keyframes l{i}{{0%,{pct(start)}{{opacity:0}}{pct(start + 0.25)},96%{{opacity:1}}100%{{opacity:0}}}}"
                f".l{i}{{opacity:0;animation:l{i} {CYCLE}s linear infinite}}"
            )
            color = "#86EFAC" if text.startswith("✓") else "#A8A29E"
            svg.append(f'<text x="{LINE_X}" y="{y}" class="mono l{i}" fill="{color}">{escape(text)}</text>')
            t = start + 0.9
    # blinking cursor parked after the last line
    cy = LINE_Y0 + len(LINES) * LINE_DY
    css.append(
        f"@keyframes cur{{0%,{pct(t)}{{opacity:0}}{pct(t + 0.01)},96%{{opacity:1}}100%{{opacity:0}}}}"
        f".cur{{opacity:0;animation:cur {CYCLE}s linear infinite}}"
        ".blink{animation:blink 1s steps(2) infinite}@keyframes blink{50%{opacity:0}}"
    )
    svg.append(
        f'<g class="cur"><text x="{LINE_X}" y="{cy}" class="mono" fill="{ACCENT}">❯</text>'
        f'<rect class="blink" x="{LINE_X + 20}" y="{cy - 15}" width="10" height="19" fill="{ACCENT}"/></g>'
    )
    return "".join(css), "\n  ".join(svg)


def build() -> str:
    css, lines = terminal_lines()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Stalin Pereira: software architect, product engineer, AI engineer">
<title>Stalin Pereira — I turn fuzzy problems into products that ship.</title>
<defs>
  <radialGradient id="glow" cx="0.15" cy="0.1" r="0.9">
    <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.28"/>
    <stop offset="0.45" stop-color="{ACCENT}" stop-opacity="0.04"/>
    <stop offset="1" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="name" x1="0" x2="1">
    <stop offset="0" stop-color="#FFF7ED"/>
    <stop offset="1" stop-color="#FDBA74"/>
  </linearGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="1.5" cy="1.5" r="1.2" fill="#FFFFFF" fill-opacity="0.06"/>
  </pattern>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
  <clipPath id="term"><rect x="{TERM_X}" y="{TERM_Y + 38}" width="{TERM_W}" height="{TERM_H - 38}" rx="14"/></clipPath>
</defs>
<style>
  .sans{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Helvetica,Arial,sans-serif}}
  .mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;font-size:17px}}
  .orbit{{transform-origin:540px 200px;animation:spin 40s linear infinite}}
  @keyframes spin{{to{{transform:rotate(360deg)}}}}
  .pulse{{animation:pulse 2.4s ease-in-out infinite}}
  @keyframes pulse{{50%{{opacity:.35}}}}
  .rise{{animation:rise 1s ease-out both}}
  .rise2{{animation:rise 1s .25s ease-out both}}
  .rise3{{animation:rise 1s .5s ease-out both}}
  @keyframes rise{{from{{opacity:0;transform:translateY(12px)}}}}
  {css}
  @media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important;transform:none!important}}}}
</style>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <g class="orbit" fill="none" stroke="{ACCENT}" stroke-opacity="0.16">
    <circle cx="540" cy="200" r="250" stroke-dasharray="2 10"/>
    <circle cx="540" cy="200" r="330" stroke-dasharray="1 14"/>
    <circle cx="790" cy="200" r="5" fill="{ACCENT}" fill-opacity="0.5" stroke="none"/>
  </g>
</g>

<g class="sans">
  <g class="rise">
    <circle class="pulse" cx="66" cy="96" r="5" fill="#4ADE80"/>
    <text x="80" y="101" font-size="14" font-weight="600" letter-spacing="2.4" fill="#A8A29E">BUILDING IN PUBLIC · STALIN-PEREIRA.COM</text>
  </g>
  <text class="rise2" x="58" y="178" font-size="66" font-weight="800" letter-spacing="-2" fill="url(#name)">Stalin Pereira</text>
  <g class="rise3">
    <text x="60" y="226" font-size="24" font-weight="500" fill="#E7E5E4">I turn fuzzy problems into</text>
    <text x="60" y="258" font-size="24" font-weight="500" fill="#E7E5E4">products that <tspan fill="{ACCENT}" font-weight="700">ship</tspan> — and <tspan fill="{ACCENT}" font-weight="700">stay up</tspan>.</text>
    <g font-size="14" font-weight="600" fill="#D6D3D1">
      <rect x="60" y="292" width="146" height="32" rx="16" fill="#FFFFFF" fill-opacity="0.06" stroke="#FFFFFF" stroke-opacity="0.12"/>
      <text x="133" y="313" text-anchor="middle">Software architect</text>
      <rect x="216" y="292" width="146" height="32" rx="16" fill="#FFFFFF" fill-opacity="0.06" stroke="#FFFFFF" stroke-opacity="0.12"/>
      <text x="289" y="313" text-anchor="middle">Product engineer</text>
      <rect x="372" y="292" width="118" height="32" rx="16" fill="{ACCENT}" fill-opacity="0.14" stroke="{ACCENT}" stroke-opacity="0.5"/>
      <text x="431" y="313" text-anchor="middle" fill="#FDBA74">AI engineer</text>
    </g>
  </g>
</g>

<g>
  <rect x="{TERM_X}" y="{TERM_Y}" width="{TERM_W}" height="{TERM_H}" rx="14" fill="#15110F" stroke="#FFFFFF" stroke-opacity="0.1"/>
  <path d="M{TERM_X + 14} {TERM_Y}h{TERM_W - 28}a14 14 0 0 1 14 14v24h-{TERM_W}v-24a14 14 0 0 1 14-14z" fill="#1F1A17"/>
  <circle cx="{TERM_X + 22}" cy="{TERM_Y + 19}" r="6" fill="#FF5F57"/>
  <circle cx="{TERM_X + 42}" cy="{TERM_Y + 19}" r="6" fill="#FEBC2E"/>
  <circle cx="{TERM_X + 62}" cy="{TERM_Y + 19}" r="6" fill="#28C840"/>
  <text x="{TERM_X + TERM_W / 2}" y="{TERM_Y + 24}" text-anchor="middle" class="mono" font-size="13" fill="#78716C" style="font-size:13px">~/imatefx — zsh</text>
  <g clip-path="url(#term)">
  {lines}
  </g>
</g>
</svg>
"""


if __name__ == "__main__":
    out = Path(__file__).with_name("header.svg")
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")

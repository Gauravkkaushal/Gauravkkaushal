"""Build the banner and project cards in assets/.

    pip install -r scripts/requirements.txt
    python scripts/build_assets.py

Screenshots come from each project's own repository (scripts/shots/).
"""

from __future__ import annotations

import base64
import io
import math
import random
from pathlib import Path

from PIL import Image

from svgtext import text, width, wrap
from theme import (BG, DIM, GREEN, LINE, MUTED, PANEL, REDUCED_MOTION, SAFFRON,
                   SURFACE, TEAL, TEXT)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SHOTS = Path(__file__).parent / "shots"


def svg(w: int, h: int, body: str, style: str = "", label: str = "") -> str:
    css = f"<style>{style}{REDUCED_MOTION}</style>" if style else ""
    title = f"<title>{label}</title>" if label else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" fill="none">{title}{css}{body}</svg>\n')


def hexagon(cx: float, cy: float, r: float) -> str:
    pts = []
    for i in range(6):
        a = math.radians(60 * i - 30)
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


# ---------------------------------------------------------------- banner

PHRASES = [
    "a market simulator with 10k synthetic buyers",
    "a browser agent that keeps PII on-device",
    "a tutor that explains any codebase",
    "a YouTube studio that reads every comment",
]


def banner() -> str:
    W, H = 1200, 400
    p = []
    p.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="22" fill="{BG}" stroke="{LINE}"/>')

    # dotted field, fading in from the left
    p.append('<defs>'
             '<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
             f'<circle cx="1.5" cy="1.5" r="1.2" fill="{LINE}"/></pattern>'
             '<linearGradient id="fade" x1="0" x2="1"><stop offset=".35" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>'
             '<mask id="m"><rect width="1200" height="400" fill="url(#fade)"/></mask>'
             '</defs>')
    p.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="url(#dots)" mask="url(#m)"/>')

    # top line
    p.append(f'<rect x="56" y="52" width="10" height="10" rx="2" fill="{SAFFRON}"/>')
    p.append(text("gauravkkaushal / README.md", "mono", 16, 78, 62, MUTED))

    # name + line
    p.append(text("Gaurav Kaushal", "display", 92, 52, 168, TEXT, tracking=-1.5))
    for i, line in enumerate(wrap("Full-stack engineer building AI products that are tested, "
                                  "secure and honest about what they know.", "sans", 26, 650)):
        p.append(text(line, "sans", 26, 56, 218 + i * 34, "#C9C5BC"))

    # cycling prompt
    y = 312
    p.append(text("$", "mono-medium", 20, 56, y, SAFFRON))
    p.append(text("built", "mono", 20, 80, y, MUTED))
    x0 = 80 + width("built ", "mono", 20)
    n = len(PHRASES)
    for i, phrase in enumerate(PHRASES):
        w = width(phrase, "mono", 20)
        a = i / n + 0.004
        kt = f"0;{a:.3f};{a+0.07:.3f};{a+0.22:.3f};{a+0.245:.3f};1"
        cid = f"type{i}"
        p.append(f'<clipPath id="{cid}"><rect x="{x0:.1f}" y="{y-22}" height="30" width="0">'
                 f'<animate attributeName="width" dur="18s" repeatCount="indefinite" '
                 f'keyTimes="{kt}" values="0;0;{w+2:.1f};{w+2:.1f};0;0"/></rect></clipPath>')
        p.append(f'<g clip-path="url(#{cid})">{text(phrase, "mono", 20, x0, y, TEXT)}</g>')
        p.append(f'<rect y="{y-18}" width="11" height="22" fill="{SAFFRON}" opacity="0">'
                 f'<animate attributeName="x" dur="18s" repeatCount="indefinite" keyTimes="{kt}" '
                 f'values="{x0:.1f};{x0:.1f};{x0+w+4:.1f};{x0+w+4:.1f};{x0:.1f};{x0:.1f}"/>'
                 f'<animate attributeName="opacity" dur="18s" repeatCount="indefinite" calcMode="discrete" '
                 f'keyTimes="0;{a:.3f};{a+0.245:.3f}" values="0;.9;0"/></rect>')

    # hex catchment on the right (a nod to CivicLens' map)
    rnd = random.Random(7)
    cx, cy, R, r = 985, 185, 138, 15
    hexes, pulses = [], []
    dx, dy = math.sqrt(3) * r, 1.5 * r
    row = 0
    yy = cy - R
    while yy <= cy + R:
        off = dx / 2 if row % 2 else 0
        xx = cx - R - dx + off
        while xx <= cx + R + dx:
            if math.hypot(xx - cx, yy - cy) < R:
                pts = hexagon(xx, yy, r - 1.5)
                hexes.append(f'<polygon points="{pts}" stroke="{LINE}" stroke-width="1.2"/>')
                if rnd.random() < 0.22:
                    delay = rnd.uniform(0, 6)
                    pulses.append(f'<polygon class="h" style="animation-delay:-{delay:.1f}s" '
                                  f'points="{pts}" fill="{SAFFRON}"/>')
            xx += dx
        yy += dy
        row += 1
    p.append(f'<circle cx="{cx}" cy="{cy}" r="{R+8}" stroke="{LINE}" stroke-dasharray="3 6"/>')
    p.extend(hexes)
    p.extend(pulses)

    # pins: you (teal) and two competitors (saffron)
    pins = [(cx, cy + 10, TEAL, 70), (cx - 62, cy - 4, SAFFRON, 44), (cx + 54, cy + 42, SAFFRON, 52)]
    for px, py, col, hgt in pins:
        p.append(f'<line x1="{px}" y1="{py}" x2="{px}" y2="{py-hgt}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>')
        p.append(f'<circle cx="{px}" cy="{py}" r="8" fill="{col}" stroke="{BG}" stroke-width="3"/>')

    # customers walking to a pin
    for k in range(7):
        ang = rnd.uniform(0, 2 * math.pi)
        sx, sy = cx + (R - 10) * math.cos(ang), cy + (R - 10) * math.sin(ang)
        tx, ty, col, _ = pins[k % 3]
        dur = rnd.uniform(4.5, 7)
        p.append(f'<circle r="3.2" fill="{col}" opacity=".9">'
                 f'<animateMotion dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite" '
                 f'path="M{sx:.1f},{sy:.1f} Q{(sx+tx)/2 + rnd.uniform(-30,30):.1f},{(sy+ty)/2 + rnd.uniform(-30,30):.1f} {tx},{ty}"/>'
                 f'<animate attributeName="opacity" dur="{dur:.1f}s" repeatCount="indefinite" values="0;.9;.9;0" keyTimes="0;.1;.85;1"/>'
                 '</circle>')

    # bottom strip
    p.append(f'<line x1="56" y1="346" x2="{W-56}" y2="346" stroke="{LINE}"/>')
    p.append(text("B.Tech CSE (AI & ML)  ·  KIET  ·  class of 2028", "mono", 15, 56, 374, MUTED))
    label = "open to internships & fresher roles"
    lw = width(label, "mono", 15)
    p.append(text(label, "mono", 15, W - 56, 374, TEXT, anchor="end"))
    p.append(f'<circle class="live" cx="{W - 56 - lw - 16:.1f}" cy="369" r="5" fill="{GREEN}"/>')

    style = ("@keyframes pulse{0%,100%{opacity:.06}50%{opacity:.5}}"
             ".h{animation:pulse 5s ease-in-out infinite}"
             "@keyframes live{0%,100%{opacity:1}50%{opacity:.35}}"
             ".live{animation:live 2s ease-in-out infinite}")
    return svg(W, H, "".join(p), style, "Gaurav Kaushal — full-stack engineer building AI products")


# ---------------------------------------------------------------- cards

CW, CH = 800, 624
MX, MY, MW, MH = 24, 24, 752, 330


def photo(name: str, box: tuple[int, int, int, int]) -> str:
    img = Image.open(SHOTS / name).convert("RGB").crop(box)
    img = img.resize((int(MW * 1.5), int(MH * 1.5)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
    data = base64.b64encode(buf.getvalue()).decode()
    return (f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH}" preserveAspectRatio="xMidYMid slice" '
            f'href="data:image/jpeg;base64,{data}"/>')


def chip_row(items: list[str], x: float, y: float) -> str:
    out = []
    for item in items:
        w = width(item, "mono", 15) + 24
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="30" rx="8" fill="{SURFACE}" stroke="{LINE}"/>')
        out.append(text(item, "mono", 15, x + 12, y + 20, "#D6D2C9"))
        x += w + 8
    return "".join(out)


def card(title: str, tag: str, desc: str, proof: str, chips: list[str], media: str,
         tag_dot: str | None = None, style: str = "") -> str:
    p = [f'<rect x=".5" y=".5" width="{CW-1}" height="{CH-1}" rx="20" fill="{PANEL}" stroke="{LINE}"/>',
         f'<defs><clipPath id="media"><rect x="{MX}" y="{MY}" width="{MW}" height="{MH}" rx="12"/></clipPath>'
         f'<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".6" stop-color="{PANEL}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{PANEL}" stop-opacity=".85"/></linearGradient></defs>',
         f'<g clip-path="url(#media)"><rect x="{MX}" y="{MY}" width="{MW}" height="{MH}" fill="#0F1115"/>{media}'
         f'<rect x="{MX}" y="{MY}" width="{MW}" height="{MH}" fill="url(#shade)"/></g>',
         f'<rect x="{MX+.5}" y="{MY+.5}" width="{MW-1}" height="{MH-1}" rx="12" stroke="{LINE}"/>']

    p.append(text(title, "display-bold", 40, 32, 410, TEXT, tracking=-0.5))
    tw = width(tag, "mono", 15) + 26 + (16 if tag_dot else 0)
    tx = CW - 32 - tw
    p.append(f'<rect x="{tx:.1f}" y="384" width="{tw:.1f}" height="32" rx="16" stroke="{LINE}"/>')
    if tag_dot:
        p.append(f'<circle class="live" cx="{tx+18:.1f}" cy="400" r="4.5" fill="{tag_dot}"/>')
    p.append(text(tag, "mono", 15, tx + 13 + (16 if tag_dot else 0), 405, MUTED))

    lines = wrap(desc, "sans", 21, CW - 64)
    assert len(lines) <= 3, (title, lines)
    for i, line in enumerate(lines):
        p.append(text(line, "sans", 21, 32, 452 + i * 29, MUTED))
    p.append(text(proof, "mono-medium", 16, 32, 552, SAFFRON))
    p.append(chip_row(chips, 32, 570))

    css = ("@keyframes live{0%,100%{opacity:1}50%{opacity:.35}}.live{animation:live 2s ease-in-out infinite}" + style)
    return svg(CW, CH, "".join(p), css, f"{title} — {desc}")


def tutor_media() -> str:
    """Schematic of codebase-tutor: code on the left, a checked explanation on the right."""
    p = []
    x0, y0 = MX + 24, MY + 30
    p.append(text("app/auth.py", "mono", 14, x0, y0, MUTED))
    rnd = random.Random(3)
    hl = range(4, 8)
    p.append(f'<rect x="{x0-8}" y="{y0 + 14 + 4*26}" width="372" height="{4*26}" rx="6" fill="{SAFFRON}" opacity=".1"/>')
    p.append(f'<rect x="{x0-8}" y="{y0 + 14 + 4*26}" width="3" height="{4*26}" fill="{SAFFRON}"/>')
    for i in range(10):
        ly = y0 + 34 + i * 26
        p.append(text(str(41 + i), "mono", 14, x0 + 22, ly, DIM if i not in hl else SAFFRON, anchor="end"))
        indent = rnd.choice([0, 0, 24, 24, 48])
        x = x0 + 40 + indent
        for _ in range(rnd.randint(1, 3)):
            w = rnd.randint(26, 90)
            if x + w > x0 + 350:
                break
            col = rnd.choice([TEAL, "#C9C5BC", MUTED, "#C9C5BC"]) if i in hl else LINE
            op = ".85" if i in hl else "1"
            p.append(f'<rect x="{x}" y="{ly-10}" width="{w}" height="9" rx="4.5" fill="{col}" opacity="{op}"/>')
            x += w + 10

    # connector
    p.append(f'<path d="M{x0+366},{y0+14+6*26} C{x0+400},{y0+14+6*26} {x0+392},{MY+120} {x0+426},{MY+120}" '
             f'stroke="{SAFFRON}" stroke-width="2" stroke-dasharray="5 5" class="flow"/>')

    # explanation bubble
    bx, by, bw, bh = MX + 450, MY + 70, 276, 170
    p.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="{SURFACE}" stroke="{LINE}"/>')
    p.append(f'<circle cx="{bx+24}" cy="{by+26}" r="9" fill="{GREEN}" opacity=".18"/>')
    p.append(f'<path d="M{bx+19.5},{by+26} l3.2,3.2 l6,-6.4" stroke="{GREEN}" stroke-width="2.2" '
             'stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(text("verified in source", "mono-medium", 14, bx + 42, by + 31, GREEN))
    for i, w in enumerate([226, 240, 190, 214]):
        p.append(f'<rect x="{bx+20}" y="{by+56+i*20}" width="{w}" height="8" rx="4" fill="#C9C5BC" opacity="{.75 - i*.1:.2f}"/>')
    p.append(text("lines 45–48 · sha256 match", "mono", 13, bx + 20, by + 150, MUTED))

    # verification levels
    lx = MX + 450
    for lab, col in [("verified", GREEN), ("inferred", TEAL), ("tested", SAFFRON)]:
        w = width(lab, "mono", 13) + 30
        p.append(f'<rect x="{lx}" y="{MY+258}" width="{w:.1f}" height="26" rx="13" stroke="{LINE}"/>')
        p.append(f'<circle cx="{lx+13}" cy="{MY+271}" r="4" fill="{col}"/>')
        p.append(text(lab, "mono", 13, lx + 23, MY + 276, MUTED))
        lx += w + 8
    return "".join(p)


def shield_media() -> str:
    """Schematic of NetraShield: form values get replaced before anything leaves the device."""
    p = []
    # browser chrome
    fx, fy, fw = MX + 24, MY + 22, MW - 48
    p.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="196" rx="10" fill="{SURFACE}" stroke="{LINE}"/>')
    for i, c in enumerate(["#3a3e47", "#3a3e47", "#3a3e47"]):
        p.append(f'<circle cx="{fx+18+i*16}" cy="{fy+18}" r="4.5" fill="{c}"/>')
    p.append(f'<rect x="{fx+76}" y="{fy+8}" width="300" height="20" rx="10" fill="{BG}"/>')
    p.append(text("example.in/kyc-form", "mono", 12, fx + 90, fy + 22, DIM))
    p.append(f'<line x1="{fx}" y1="{fy+36}" x2="{fx+fw}" y2="{fy+36}" stroke="{LINE}"/>')

    rows = [("Name", "Aarav Sharma", "[REDACTED:NAME_01]"),
            ("Aadhaar", "1234 5678 9012", "[REDACTED:AADHAAR_01]"),
            ("PAN", "ABCDE1234F", "[REDACTED:PAN_01]")]
    for i, (lab, raw, red) in enumerate(rows):
        ry = fy + 76 + i * 46
        p.append(text(lab, "sans-medium", 17, fx + 24, ry, MUTED))
        vx = fx + 150
        p.append(f'<rect x="{vx-12}" y="{ry-24}" width="{fw-174}" height="36" rx="7" fill="{BG}" stroke="{LINE}"/>')
        d = f"-{i*0.6:.1f}s"
        p.append(f'<g class="raw" style="animation-delay:{d}">{text(raw, "mono", 17, vx, ry, TEXT)}</g>')
        p.append(f'<g class="red" style="animation-delay:{d}">{text(red, "mono-medium", 17, vx, ry, TEAL)}</g>')
        p.append(f'<rect class="sweep" style="animation-delay:{d}" x="{vx-6}" y="{ry-18}" width="250" height="24" rx="4" fill="{SAFFRON}"/>')

    # pipeline
    steps = ["perceive", "mask", "verify", "reason", "policy", "act"]
    py = MY + 270
    gap = (MW - 48) / len(steps)
    xs = [MX + 24 + gap * i + gap / 2 for i in range(len(steps))]
    for a, b in zip(xs, xs[1:]):
        p.append(f'<line x1="{a:.1f}" y1="{py-1}" x2="{b:.1f}" y2="{py-1}" stroke="{LINE}" stroke-width="2"/>')
    p.append(f'<circle r="5" fill="{SAFFRON}"><animateMotion dur="5s" repeatCount="indefinite" '
             f'path="M{xs[0]:.1f},{py-1} L{xs[-1]:.1f},{py-1}"/></circle>')
    for i, s in enumerate(steps):
        cx = xs[i]
        w = width(s, "mono", 14) + 24
        p.append(f'<rect x="{cx-w/2:.1f}" y="{py-16}" width="{w:.1f}" height="30" rx="15" fill="{SURFACE}" stroke="{LINE}"/>')
        p.append(text(s, "mono", 14, cx, py + 4, "#D6D2C9", anchor="middle"))
    p.append(text("nothing raw leaves the device", "mono", 13, MX + MW - 26, MY + 318, DIM, anchor="end"))
    return "".join(p)


SHIELD_CSS = ("@keyframes raw{0%,30%{opacity:1}38%,88%{opacity:0}96%,100%{opacity:1}}"
              "@keyframes red{0%,34%{opacity:0}42%,86%{opacity:1}94%,100%{opacity:0}}"
              "@keyframes sweep{0%,24%{opacity:0}30%{opacity:.9}40%{opacity:0}100%{opacity:0}}"
              ".raw{animation:raw 6s infinite}.red{animation:red 6s infinite;opacity:0}"
              ".sweep{animation:sweep 6s infinite;opacity:0}")
TUTOR_CSS = "@keyframes flow{to{stroke-dashoffset:-20}}.flow{animation:flow 1s linear infinite}"


def main() -> None:
    (ASSETS / "cards").mkdir(parents=True, exist_ok=True)
    (ASSETS / "banner.svg").write_text(banner())

    cards = {
        "civiclens": card(
            "CivicLens", "live demo",
            "Test a shop location before signing the lease. 10,000 synthetic customers built from "
            "census and spending data choose between you, real competitors, or nobody.",
            "152 backend tests on real PostGIS · e2e journeys in CI",
            ["FastAPI", "PostGIS", "Next.js", "deck.gl", "NumPy"],
            photo("civiclens-live.jpg", (240, 110, 1060, 470)), tag_dot=GREEN),
        "codebase-tutor": card(
            "codebase-tutor", "agent skill",
            "An agent skill that explains unfamiliar codebases. A Tree-sitter engine indexes the repo "
            "into SQLite, and every explanation is tied to hash-checked source lines.",
            "CI on Linux · macOS · Windows × Python 3.9–3.13",
            ["Python", "Tree-sitter", "SQLite", "npm"],
            tutor_media(), style=TUTOR_CSS),
        "netrashield": card(
            "NetraShield", "SIH · ISRO",
            "A Chrome agent that acts for you while personal data stays on the device: on-device "
            "PII redaction, OCR-verified masking, and human approval for risky steps.",
            "390+ tests · architecture gates in CI · team project",
            ["Chrome MV3", "TypeScript", "ONNX Runtime", "FastAPI"],
            shield_media(), style=SHIELD_CSS),
        "creatorflow": card(
            "CreatorFlow", "Next.js 16",
            "An AI workspace for YouTube creators. It reads the comments on your latest videos, "
            "ranks what viewers ask for and carries the idea through to a script.",
            "137 tests · CodeQL · Dockerized production build",
            ["Next.js", "TypeScript", "Gemini", "MongoDB", "Auth.js"],
            photo("creatorflow-home.jpg", (256, 56, 1440, 576))),
    }
    for slug, content in cards.items():
        (ASSETS / "cards" / f"{slug}.svg").write_text(content)
    for f in sorted(ASSETS.rglob("*.svg")):
        print(f"{f.relative_to(ROOT)}  {f.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()

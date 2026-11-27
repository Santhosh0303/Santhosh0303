"""Builds every SVG in assets/ for the profile README. Run: python build.py

Theme: receipts. Public repos print as VERIFIED receipts, private repos as
CLASSIFIED receipts with a redacted source line. All animation is CSS inside
the SVG (GitHub renders SVG <img> with CSS animation, no JS, no web fonts).
"""
import hashlib
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent / "assets"
LINKEDIN = "linkedin.com/in/saisanthosh0303"

PAPER, INK, MUTED, RED, RULE = "#F3EFE6", "#1B1A17", "#6E6A60", "#C8321F", "#B9B2A3"
DARK, CREAM, DIM = "#121114", "#EDE6D6", "#8A8478"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono','Courier New',monospace"
SERIF = "Georgia,'Times New Roman',serif"
CW = 0.6  # monospace advance per font-size unit; leaders are sized from it

CSS = """
.r{animation:print .45s ease-out both}
@keyframes print{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
.stamp{animation:slam .38s cubic-bezier(.2,1.7,.4,1) both;transform-box:fill-box;transform-origin:center}
@keyframes slam{0%{opacity:0;transform:scale(2.6)}55%{opacity:.95}100%{opacity:.9;transform:scale(1)}}
.redact{animation:redact .55s ease-in both;transform-box:fill-box;transform-origin:left center}
@keyframes redact{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.draw{animation:draw .6s ease-out both}
@keyframes draw{from{stroke-dashoffset:var(--len)}to{stroke-dashoffset:0}}
.blink{animation:blink 1.1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.caret{animation:caret 1.1s steps(1) infinite}
@keyframes caret{50%{fill:transparent}}
.pulse{animation:pulse 1.6s ease-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes pulse{0%{opacity:.8;transform:scale(1)}100%{opacity:0;transform:scale(2.6)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

DEFS = f"""
<filter id="sh" x="-6%" y="-6%" width="112%" height="118%"><feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#000" flood-opacity=".28"/></filter>
<filter id="ink" x="-10%" y="-10%" width="120%" height="120%">
 <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7" result="n"/>
 <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.2 1.7" result="m"/>
 <feComposite in="SourceGraphic" in2="m" operator="in"/>
</filter>
"""


def svg(w, h, body, extra_css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{MONO}"><style>{CSS}{extra_css}</style><defs>{DEFS}</defs>{body}</svg>')


def t(x, y, s, size, fill=INK, anchor="start", weight="normal", family=None, italic=False, ls=0, extra=""):
    fam = f' font-family="{family}"' if family else ""
    sty = ' font-style="italic"' if italic else ""
    spacing = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{fam}{sty}{spacing}{extra}>{escape(s)}</text>')


def delay(s):
    return f' style="animation-delay:{s:.2f}s"'


def paper(x, y, w, h, top=True, bottom=True, tooth=14, depth=7, fill=PAPER):
    n = max(1, int(w // tooth))
    step = w / n
    p = [f"M{x},{y + (depth if top else 0)}"]
    if top:
        for i in range(n):
            p += [f"L{x + step * i + step / 2:.1f},{y}", f"L{x + step * (i + 1):.1f},{y + depth}"]
    else:
        p.append(f"L{x + w},{y}")
    if bottom:
        p.append(f"L{x + w},{y + h - depth}")
        for i in range(n):
            p += [f"L{x + w - step * i - step / 2:.1f},{y + h}", f"L{x + w - step * (i + 1):.1f},{y + h - depth}"]
    else:
        p += [f"L{x + w},{y + h}", f"L{x},{y + h}"]
    return f'<path d="{" ".join(p)} Z" fill="{fill}" filter="url(#sh)"/>'


def rule(x1, x2, y, color=RULE):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-width="1.5" stroke-dasharray="6 5"/>'


def leader(x, right, y, label, value, size, d, val_fill=INK, label_fill=MUTED):
    x1 = x + len(label) * size * CW + 10
    x2 = right - len(value) * size * CW - 10
    dots = (f'<line x1="{x1:.0f}" y1="{y - size * .3:.0f}" x2="{x2:.0f}" y2="{y - size * .3:.0f}" stroke="{RULE}" '
            f'stroke-width="1.8" stroke-dasharray="0.1 6" stroke-linecap="round"/>') if x2 > x1 else ""
    return (f'<g class="r"{delay(d)}>{t(x, y, label, size, label_fill)}{dots}'
            f'{t(right, y, value, size, val_fill, "end", "bold")}</g>')


def barcode(x, y, w, h, seed, fill=INK):
    bits = hashlib.sha256(seed.encode()).digest() * 8
    out, cx, i = [], x, 0
    while True:
        bw = (2, 3, 4, 6)[bits[i] % 4]
        if cx + bw > x + w:
            break
        out.append(f'<rect x="{cx}" y="{y}" width="{bw}" height="{h}"/>')
        cx += bw + (2, 3, 5)[bits[i + 1] % 3]
        i += 2
    return f'<g fill="{fill}">{"".join(out)}</g>'


def laser(x, y, w, h, period=2.6, name="lz"):
    css = (f".{name}{{animation:{name} {period}s ease-in-out infinite alternate}}"
           f"@keyframes {name}{{from{{transform:translateX(0)}}to{{transform:translateX({w}px)}}}}")
    body = (f'<g class="{name}"><rect x="{x - 3}" y="{y - 4}" width="6" height="{h + 8}" fill="{RED}" opacity=".18"/>'
            f'<rect x="{x - .75}" y="{y - 4}" width="1.5" height="{h + 8}" fill="{RED}"/></g>')
    return body, css


def lock(x, y, s=1.0, color=INK):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="0" y="7" width="14" height="11" rx="2" fill="{color}"/>'
            f'<path d="M3.2,7.5 V5 a3.8,3.8 0 0 1 7.6,0 V7.5" fill="none" stroke="{color}" stroke-width="2.2"/></g>')


def check(x, y, s=1.0, color=INK):
    return (f'<path transform="translate({x},{y}) scale({s})" d="M0,6 L4,10 L12,1" fill="none" '
            f'stroke="{color}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow(x, y, color=INK):
    return (f'<path d="M{x},{y} h18 M{x + 12},{y - 6} l6,6 l-6,6" fill="none" stroke="{color}" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')


def stamp(cx, cy, word, size, d, rot=-8, color=RED):
    w = len(word) * size * 0.68 + 44
    h = size + 30
    x, y = cx - w / 2, cy - h / 2
    return (f'<g transform="rotate({rot} {cx} {cy})"><g class="stamp"{delay(d)} filter="url(#ink)" opacity=".9">'
            f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="8" fill="none" stroke="{color}" stroke-width="4"/>'
            f'<rect x="{x + 6:.0f}" y="{y + 6:.0f}" width="{w - 12:.0f}" height="{h - 12:.0f}" rx="5" fill="none" stroke="{color}" stroke-width="1.6"/>'
            f'{t(cx, cy + size * .36, word, size, color, "middle", "bold", ls=3)}</g></g>')


def redaction(x, y, w, h, d):
    return f'<rect class="redact"{delay(d)} x="{x}" y="{y}" width="{w}" height="{h}" fill="{INK}"/>'


def wrap_items(s, width, sep=" · "):
    """Wrap a 'a · b · c' list between items, never inside one."""
    lines, cur = [], ""
    for item in s.split(sep):
        cand = f"{cur}{sep}{item}" if cur else item
        if len(cand) > width and cur:
            lines.append(cur)
            cand = item
        cur = cand
    return lines + [cur]


# ---------------------------------------------------------------- half card
def card(no, name, private, desc, items, stack, word, link_hint):
    W, H, L, R = 640, 600, 56, 584
    b = [paper(20, 14, 600, 566)]
    head = f"No. {no:02d}"
    if private:
        b.append(f'<g class="r"{delay(.05)}>{t(L, 58, head, 14, MUTED, ls=3)}{lock(L + 92, 44, .85, MUTED)}'
                 f'{t(L + 112, 58, "PRIVATE REPO", 14, MUTED, ls=3)}</g>')
    else:
        b.append(f'<g class="r"{delay(.05)}>{t(L, 58, head, 14, MUTED, ls=3)}{t(L + 92, 58, "PUBLIC REPO", 14, MUTED, ls=3)}</g>')
    tsize = min(44, int(520 / (len(name) * .6)))  # .6 = Georgia bold advance, with margin
    b.append(f'<g class="r"{delay(.2)}>{t(L, 150, name, tsize, INK, weight="bold", family=SERIF)}</g>')
    for i, line in enumerate(textwrap.wrap(desc, 50)[:3]):
        b.append(f'<g class="r"{delay(.35 + i * .08)}>{t(L, 190 + i * 25, line, 18, INK, family=SERIF, italic=True)}</g>')
    b.append(rule(L, R, 262))
    for i, (k, v) in enumerate(items[:5]):
        b.append(leader(L, R, 298 + i * 31, k, v, 17, .6 + i * .15))
    b.append(rule(L, R, 446))
    b.append(f'<g class="r"{delay(1.4)}>{t(L, 476, "STACK", 14, RED, weight="bold", ls=2)}')
    for i, line in enumerate(wrap_items(stack, 44)[:2]):
        b.append(t(L + 74, 476 + i * 24, line, 16, INK))
    b.append("</g>")
    css = ""
    if private:
        b.append(f'<g class="r"{delay(1.5)}>{t(L, 543, "SOURCE", 14, RED, weight="bold", ls=2)}</g>')
        b.append(redaction(L + 76, 527, 150, 23, 1.7))
        b.append(f'<g class="r"{delay(1.9)}>{t(R, 543, link_hint, 15, MUTED, "end")}</g>')
    else:
        b.append(barcode(L, 520, 190, 32, name))
        lz, css = laser(L, 520, 190, 32)
        b.append(lz)
        b.append(f'<g class="r"{delay(1.6)}>{t(R - 30, 543, link_hint, 15, INK, "end", "bold", ls=2)}{arrow(R - 22, 538)}</g>')
    b.append(stamp(486, 84, word, 22, 2.1 if private else 1.9, rot=-7 if no % 2 else 6))
    return svg(W, H, "".join(b), css)


# ---------------------------------------------------------------- full-width PRS card
def prs_card():
    W, H = 1280, 560
    L, M, R = 64, 700, 1216
    b = [paper(20, 14, 1240, 526)]
    b.append(f'<g class="r"{delay(.05)}>{t(L, 64, "No. 00", 15, MUTED, ls=3)}{lock(L + 96, 49, .9, MUTED)}'
             f'{t(L + 118, 64, "PRIVATE REPO · CLIENT PROJECT", 15, MUTED, ls=3)}</g>')
    b.append(f'<g class="r"{delay(.2)}>{t(L, 150, "PRS backend", 60, INK, weight="bold", family=SERIF)}</g>')
    desc = ("Backend for a client's office portal, built phase by phase against acceptance gates. "
            "The client demo is done; next it goes live on the office's own server.")
    for i, line in enumerate(textwrap.wrap(desc, 52)):
        b.append(f'<g class="r"{delay(.35 + i * .08)}>{t(L, 198 + i * 30, line, 22, INK, family=SERIF, italic=True)}</g>')
    b.append(f'<g class="r"{delay(1.2)}>{t(L, 330, "STACK", 14, RED, weight="bold", ls=2)}'
             f'{t(L + 76, 330, "Go · SQLite · TLS 1.3 · RBAC", 17, INK)}'
             f'{t(L + 76, 356, "TypeScript · Playwright · Python tooling", 17, INK)}</g>')
    # timeline: build -> demo -> go-live (pulsing, next)
    nodes = [("PHASED BUILD", True), ("CLIENT DEMO", True), ("ON-SITE GO-LIVE", False)]
    xs = [L + 14, L + 270, L + 526]
    ty = 432
    b.append(f'<line x1="{xs[0]}" y1="{ty}" x2="{xs[1]}" y2="{ty}" stroke="{INK}" stroke-width="3" '
             f'stroke-dasharray="256" style="--len:256;animation-delay:1.5s" class="draw"/>')
    b.append(f'<line x1="{xs[1]}" y1="{ty}" x2="{xs[2]}" y2="{ty}" stroke="{RED}" stroke-width="3" '
             f'stroke-dasharray="8 7" class="r"{delay(1.9)}/>')
    for i, ((label, done), x) in enumerate(zip(nodes, xs)):
        d = 1.4 + i * .35
        if done:
            node = f'<circle cx="{x}" cy="{ty}" r="14" fill="{INK}"/>{check(x - 6, ty - 6, 1, PAPER)}'
        else:
            node = (f'<circle class="pulse" cx="{x}" cy="{ty}" r="14" fill="none" stroke="{RED}" stroke-width="3"/>'
                    f'<circle cx="{x}" cy="{ty}" r="14" fill="{PAPER}" stroke="{RED}" stroke-width="3"/>'
                    f'<circle class="blink" cx="{x}" cy="{ty}" r="5" fill="{RED}"/>')
        anchor = "start" if i == 0 else "middle"
        lx = x - 14 if i == 0 else x
        b.append(f'<g class="r"{delay(d)}>{node}{t(lx, ty + 42, label, 14, RED if not done else INK, anchor, "bold", ls=2)}'
                 f'{t(lx, ty + 62, "next" if not done else "done", 13, MUTED, anchor)}</g>')
    items = [("CLIENT DEMO", "COMPLETE"), ("ACCEPTANCE GATES", "32"), ("ACCESS ROLES", "6"),
             ("TRANSPORT", "TLS 1.3"), ("DATABASE", "SQLite, single writer"), ("COMMANDS", "atomic executor")]
    b.append(f'<line x1="{M - 30}" y1="110" x2="{M - 30}" y2="470" stroke="{RULE}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    for i, (k, v) in enumerate(items):
        b.append(leader(M, R, 200 + i * 38, k, v, 19, .6 + i * .15))
    b.append(rule(M, R, 430))
    b.append(f'<g class="r"{delay(1.6)}>{t(M, 470, "SOURCE", 14, RED, weight="bold", ls=2)}</g>')
    b.append(redaction(M + 82, 452, 210, 26, 1.8))
    b.append(f'<g class="r"{delay(2.0)}>{t(R, 470, "walkthrough on request", 15, MUTED, "end")}</g>')
    b.append(stamp(1090, 92, "SHIPPING", 30, 2.3, rot=-6))
    return svg(W, H, "".join(b))


# ---------------------------------------------------------------- section header strip
def header(num, title, sub, count):
    W, H = 1280, 128
    b = [paper(20, 10, 1240, 108, top=False)]
    b.append(f'<g class="r"{delay(.05)}>{t(64, 84, f"§{num:02d}", 50, RED, weight="bold", family=SERIF)}</g>')
    b.append(f'<g class="r"{delay(.2)}>{t(184, 66, title, 28, INK, weight="bold", ls=6)}</g>')
    tw = len(title) * 28 * CW + len(title) * 6
    b.append(f'<line class="draw" x1="184" y1="78" x2="{184 + tw:.0f}" y2="78" stroke="{RED}" stroke-width="3" '
             f'stroke-dasharray="{tw:.0f}" style="--len:{tw:.0f};animation-delay:.45s"/>')
    b.append(f'<g class="r"{delay(.6)}>{t(184, 102, sub, 16, MUTED, family=SERIF, italic=True)}</g>')
    b.append(f'<g class="r"{delay(.8)}>{t(1216, 66, count, 15, MUTED, "end", ls=3)}</g>')
    return svg(W, H, "".join(b))


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1280, 660
    b = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="22" fill="{DARK}"/>',
         '<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="3"/>'
         '<feColorMatrix type="saturate" values="0"/></filter>',
         f'<rect x="0" y="0" width="{W}" height="{H}" rx="22" filter="url(#grain)" opacity=".07"/>']
    L = 72
    b.append(f'<g class="r"{delay(.1)}>{t(L, 92, "FILE No. 0303  ·  AI / LLM ENGINEER  ·  UK", 15, DIM, ls=4)}</g>')
    b.append(f'<g class="r"{delay(.25)}>{t(L, 176, "Sai Santhosh", 70, CREAM, weight="bold", family=SERIF)}</g>')
    b.append(f'<g class="r"{delay(.4)}>{t(L, 250, "Bellam Ramesh", 70, CREAM, weight="bold", family=SERIF)}</g>')
    b.append(f'<g class="r"{delay(.9)}>{t(L, 336, "I build AI.", 36, CREAM, family=SERIF, italic=True)}</g>')
    b.append(f'<g class="r"{delay(1.5)}>{t(L, 390, "Then I trust it.", 36, CREAM, family=SERIF, italic=True)}</g>')
    b.append(f'<line class="draw" x1="{L - 4}" y1="378" x2="{L + 262}" y2="378" stroke="{RED}" stroke-width="5" '
             f'stroke-linecap="round" stroke-dasharray="266" style="--len:266;animation-delay:2.3s"/>')
    b.append(f'<g class="r"{delay(2.8)}><text x="{L}" y="444" font-size="36" fill="{CREAM}" font-family="{SERIF}" '
             f'font-style="italic">Then I make it <tspan fill="{RED}" font-weight="bold">show its work.</tspan></text></g>')
    # cursor rides as a tspan so it sits right after the text whatever the font's width
    b.append(f'<g class="r"{delay(3.4)}><text x="{L}" y="500" font-size="17" fill="{DIM}">'
             f'half AI engineer · half data analyst · all receipts <tspan class="caret" fill="{RED}">█</tspan></text></g>')
    # legend: how to read the cards below
    b.append(f'<g class="r"{delay(3.7)}>'
             f'<rect x="{L}" y="552" width="118" height="34" rx="5" fill="none" stroke="{RED}" stroke-width="2"/>'
             f'{t(L + 59, 575, "VERIFIED", 14, RED, "middle", "bold", ls=2)}'
             f'{t(L + 132, 575, "public repo, click to open", 14, DIM)}'
             f'<rect x="{L}" y="598" width="118" height="34" rx="5" fill="none" stroke="{RED}" stroke-width="2"/>'
             f'{t(L + 59, 621, "CLASSIFIED", 14, RED, "middle", "bold", ls=2)}'
             f'{t(L + 132, 621, "private repo, walkthrough on request", 14, DIM)}</g>')
    # printer
    b.append('<rect x="770" y="54" width="440" height="74" rx="14" fill="#26252A" stroke="#3A3940" stroke-width="2"/>')
    b.append(t(800, 90, "AUDIT-0303", 13, "#77736A", ls=3))
    b.append('<circle class="blink" cx="1178" cy="86" r="6" fill="#59D98E"/>')
    b.append('<rect x="796" y="114" width="388" height="8" rx="4" fill="#09090A"/>')
    # paper feeding out of the slot
    px, pw, py, ph = 810, 360, 120, 500
    b.append(f'<clipPath id="feed"><rect x="{px - 30}" y="{py}" width="{pw + 60}" height="{ph + 40}"/></clipPath>')
    pc = [paper(px, py, pw, ph, top=False)]
    cx = px + pw / 2
    pl, pr = px + 24, px + pw - 24
    pc.append(t(cx, py + 42, "AUDIT RECEIPT", 19, INK, "middle", "bold", ls=3))
    pc.append(t(cx, py + 64, "evidence over vibes", 13, MUTED, "middle"))
    pc.append(rule(pl, pr, py + 82))
    rows = [("CLAIM", '"it works"'), ("EVIDENCE", "REQUIRED")]
    for i, (k, v) in enumerate(rows):
        pc.append(leader(pl, pr, py + 110 + i * 26, k, v, 14, 0))
    pc.append(rule(pl, pr, py + 154))
    rows = [("AEPK heal vs recompute", "2.44x"), ("AEPK tests passing", "355+"),
            ("rural QA checks", "71/71"), ("PRS acceptance gates", "32"),
            ("prism on PyPI", "PUBLISHED"), ("private projects", "5, ask me")]
    for i, (k, v) in enumerate(rows):
        pc.append(leader(pl, pr, py + 182 + i * 26, k, v, 14, 0))
    pc.append(rule(pl, pr, py + 334))
    pc.append(leader(pl, pr, py + 364, "BLIND TRUST", "0.00", 17, 0, val_fill=RED, label_fill=INK))
    pc.append(barcode(px + 70, py + 392, 220, 36, "0303"))
    pc.append(t(cx, py + 458, "*** THANK YOU FOR VERIFYING ***", 12, MUTED, "middle"))
    css = (".feed{animation:feed 2.6s steps(26) .4s both}"
           f"@keyframes feed{{from{{transform:translateY(-{ph}px)}}to{{transform:none}}}}")
    b.append(f'<g clip-path="url(#feed)"><g class="feed">{"".join(pc)}</g></g>')
    b.append(stamp(cx + 40, py + 250, "SHOWN ITS WORK", 22, 3.3, rot=-12))
    return svg(W, H, "".join(b), css)


# ---------------------------------------------------------------- stack barcode
def stack_strip():
    W, H = 1280, 320
    tech = ["Python", "Go", "TypeScript", "Rust", "PyTorch", "FastAPI", "PostgreSQL",
            "SQLite", "Power BI", "Claude Code", "MCP", "GitHub Actions"]
    b = [paper(20, 14, 1240, 290)]
    b.append(f'<g class="r"{delay(.05)}>{t(64, 86, "Stack", 46, INK, weight="bold", family=SERIF)}'
             f'{t(64, 114, "scan to see what I build with", 16, MUTED, family=SERIF, italic=True)}'
             f'{t(1216, 70, "SKU 0303-STACK", 15, MUTED, "end", ls=3)}</g>')
    x0, x1, by, bh = 64, 1216, 140, 92
    widths = [len(s) * 16 * CW + 22 for s in tech]
    scale = (x1 - x0) / sum(widths)
    period = 5.0
    css = [f".lz{{animation:lz {period}s linear infinite alternate}}"
           f"@keyframes lz{{from{{transform:translateX(0)}}to{{transform:translateX({x1 - x0}px)}}}}"]
    cx = x0
    for i, (name, w) in enumerate(zip(tech, widths)):
        w *= scale
        mid = cx + w / 2
        f = (mid - x0) / (x1 - x0) * 50  # % of the there-and-back cycle when the laser passes
        a, c = f, 100 - f
        css.append(f".k{i}{{animation:k{i} {period * 2}s linear infinite}}"
                   f"@keyframes k{i}{{0%,{max(a - 4, 0):.1f}%,{a + 4:.1f}%,{c - 4:.1f}%,{min(c + 4, 100):.1f}%,100%{{fill:{INK}}}"
                   f"{a:.1f}%,{c:.1f}%{{fill:{RED}}}}}")
        b.append(f'<g class="k{i}" fill="{INK}">{barcode(cx + 6, by, w - 12, bh, name, fill="inherit")}'
                 f'{t(mid, by + bh + 32, name, 16, "inherit", "middle", "bold")}</g>')
        cx += w
    lz, _ = laser(x0, by, x1 - x0, bh)
    b.append(lz)
    return svg(W, H, "".join(b), "".join(css))


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1280, 280
    b = [paper(20, 14, 1240, 246, bottom=False)]
    b.append(f'<g class="r"{delay(.1)}>{t(640, 96, "Thank you for reading.", 42, INK, "middle", family=SERIF, italic=True)}</g>')
    b.append(f'<g class="r"{delay(.3)}>{t(640, 130, "CUSTOMER COPY  ·  KEEP FOR YOUR RECORDS", 14, MUTED, "middle", ls=3)}</g>')
    b.append(rule(64, 1216, 156))
    b.append(f'<g class="r"{delay(.5)}>{t(640, 196, "TALK TO ME   " + LINKEDIN, 20, INK, "middle", "bold", ls=1)}</g>')
    b.append(barcode(540, 214, 200, 30, LINKEDIN))
    return svg(W, H, "".join(b))


CARDS = {
    "prism": (1, "prism", False,
              "Reasoning preflight for AI harnesses. Picks the perspectives a task needs, then measures where a model's answers contradict each other.",
              [("RUNS ON", "local CPU, offline"), ("MEASURES", "contradictions"), ("TRUTH CLAIMED", "none, by design"),
               ("PUBLISHED", "PyPI 0.1.0"), ("INTERFACES", "CLI + MCP server")],
              "Python · MCP · local encoders · GitHub Actions · CodeQL", "VERIFIED", "OPEN REPO"),
    "vccf": (2, "VCCF", True,
             "Verified Code Context Fabric: the smallest checked context an AI coding agent needs for a task, with provenance and freshness tracked.",
             [("CONTEXT", "verified task packs"), ("TRACKS", "provenance, freshness"), ("RUNTIMES", "Win · Linux · macOS"),
              ("ARCH", "x64 + arm64"), ("PACKAGED", "npm")],
             "Python · JavaScript / npm · native builds · GitHub Actions", "CLASSIFIED", "walkthrough on request"),
    "aepk": (3, "AEPK-Paging", False,
             "Self-healing KV cache for transformers. Reed-Solomon parity repairs silent cache corruption mid-generation, bit-exactly.",
             [("HEAL", "67 ms"), ("RECOMPUTE", "164 ms"), ("SPEED-UP", "2.44x"),
              ("PARITY OVERHEAD", "25%"), ("TESTS", "355+ passing")],
             "Python · PyTorch · Qwen · TinyLlama · RTX 3050 (4 GB)", "VERIFIED", "OPEN REPO"),
    "swarm": (4, "AI Swarm Firewall", True,
              "Five-layer design for a firewall where a swarm of detectors votes on every packet at 1 GbE line rate.",
              [("LINE RATE", "1 GbE"), ("DECISION BUDGET", "672 ns / packet"), ("QUORUM SAFETY", "proved"),
               ("LAYERS VERIFIED", "5 / 5 in model"), ("HARDWARE", "next lab gate")],
              "Python reference model · systems design · formal equations", "CLASSIFIED", "walkthrough on request"),
    "cvforge": (5, "cv-forge", False,
                "Scores a CV against one job description, and refuses to invent experience that isn't there.",
                [("SCORES", "2, never blended"), ("PARSER GATES", "12"), ("REGRESSION CHECK", "between versions"),
                 ("CONSISTENCY", "across applications"), ("FABRICATION", "refused")],
                "Python · PyYAML · PyMuPDF · GitHub Actions", "VERIFIED", "OPEN REPO"),
    "edr": (6, "enterprise-deep-research", False,
            "Agent skill for Claude Code and Antigravity that writes, then audits, a full research dossier.",
            [("LAYERS", "6, dependency-ordered"), ("LENGTH", "~42,500 words"), ("SELF-AUDIT", "10 weighted metrics"),
             ("HUMAN GATES", "2"), ("EXPORT", "Markdown -> Word")],
            "Python · python-docx · Claude Code · Antigravity", "VERIFIED", "OPEN REPO"),
    "vigilu": (7, "VigilU", True,
               "SaaS backend that runs auth, subscriptions and ML inference behind one API.",
               [("AUTH", "Supabase JWT + RBAC"), ("BILLING", "Stripe webhooks"), ("ML", "sentence-transformers"),
                ("ML FALLBACK", "automatic"), ("CACHE", "Redis, TTL")],
               "Python · FastAPI · PostgreSQL · SQLAlchemy · Redis · Sentry · Docker", "CLASSIFIED", "walkthrough on request"),
    "epx": (8, "EPX", True,
            "An encrypted byte container stored as lossless pixels, bound to the device's hardware key.",
            [("STORAGE", "lossless RGB8 PNG"), ("KEYS", "TPM 2.0 / Windows Hello"), ("CIPHERS", "hybrid post-quantum"),
             ("RECOVERY", "2-of-3 shares"), ("ASSURANCE", "131 probes")],
            "Rust · Python · TPM 2.0 · Windows Hello", "IN PROGRESS", "walkthrough on request"),
    "dustpan": (9, "DUSTPAN", False,
                "Finds duplicate and unused measures in Power BI estates, and never deletes anything itself.",
                [("INPUT", "Power BI projects"), ("DAX", "normalised"), ("EDGE CASES", "80"),
                 ("CI", "Linux + Windows"), ("BUILDS", "reproducible")],
                "Python · DAX · Power BI · GitHub Actions", "VERIFIED", "OPEN REPO"),
    "rural": (10, "rural-financial-access-scotland", False,
              "Geospatial ML to find rural Scottish areas with weak access to banks, ATMs and post offices.",
              [("DATA ZONES", "7,392"), ("QA CHECKS", "71 / 71 pass"), ("DASHBOARD", "4 Power BI pages"),
               ("METHODS", "geospatial + ML"), ("SCENARIOS", "simulated")],
              "Python · geospatial analysis · machine learning · Power BI", "VERIFIED", "OPEN REPO"),
    "uksme": (11, "uk-sme-regex-data-quality-pipeline", False,
              "Local-first pipeline that cleans messy UK SME CSV exports and quarantines the bad rows.",
              [("CLEANING", "regex"), ("BAD ROWS", "quarantined"), ("FAILURES", "named reasons"),
               ("COUNTS", "reconciled"), ("SCORECARD", "Streamlit")],
              "Python · pytest · Streamlit", "VERIFIED", "OPEN REPO"),
}

HEADERS = {
    "shipping": (1, "NOW SHIPPING", "live work, heading on-site", "ITEMS 01  ·  1 PRIVATE"),
    "ai": (2, "AI RELIABILITY", "tools that make models prove themselves", "ITEMS 04  ·  2 PRIVATE"),
    "agents": (3, "AGENTS & LLM TOOLING", "skills and scorers built on top of LLMs", "ITEMS 02"),
    "backends": (4, "SECURE BACKENDS", "the systems that put AI in front of users", "ITEMS 02  ·  2 PRIVATE"),
    "data": (5, "DATA & ANALYTICS", "the analyst half", "ITEMS 03"),
}


def build():
    OUT.mkdir(exist_ok=True)
    files = {"hero.svg": hero(), "card-prs.svg": prs_card(), "stack.svg": stack_strip(), "footer.svg": footer()}
    files.update({f"card-{k}.svg": card(*v) for k, v in CARDS.items()})
    files.update({f"h-{k}.svg": header(*v) for k, v in HEADERS.items()})
    for name, body in files.items():
        (OUT / name).write_bytes(body.encode("utf-8"))
    return files


if __name__ == "__main__":
    import xml.dom.minidom
    assert wrap_items("a · bb · ccc", 6) == ["a · bb", "ccc"]
    assert wrap_items("Python · pytest · Streamlit", 44) == ["Python · pytest · Streamlit"]
    built = build()
    for name, body in built.items():
        xml.dom.minidom.parseString(body.encode("utf-8"))  # every file must be well-formed XML
    assert len(built) == 4 + len(CARDS) + len(HEADERS)
    print(f"built {len(built)} svgs, all well-formed")

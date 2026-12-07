"""Generate Mark Lorenz Barangan's GitHub profile assets (animated SVGs).

One design system for every card:
  ink background, viewfinder corner brackets, mono labels, teal / amber / red / green signals.
Every animation is CSS-only (works inside GitHub's <img> rendering), loops, and honors
prefers-reduced-motion by falling back to a meaningful static frame.
"""
from __future__ import annotations
import os
from xml.sax.saxutils import escape as esc

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- design tokens
INK0, INK1, INK2 = "#07090E", "#0B0F17", "#111827"
LINE = "#1E2937"
TXT, TXT2, MUTED = "#E6EDF3", "#9AA7B8", "#5B6779"
TEAL, CYAN, AMBER, RED, GREEN, VIOLET = "#2DD4BF", "#38BDF8", "#F59E0B", "#F43F5E", "#22C55E", "#A78BFA"
SANS = "'Segoe UI', Inter, -apple-system, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'SF Mono', Menlo, monospace"
MONO_W = 0.6  # advance width of a monospace glyph, in em


class Anim:
    """Collects per-element keyframes on one shared loop."""

    def __init__(self, cycle: float):
        self.cycle = cycle
        self.css: list[str] = []
        self.n = 0

    def _pct(self, t: float) -> str:
        return f"{max(0.0, min(100.0, t / self.cycle * 100)):.3f}%"

    def show(self, on: float, off: float | None = None, fade: float = 0.35, static: bool = True) -> str:
        """Opacity window [on, off]. `static` = visible when motion is reduced."""
        off = self.cycle - 0.6 if off is None else off
        self.n += 1
        k = f"o{self.n}"
        p = self._pct
        self.css.append(
            f"@keyframes {k}{{0%,{p(on)}{{opacity:0}}{p(on + fade)},{p(off)}{{opacity:1}}{p(off + fade)},100%{{opacity:0}}}}"
            f".{k}{{opacity:{1 if static else 0};animation:{k} {self.cycle}s linear infinite}}"
        )
        return k

    def move(self, stops: list[tuple[float, float, float, float]], static_xy=(0, 0)) -> str:
        """Translate through (t, x, y, opacity) stops."""
        self.n += 1
        k = f"m{self.n}"
        frames = "".join(
            f"{self._pct(t)}{{transform:translate({x}px,{y}px);opacity:{o}}}" for t, x, y, o in stops
        )
        if stops[0][0] > 0:
            t, x, y, o = stops[0]
            hold = self._pct(max(0.0, t - 0.02))
            frames = f"0%,{hold}{{transform:translate({x}px,{y}px);opacity:0}}" + frames
        if stops[-1][0] < self.cycle:
            t, x, y, o = stops[-1]
            frames += f"100%{{transform:translate({x}px,{y}px);opacity:0}}"
        sx, sy = static_xy
        self.css.append(
            f"@keyframes {k}{{{frames}}}"
            f".{k}{{opacity:0;transform:translate({sx}px,{sy}px);animation:{k} {self.cycle}s linear infinite}}"
        )
        return k

    def grow(self, on: float, dur: float, off: float | None = None) -> str:
        """scaleX from the left edge, 0 -> 1."""
        off = self.cycle - 0.6 if off is None else off
        self.n += 1
        k = f"g{self.n}"
        p = self._pct
        self.css.append(
            f"@keyframes {k}{{0%,{p(on)}{{transform:scaleX(0)}}{p(on + dur)},{p(off)}{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}"
            f".{k}{{transform-box:fill-box;transform-origin:0 50%;animation:{k} {self.cycle}s cubic-bezier(.2,.7,.2,1) infinite}}"
        )
        return k

    def style(self, extra: str = "") -> str:
        return (
            "<style>"
            + "".join(self.css)
            + extra
            + "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
            + "</style>"
        )


def text(x, y, s, size=14, fill=TXT, family=SANS, weight=400, anchor="start", cls="", spacing=0, extra=""):
    c = f' class="{cls}"' if cls else ""
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{ls}{c}{extra}>{esc(s)}</text>'
    )


def mono_w(s: str, size: float) -> float:
    return len(s) * size * MONO_W


def chip(x, y, label, color=TEAL, size=12, cls="", filled=False, pad=10, h=24):
    w = mono_w(label, size) + 2 * pad
    c = f' class="{cls}"' if cls else ""
    bg = f'fill="{color}" fill-opacity="0.12"' if filled else f'fill="{INK2}"'
    return (
        f'<g{c}><rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" {bg} stroke="{color}" stroke-opacity="0.55"/>'
        + text(x + pad, y + h / 2 + size * 0.36, label, size, color, MONO)
        + "</g>"
    ), w


def frame(w, h, label, right_label="", glow=(0.85, 0.2), glow_color=TEAL, title="", desc=""):
    """Card background, grid, viewfinder corners and the mono header label."""
    gx, gy = glow
    b = 16  # bracket length
    i = 12  # bracket inset
    corners = "".join(
        f'<path d="M{x0} {y0 + sy * b} V{y0} H{x0 + sx * b}" fill="none" stroke="{TEAL}" stroke-opacity=".55" stroke-width="1.5"/>'
        for x0, y0, sx, sy in [(i, i, 1, 1), (w - i, i, -1, 1), (i, h - i, 1, -1), (w - i, h - i, -1, -1)]
    )
    head = ""
    if label:
        head = (
            f'<rect x="28" y="29" width="7" height="7" fill="{TEAL}"/>'
            + text(43, 38, label, 12.5, TEAL, MONO, 600, spacing=1.6)
        )
    if right_label:
        head += text(w - 28, 38, right_label, 12.5, MUTED, MONO, anchor="end", spacing=0.4)
    return f"""<title>{esc(title)}</title><desc>{esc(desc)}</desc>
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK1}"/><stop offset="1" stop-color="{INK0}"/></linearGradient>
 <radialGradient id="glow" cx="{gx}" cy="{gy}" r="0.65"><stop offset="0" stop-color="{glow_color}" stop-opacity=".13"/><stop offset="1" stop-color="{glow_color}" stop-opacity="0"/></radialGradient>
 <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#FFFFFF" stroke-opacity=".035"/></pattern>
 <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>
<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>
<rect width="{w}" height="{h}" rx="16" fill="url(#grid)"/>
<rect width="{w}" height="{h}" rx="16" fill="url(#glow)"/>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="15.5" fill="none" stroke="{LINE}"/>
{corners}{head}"""


def svg(w, h, body, style):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-labelledby="t d">{style}{body}</svg>'
    ).replace("<title>", '<title id="t">').replace("<desc>", '<desc id="d">')


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print(f"{name:28} {len(content.encode()) / 1024:6.1f} KB")


# ===================================================================== HERO
def hero():
    W, H = 860, 270
    a = Anim(10)
    statement = "I build it, then I try to break it."
    sw = mono_w(statement, 17)
    # name reveal: a clip rect that grows, plus a scan beam riding its edge
    css = (
        "@keyframes ring{to{transform:rotate(360deg)}}"
        ".ring{transform-box:fill-box;transform-origin:50% 50%;animation:ring 14s linear infinite}"
        "@keyframes sweep{to{transform:rotate(360deg)}}"
        ".sweep{transform-box:view-box;transform-origin:110px 128px;animation:sweep 4s linear infinite}"
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:blink 1s step-end infinite}"
        "@keyframes pulse{0%{r:4;opacity:1}70%{r:11;opacity:0}100%{r:11;opacity:0}}.pulse{animation:pulse 2s ease-out infinite}"
        "@keyframes reveal{0%{transform:scaleX(0)}38%,100%{transform:scaleX(1)}}"
        ".rev{transform-box:fill-box;transform-origin:0 50%;animation:reveal 10s cubic-bezier(.65,0,.35,1) infinite}"
        "@keyframes beam{0%{transform:translateX(0);opacity:0}4%{opacity:1}38%{transform:translateX(560px);opacity:1}44%,100%{transform:translateX(560px);opacity:0}}"
        ".beam{animation:beam 10s cubic-bezier(.65,0,.35,1) infinite}"
        "@keyframes type{0%,40%{transform:scaleX(0)}68%,100%{transform:scaleX(1)}}"
        ".type{transform-box:fill-box;transform-origin:0 50%;animation:type 10s steps(36) infinite}"
        f"@keyframes curmove{{0%,40%{{transform:translateX(0)}}68%,100%{{transform:translateX({sw:.1f}px)}}}}"
        f".curmove{{transform:translateX({sw:.1f}px);animation:curmove 10s steps(36) infinite}}"
    )
    body = frame(W, H, "", glow=(0.92, 0.1), title="Mark Lorenz Barangan",
                 desc="Application security and full-stack development. I build it, then I try to break it. Cebu, Philippines.")
    # emblem: monogram tile + rotating dashed ring + radar sweep
    body += f"""
<g>
 <circle cx="110" cy="128" r="62" fill="none" stroke="{TEAL}" stroke-opacity=".25" stroke-dasharray="3 7" class="ring"/>
 <circle cx="110" cy="128" r="50" fill="{INK2}" stroke="{LINE}"/>
 <path d="M110 128 L110 78 A50 50 0 0 1 153.3 103 Z" fill="{TEAL}" fill-opacity=".14" class="sweep"/>
 <circle cx="110" cy="128" r="50" fill="none" stroke="{TEAL}" stroke-opacity=".6"/>
 {text(110, 141, "l9", 38, TXT, MONO, 700, "middle")}
 <circle cx="136" cy="100" r="3" fill="{GREEN}"/>
</g>"""
    # name with reveal
    body += f"""
<defs><clipPath id="nameclip"><rect x="200" y="62" width="600" height="58" class="rev"/></clipPath></defs>
<g clip-path="url(#nameclip)">{text(206, 108, "Mark Lorenz Barangan", 44, TXT, SANS, 700)}</g>
<g class="beam"><rect x="200" y="58" width="2" height="66" fill="{TEAL}"/><rect x="196" y="58" width="10" height="66" fill="{TEAL}" opacity=".35" filter="url(#soft)"/></g>
{text(207, 142, "APPLICATION SECURITY  ·  FULL-STACK DEVELOPMENT", 13, TEAL, MONO, 600, spacing=1.8)}
<defs><clipPath id="typeclip"><rect x="207" y="158" width="{sw + 4:.1f}" height="26" class="type"/></clipPath></defs>
<g clip-path="url(#typeclip)">{text(207, 177, statement, 17, TXT2, MONO)}</g>
<g class="curmove"><rect x="209" y="162" width="9" height="19" fill="{TEAL}" class="cur"/></g>
"""
    # status chips
    x = 207
    y = 205
    status = "Open to security internships · Cebu / remote"
    w_status = mono_w(status, 12) + 46
    body += f"""
<g><rect x="{x}" y="{y}" width="{w_status:.1f}" height="28" rx="14" fill="{GREEN}" fill-opacity=".10" stroke="{GREEN}" stroke-opacity=".55"/>
<circle cx="{x + 16}" cy="{y + 14}" r="4" fill="{GREEN}"/><circle cx="{x + 16}" cy="{y + 14}" r="4" fill="none" stroke="{GREEN}" class="pulse"/>
{text(x + 28, y + 18.5, status, 12, GREEN, MONO)}</g>"""
    x += w_status + 10
    c, cw = chip(x, y + 2, "Cebu, PH", TXT2, 12)
    body += c
    x += cw + 10
    c, cw = chip(x, y + 2, "CIT-U · BSIT '27", TXT2, 12)
    body += c
    save("hero.svg", svg(W, H, body, a.style(css)))


# ================================================================ CASE FILE
def case_file():
    W, H = 860, 350
    a = Anim(16)
    n = 44
    x0, x1, y = 60, 800, 168
    step = (x1 - x0) / (n - 1)
    xs = [x0 + i * step for i in range(n)]
    stop_i, key_i = 15, 37
    t_scan0, t_scan1 = 0.5, 3.0
    t_re0, t_re1 = 6.2, 10.2
    t_hit = t_re0 + key_i / (n - 1) * (t_re1 - t_re0)
    t_fix = 12.2

    body = frame(W, H, "CASE FILE 01  ·  PRE-LAUNCH SECURITY REVIEW", "client production site  ·  2026",
                 glow=(0.9, 0.95), glow_color=AMBER,
                 title="Case file: the scanner said clean, but it had stopped at commit 16",
                 desc="A secrets scan reported no leaks but had silently stopped after 16 commits. A full re-scan of every stored Git object found a hard-coded API key in old server code. The key was rotated, rate limiting was verified at 429 after 300 API requests per 15 minutes, and production dependencies had 0 known vulnerabilities.")
    body += text(28, 82, "The scanner said “clean.” It had stopped at commit 16.", 23, TXT, SANS, 700)
    # timeline labels
    body += text(x0 - 4, y + 32, "HEAD · newest", 11, MUTED, MONO)
    body += text(x1 + 4, y + 32, "first commit", 11, MUTED, MONO, anchor="end")
    body += f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-width="2"/>'
    # base dots
    body += "".join(f'<circle cx="{x:.1f}" cy="{y}" r="4.5" fill="#263040"/>' for x in xs)
    # first scan: teal, dots 0..15
    for i in range(stop_i + 1):
        t = t_scan0 + i / stop_i * (t_scan1 - t_scan0)
        k = a.show(t, fade=0.12)
        body += f'<circle cx="{xs[i]:.1f}" cy="{y}" r="4.5" fill="{TEAL}" class="{k}"/>'
    # rescan: amber rings on every dot
    for i in range(n):
        t = t_re0 + i / (n - 1) * (t_re1 - t_re0)
        k = a.show(t, fade=0.12)
        body += f'<circle cx="{xs[i]:.1f}" cy="{y}" r="8" fill="none" stroke="{AMBER}" stroke-opacity=".7" class="{k}"/>'
    # scanner heads
    m1 = a.move([(t_scan0, 0, 0, 1), (t_scan1, xs[stop_i] - x0, 0, 1), (t_scan1 + 0.5, xs[stop_i] - x0, 0, 0)])
    body += f'<g class="{m1}"><rect x="{x0 - 1}" y="{y - 20}" width="2" height="40" fill="{TEAL}"/><rect x="{x0 - 5}" y="{y - 20}" width="10" height="40" fill="{TEAL}" opacity=".35" filter="url(#soft)"/></g>'
    m2 = a.move([(t_re0, 0, 0, 1), (t_re1, x1 - x0, 0, 1), (t_re1 + 0.5, x1 - x0, 0, 0)])
    body += f'<g class="{m2}"><rect x="{x0 - 1}" y="{y - 20}" width="2" height="40" fill="{AMBER}"/><rect x="{x0 - 5}" y="{y - 20}" width="10" height="40" fill="{AMBER}" opacity=".35" filter="url(#soft)"/></g>'
    # stop marker at commit 16
    k = a.show(t_scan1 + 0.3)
    body += f'<g class="{k}"><line x1="{xs[stop_i] + step/2:.1f}" y1="{y - 16}" x2="{xs[stop_i] + step/2:.1f}" y2="{y + 16}" stroke="{AMBER}" stroke-dasharray="3 3"/>{text(xs[stop_i] + step/2, y + 32, "scan stopped · 16", 11, AMBER, MONO, anchor="middle")}</g>'
    # finding -> fix
    kx = xs[key_i]
    k_red = a.show(t_hit, t_fix, fade=0.15, static=False)
    body += f'<g class="{k_red}"><circle cx="{kx:.1f}" cy="{y}" r="6.5" fill="{RED}"/><circle cx="{kx:.1f}" cy="{y}" r="13" fill="none" stroke="{RED}" stroke-opacity=".6"/></g>'
    k_green = a.show(t_fix)
    body += f'<circle cx="{kx:.1f}" cy="{y}" r="6.5" fill="{GREEN}" class="{k_green}"/>'
    lbl_key = "hard-coded API key"
    lw = mono_w(lbl_key, 11.5) + 20
    k_pill_r = a.show(t_hit + 0.2, t_fix, fade=0.2, static=False)
    body += f'<g class="{k_pill_r}"><rect x="{kx - lw/2:.1f}" y="{y - 52}" width="{lw:.1f}" height="22" rx="11" fill="{RED}" fill-opacity=".14" stroke="{RED}" stroke-opacity=".7"/>{text(kx, y - 37, lbl_key, 11.5, RED, MONO, anchor="middle")}</g>'
    lbl_ok = "key rotated ✓"
    lw2 = mono_w(lbl_ok, 11.5) + 20
    k_pill_g = a.show(t_fix + 0.1)
    body += f'<g class="{k_pill_g}"><rect x="{kx - lw2/2:.1f}" y="{y - 52}" width="{lw2:.1f}" height="22" rx="11" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".7"/>{text(kx, y - 37, lbl_ok, 11.5, GREEN, MONO, anchor="middle")}</g>'
    # log lines
    log = [
        (t_scan1 + 0.2, TEAL, "›", "secrets scan reports: no leaks found ✓"),
        (t_scan1 + 1.6, AMBER, "›", "but the history is longer: git log crashed and the scan stopped silently"),
        (t_hit + 0.6, RED, "›", "re-scan of every stored object: hard-coded API key in old server code"),
        (t_fix + 0.4, GREEN, "›", "key rotated · rate limit verified (429 after 300 req / 15 min) · 0 vulnerable prod deps"),
    ]
    ly = 236
    for t, col, sym, msg in log:
        k = a.show(t)
        body += f'<g class="{k}">{text(28, ly, sym, 13, col, MONO, 700)}{text(46, ly, msg, 13, TXT2 if col != RED else TXT, MONO)}</g>'
        ly += 24
    body += text(28, 333, "tools: gitleaks · direct git-object scan · npm audit · rate-limit test on a local copy", 11, MUTED, MONO)
    save("case-file.svg", svg(W, H, body, a.style()))


# ============================================================ PROJECT CARDS
CW, CH = 600, 360


def card_head(label, title, subtitle):
    return text(28, 86, title, 30, TXT, SANS, 700) + text(28, 112, subtitle, 15, TXT2, SANS)


def footer_pill(label, color=TEAL):
    w = mono_w(label, 13) + 26
    return (
        f'<rect x="28" y="{CH - 52}" width="{w:.1f}" height="30" rx="15" fill="{color}" fill-opacity=".09" stroke="{color}" stroke-opacity=".5"/>'
        + text(41, CH - 32.5, label, 13, color, MONO)
    )


def card_securcoach():
    a = Anim(10)
    body = frame(CW, CH, "02  ·  AI SECURITY", "red-teamed", glow=(0.95, 0.1),
                 title="SecurCoach AI: red-teaming my own prompt-injection filter",
                 desc="Filter v1 caught 5 of 22 known attacks; v2 caught 21 of 22 known attacks but only 4 of 20 unseen ones. The agent may call only one read-only tool, which limits an injection's blast radius.")
    body += card_head("", "SecurCoach AI", "AI security coach, red-teamed by its author")
    rows = [("v1 · known attacks", 5, 22, RED), ("v2 · known attacks", 21, 22, TEAL), ("v2 · unseen attacks", 4, 20, AMBER)]
    y = 146
    for i, (lbl, num, den, col) in enumerate(rows):
        body += text(28, y, lbl, 14, TXT2, MONO)
        body += text(392, y, f"{num}/{den}", 15, col, MONO, 700, "end")
        body += f'<rect x="28" y="{y + 9}" width="364" height="9" rx="4.5" fill="{INK2}" stroke="{LINE}"/>'
        g = a.grow(0.4 + i * 0.9, 1.2)
        body += f'<rect x="28" y="{y + 9}" width="{364 * num / den:.1f}" height="9" rx="4.5" fill="{col}" class="{g}"/>'
        y += 48
    k = a.show(3.6)
    body += f'<g class="{k}">{text(28, 294, "pattern matching overfits to known phrasings", 13.5, AMBER, MONO)}</g>'
    # blast radius diagram
    bx = 428
    body += f'<rect x="{bx}" y="138" width="144" height="34" rx="8" fill="{INK2}" stroke="{TXT2}" stroke-opacity=".5"/>' + text(bx + 72, 160, "agent", 14, TXT, MONO, 600, "middle")
    body += f'<rect x="{bx}" y="206" width="144" height="34" rx="8" fill="{GREEN}" fill-opacity=".1" stroke="{GREEN}" stroke-opacity=".7"/>' + text(bx + 72, 228, "search_docs ✓", 13, GREEN, MONO, anchor="middle")
    body += f'<rect x="{bx}" y="262" width="144" height="34" rx="8" fill="{RED}" fill-opacity=".06" stroke="{RED}" stroke-opacity=".6" stroke-dasharray="4 3"/>' + text(bx + 72, 284, "any other tool ✕", 13, RED, MONO, anchor="middle")
    body += f'<line x1="{bx + 72}" y1="172" x2="{bx + 72}" y2="206" stroke="{GREEN}" stroke-opacity=".5"/>'
    body += text(bx + 72, 197, "read-only", 11.5, MUTED, MONO, anchor="middle", extra=' dx="42"')
    # packets: allowed one passes, blocked one bounces
    for j in range(2):
        m = a.move([(1 + j * 4, bx + 72, 176, 1), (2 + j * 4, bx + 72, 204, 1), (2.3 + j * 4, bx + 72, 204, 0)])
        body += f'<circle cx="0" cy="0" r="4" fill="{GREEN}" class="{m}"/>'
        m = a.move([(2.6 + j * 4, bx + 140, 176, 1), (3.4 + j * 4, bx + 140, 256, 1), (3.8 + j * 4, bx + 140, 232, 0)])
        body += f'<circle cx="0" cy="0" r="4" fill="{RED}" class="{m}"/>'
    body += footer_pill("filter = one layer · tool scoping limits the blast radius")
    save("card-securcoach.svg", svg(CW, CH, body, a.style()))


def card_launchup():
    a = Anim(12)
    body = frame(CW, CH, "03  ·  ACCESS CONTROL", "capstone · 5-person team", glow=(0.1, 0.95), glow_color=CYAN,
                 title="LaunchUp: broken access control, fixed",
                 desc="An unauthenticated API endpoint exposed the system's internal map. Server-side JWT and Manager-role guards were added, not just UI gating, and other users now get a 404.")
    body += card_head("", "LaunchUp", "AI startup-readiness platform · broken access control, fixed")
    y = 220
    # nodes
    body += f'<rect x="28" y="{y - 24}" width="132" height="48" rx="10" fill="{INK2}" stroke="{TXT2}" stroke-opacity=".5"/>' + text(94, y - 3, "anonymous", 14, TXT, MONO, 600, "middle") + text(94, y + 15, "request", 12.5, MUTED, MONO, anchor="middle")
    body += f'<rect x="404" y="{y - 40}" width="168" height="80" rx="10" fill="{INK2}" stroke="{LINE}"/>' + text(488, y - 14, "GET /design/status", 13, TXT, MONO, 600, "middle")
    body += text(488, y + 7, "files · tables", 12, MUTED, MONO, anchor="middle") + text(488, y + 24, "db status", 12, MUTED, MONO, anchor="middle")
    body += f'<line x1="160" y1="{y}" x2="404" y2="{y}" stroke="{LINE}" stroke-width="2" stroke-dasharray="2 6"/>'
    # before: packets reach endpoint -> exposed
    for j in range(2):
        m = a.move([(0.3 + j * 1.4, 166, y, 1), (1.5 + j * 1.4, 398, y, 1), (1.7 + j * 1.4, 398, y, 0)])
        body += f'<circle r="5" fill="{RED}" class="{m}"/>'
    k = a.show(1.5, 4.6, static=False)
    body += f'<g class="{k}"><rect x="404" y="{y - 40}" width="168" height="80" rx="10" fill="none" stroke="{RED}" stroke-width="1.5"/>{text(488, y + 60, "exposed to anyone", 13, RED, MONO, anchor="middle")}</g>'
    # guard appears
    k = a.show(4.8)
    body += f"""<g class="{k}"><path d="M282 {y-38} l26 10 v20 c0 18 -12 28 -26 34 c-14 -6 -26 -16 -26 -34 v-20 z" fill="{TEAL}" fill-opacity=".12" stroke="{TEAL}" stroke-width="1.5"/>
{text(282, y + 5, "✓", 16, TEAL, MONO, 700, "middle")}{text(282, y + 60, "JWT + Manager role", 13, TEAL, MONO, anchor="middle")}</g>"""
    k = a.show(5.0)
    body += f'<g class="{k}"><rect x="404" y="{y - 40}" width="168" height="80" rx="10" fill="none" stroke="{GREEN}" stroke-opacity=".7" stroke-width="1.5"/>{text(488, y + 60, "server-side guard", 13, GREEN, MONO, anchor="middle")}</g>'
    # after: packets stop at guard, 404
    for j in range(3):
        t0 = 5.6 + j * 1.9
        m = a.move([(t0, 166, y, 1), (t0 + 0.9, 248, y, 1), (t0 + 1.1, 238, y, 0)])
        body += f'<circle r="5" fill="{TXT2}" class="{m}"/>'
        k = a.show(t0 + 0.9, t0 + 1.7, fade=0.15, static=(j == 0))
        body += f'<g class="{k}">{text(214, y - 14, "404", 15, AMBER, MONO, 700, "middle")}</g>'
    body += footer_pill("guards on the server, not just the UI · 404 for everyone else")
    save("card-launchup.svg", svg(CW, CH, body, a.style()))


def card_kapwafi():
    import math
    a = Anim(10)
    body = frame(CW, CH, "04  ·  SMART CONTRACT", "Stellar testnet · solo build", glow=(0.2, 0.9), glow_color=VIOLET,
                 title="KapwaFi: Grameen-style group lending on Stellar",
                 desc="Groups of 4 to 8 members pool mock USDC into an on-chain treasury and build portable reputation; peer vouching replaces collateral. The contract requires authorization on every state change. Demo Day finalist at the APAC Stellar Hackathon.")
    body += card_head("", "KapwaFi", "Grameen-style group lending on Stellar")
    cx, cy, rx, ry = 170, 212, 120, 58
    members = 6
    pts = [(cx + rx * math.cos(2 * math.pi * i / members - math.pi / 2), cy + ry * math.sin(2 * math.pi * i / members - math.pi / 2)) for i in range(members)]
    # vouch arcs
    for i in range(members):
        x1_, y1_ = pts[i]
        x2_, y2_ = pts[(i + 1) % members]
        k = a.show(0.6 + i * 0.5)
        body += f'<line x1="{x1_:.1f}" y1="{y1_:.1f}" x2="{x2_:.1f}" y2="{y2_:.1f}" stroke="{VIOLET}" stroke-opacity=".55" stroke-dasharray="3 4" class="{k}"/>'
    for x, yy in pts:
        body += f'<line x1="{x:.1f}" y1="{yy:.1f}" x2="{cx}" y2="{cy}" stroke="{LINE}"/>'
    # contributions flowing to the pool
    for i, (x, yy) in enumerate(pts):
        t0 = 0.3 + i * 0.45
        for rep in range(2):
            t = t0 + rep * 4.5
            m = a.move([(t, x, yy, 1), (t + 1.1, cx, cy, 1), (t + 1.3, cx, cy, 0)])
            body += f'<circle r="3.5" fill="{TEAL}" class="{m}"/>'
    for x, yy in pts:
        body += f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="11" fill="{INK2}" stroke="{VIOLET}" stroke-opacity=".8"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="30" fill="{INK2}" stroke="{TEAL}" stroke-width="1.5"/>' + text(cx, cy - 1, "pool", 14, TXT, MONO, 600, "middle") + text(cx, cy + 15, "mUSDC", 11.5, MUTED, MONO, anchor="middle")
    # facts
    fx = 340
    facts = [("4–8", "members per group"), ("vouching", "replaces collateral"), ("4% vs ~20%", "target vs informal lenders"), ("require_auth", "on every state change")]
    fy = 150
    for i, (big, small) in enumerate(facts):
        k = a.show(0.8 + i * 0.6)
        body += f'<g class="{k}">{text(fx, fy, big, 16, TXT, MONO, 700)}{text(fx, fy + 19, small, 12.5, TXT2, MONO)}</g>'
        fy += 42
    body += footer_pill("Demo Day finalist · APAC Stellar Hackathon · 8 contract tests", VIOLET)
    save("card-kapwafi.svg", svg(CW, CH, body, a.style()))


def card_clinic():
    a = Anim(12)
    body = frame(CW, CH, "05  ·  PRIVACY BY DESIGN", "in pilot · real patients", glow=(0.9, 0.9), glow_color=GREEN,
                 title="Clinic records system: offline, built for the Data Privacy Act",
                 desc="Moving a dental clinic off paper with an offline, local-only records system. Patient data never leaves the clinic machine; access uses an Argon2id-hashed PIN; activity is audit-logged; input is validated.")
    body += card_head("", "Abella Clinic Records", "Offline patient records for a dental clinic · RA 10173")
    # paper stack fading into the system
    for i in range(3):
        k = a.show(0.2 + i * 0.25, 3.2 + i * 0.25, static=False)
        ox, oy = 28 + i * 9, 150 + i * 9
        ghost = "".join(f'<line x1="{ox + 10}" y1="{oy + 18 + j*11}" x2="{ox + 60 - (j%2)*14}" y2="{oy + 18 + j*11}" stroke="{MUTED}" stroke-opacity=".6"/>' for j in range(6))
        body += f'<g opacity=".28"><rect x="{ox}" y="{oy}" width="72" height="92" rx="4" fill="#1A2230" stroke="{MUTED}" stroke-opacity=".6"/>{ghost}</g>'
        lines = "".join(f'<line x1="{ox + 10}" y1="{oy + 18 + j*11}" x2="{ox + 60 - (j%2)*14}" y2="{oy + 18 + j*11}" stroke="{MUTED}" stroke-opacity=".6"/>' for j in range(6))
        body += f'<g class="{k}"><rect x="{ox}" y="{oy}" width="72" height="92" rx="4" fill="#1A2230" stroke="{MUTED}" stroke-opacity=".6"/>{lines}</g>'
    k = a.show(3.4)
    body += f'<g class="{k}">{text(64, 272, "paper", 12.5, MUTED, MONO, anchor="middle")}<line x1="40" y1="200" x2="100" y2="200" stroke="{MUTED}" stroke-opacity=".0"/></g>'
    body += f'<path d="M126 205 h40 m-8 -6 l8 6 l-8 6" fill="none" stroke="{TXT2}" stroke-opacity=".6" stroke-width="1.5"/>'
    # boundary
    bx, by, bw, bh = 182, 134, 300, 156
    body += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="{GREEN}" fill-opacity=".04" stroke="{GREEN}" stroke-opacity=".6" stroke-dasharray="5 4"/>'
    body += text(bx + 14, by + 24, "clinic machine · data never leaves", 12.5, GREEN, MONO)
    # pin pad
    body += text(bx + 14, by + 55, "PIN", 12.5, MUTED, MONO)
    for i in range(4):
        k = a.show(1.0 + i * 0.35)
        body += f'<circle cx="{bx + 56 + i * 18}" cy="{by + 50}" r="5" fill="{TEAL}" class="{k}"/><circle cx="{bx + 56 + i * 18}" cy="{by + 50}" r="5" fill="none" stroke="{TEAL}" stroke-opacity=".5"/>'
    k = a.show(2.6)
    body += f'<g class="{k}">{text(bx + 136, by + 55, "→ Argon2id", 13, TEAL, MONO)}</g>'
    # audit log
    body += text(bx + 14, by + 84, "audit log", 12.5, MUTED, MONO)
    events = ["record.updated", "xray.uploaded", "appointment.created"]
    for i, e in enumerate(events):
        k = a.show(3.4 + i * 0.8)
        body += f'<g class="{k}">{text(bx + 14, by + 105 + i * 18, "›", 12.5, GREEN, MONO)}{text(bx + 28, by + 105 + i * 18, e, 12.5, TXT2, MONO)}</g>'
    # blocked egress
    ex = bx + bw
    body += f'<line x1="{ex - 30}" y1="{by + 120}" x2="{ex + 70}" y2="{by + 120}" stroke="{RED}" stroke-opacity=".4" stroke-dasharray="3 4"/>'
    body += text(ex + 62, by + 110, "cloud", 12.5, MUTED, MONO, anchor="middle")
    for j in range(2):
        t0 = 2.0 + j * 5
        m = a.move([(t0, ex - 26, by + 120, 1), (t0 + 0.8, ex - 2, by + 120, 1), (t0 + 1.0, ex - 2, by + 120, 0)])
        body += f'<circle r="4" fill="{RED}" class="{m}"/>'
        k = a.show(t0 + 0.8, t0 + 2.2, fade=0.15, static=(j == 0))
        body += f'<g class="{k}">{text(ex, by + 106, "✕", 16, RED, MONO, 700, "middle")}</g>'
    body += footer_pill("dentist + 2 staff · audit-logged · input validated", GREEN)
    save("card-clinic.svg", svg(CW, CH, body, a.style()))


def card_client():
    a = Anim(10)
    body = frame(CW, CH, "06  ·  CLIENT WORK", "Brisbane · remote · 2025–now", glow=(0.1, 0.1), glow_color=TEAL,
                 title="Client platforms: four sites for a Brisbane client network",
                 desc="Built and secured sites for four organizations in one Brisbane client's network, including a custom investing-education platform on AWS with a 98 of 100 Lighthouse performance score and HTTPS on every site.")
    body += card_head("", "Client Platforms", "Four sites for one Brisbane client network")
    # lighthouse ring
    cx, cy, r = 104, 220, 52
    circ = 2 * 3.14159265 * r
    a.css.append(
        f"@keyframes lh{{0%,4%{{stroke-dashoffset:{circ:.1f}}}30%,94%{{stroke-dashoffset:{circ * 0.02:.1f}}}100%{{stroke-dashoffset:{circ:.1f}}}}}"
        f".lh{{stroke-dasharray:{circ:.1f};stroke-dashoffset:{circ * 0.02:.1f};animation:lh 10s cubic-bezier(.2,.7,.2,1) infinite}}"
    )
    body += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK2}" stroke-width="9"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GREEN}" stroke-width="9" stroke-linecap="round" transform="rotate(-90 {cx} {cy})" class="lh"/>'
    k = a.show(2.6)
    body += f'<g class="{k}">{text(cx, cy + 12, "98", 34, TXT, SANS, 700, "middle")}</g>'
    body += text(cx, cy + r + 26, "Lighthouse", 12.5, MUTED, MONO, anchor="middle")
    # site tiles
    tiles = [("education platform", "AWS · PWA"), ("40+ page redesign", "68 documents"), ("firm website", "DNS · launch"), ("society website", "launch")]
    tx0, ty0, tw, th = 210, 144, 176, 64
    for i, (t1, t2) in enumerate(tiles):
        x = tx0 + (i % 2) * (tw + 12)
        y = ty0 + (i // 2) * (th + 12)
        body += f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="10" fill="{INK2}" stroke="{LINE}"/>'
        body += text(x + 14, y + 26, t1, 13, TXT, MONO, 600) + text(x + 14, y + 46, t2, 12, MUTED, MONO)
        k = a.show(1.0 + i * 0.5)
        body += f'<g class="{k}"><rect x="{x + tw - 52}" y="{y + 36}" width="40" height="18" rx="9" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".6"/>{text(x + tw - 32, y + 49, "TLS", 10, GREEN, MONO, 700, "middle")}</g>'
    body += footer_pill("least-privilege IAM · Helmet CSP/HSTS · client doubled the fee")
    save("card-client.svg", svg(CW, CH, body, a.style()))


def card_sutoydb():
    a = Anim(9)
    body = frame(CW, CH, "07  ·  SYSTEMS", "Java 21 · zero dependencies", glow=(0.9, 0.15), glow_color=AMBER,
                 title="SutoyDB: a Redis-compatible key-value store",
                 desc="A thread-safe in-memory key-value store built from scratch in Java 21 with virtual threads, speaking the RESP2 protocol, with append-only-file persistence and TTL expiry.")
    body += card_head("", "SutoyDB", "Redis-compatible key-value store, from scratch")
    sx, sy = 214, 222
    clients = [(40, 150 + i * 22) for i in range(7)]
    for x, y in clients:
        body += f'<line x1="{x}" y1="{y}" x2="{sx - 52}" y2="{sy}" stroke="{LINE}"/><circle cx="{x}" cy="{y}" r="5" fill="{INK2}" stroke="{TXT2}" stroke-opacity=".6"/>'
    for i, (x, y) in enumerate(clients):
        for rep in range(2):
            t = 0.2 + i * 0.32 + rep * 4.4
            m = a.move([(t, x, y, 1), (t + 0.8, sx - 54, sy, 1), (t + 0.95, sx - 54, sy, 0)])
            body += f'<circle r="3" fill="{AMBER}" class="{m}"/>'
    body += f'<rect x="{sx - 52}" y="{sy - 40}" width="104" height="80" rx="12" fill="{INK2}" stroke="{AMBER}" stroke-opacity=".7"/>'
    body += text(sx, sy - 10, "SutoyDB", 14, TXT, MONO, 700, "middle") + text(sx, sy + 10, "RESP2", 12, MUTED, MONO, anchor="middle") + text(sx, sy + 26, "v-threads", 12, MUTED, MONO, anchor="middle")
    # terminal of commands
    px, py = 300, 140
    body += f'<rect x="{px}" y="{py}" width="272" height="112" rx="10" fill="#05070B" stroke="{LINE}"/>'
    cmds = ["SET user:42 \"lorenz\"", "OK", "EXPIRE user:42 60", "(integer) 1", "GET user:42"]
    for i, c in enumerate(cmds):
        k = a.show(0.6 + i * 0.7)
        col = TXT if i % 2 == 0 else GREEN
        pre = "> " if i % 2 == 0 else "  "
        body += f'<g class="{k}">{text(px + 14, py + 25 + i * 19, pre + c, 12.5, col, MONO)}</g>'
    # AOF strip
    body += text(px, 283, "AOF", 12.5, MUTED, MONO)
    for i in range(12):
        k = a.show(0.9 + i * 0.35)
        body += f'<rect x="{px + 44 + i * 18}" y="272" width="14" height="14" rx="3" fill="{AMBER}" fill-opacity=".75" class="{k}"/>'
    body += footer_pill("thread-safe · AOF persistence · TTL expiry · RESP2", AMBER)
    save("card-sutoydb.svg", svg(CW, CH, body, a.style()))


# ==================================================================== STACK
def stack():
    W, H = 860, 312
    a = Anim(8)
    body = frame(W, H, "STACK  ·  WHAT I USE AND CAN DEFEND", glow=(0.5, 1.1),
                 title="Tech stack", desc="Secure: OWASP Top 10, access control, security headers, secrets scanning, prompt-injection testing, Argon2id. Build: TypeScript, Node.js, NestJS, SvelteKit, React, Python, Java, Rust. Ship: AWS, Docker, nginx, Linux, Git, PostgreSQL. Practice: Burp Suite, Nmap, Wireshark, Splunk, gitleaks.")
    cols = [
        ("SECURE", TEAL, ["OWASP Top 10", "access control", "CSP · HSTS", "secrets scanning", "prompt-injection tests", "Argon2id"]),
        ("BUILD", CYAN, ["TypeScript", "Node.js · Express", "NestJS", "SvelteKit · React", "Python", "Java · Rust"]),
        ("SHIP", AMBER, ["AWS EC2 · S3 · IAM", "Docker", "nginx", "PostgreSQL", "Linux", "Git"]),
    ]
    cw = (W - 56 - 2 * 16) / 3
    for ci, (name, col, items) in enumerate(cols):
        x = 28 + ci * (cw + 16)
        y = 58
        body += f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="182" rx="12" fill="{INK2}" fill-opacity=".7" stroke="{LINE}"/>'
        body += text(x + 18, y + 28, name, 12, col, MONO, 700, spacing=2.4)
        g = a.grow(0.3 + ci * 0.4, 0.9)
        body += f'<rect x="{x + 18:.1f}" y="{y + 36}" width="{cw - 36:.1f}" height="1.5" fill="{col}" fill-opacity=".6" class="{g}"/>'
        cx_, cy_ = x + 18, y + 50
        for it in items:
            w = mono_w(it, 11.5) + 18
            if cx_ + w > x + cw - 14:
                cx_ = x + 18
                cy_ += 32
            body += f'<rect x="{cx_:.1f}" y="{cy_}" width="{w:.1f}" height="24" rx="12" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-opacity=".35"/>'
            body += text(cx_ + 9, cy_ + 16.2, it, 11.5, TXT, MONO)
            cx_ += w + 8
    body += text(28, 266, "practice:", 11.5, MUTED, MONO) + text(110, 266, "Burp Suite · Nmap · Wireshark · Splunk · gitleaks · TryHackMe", 11.5, TXT2, MONO)
    body += text(28, 290, "certs:", 11.5, MUTED, MONO) + text(110, 290, "Google Cybersecurity · AWS Academy Cloud Practitioner (course) · JumpCloud Advanced", 11.5, TXT2, MONO)
    save("stack.svg", svg(W, H, body, a.style()))


# =================================================================== FOOTER
def footer():
    W, H = 860, 120
    a = Anim(6)
    body = frame(W, H, "", glow=(0.5, 0.5), title="Build it, break it, fix it", desc="Build it. Break it. Fix it.")
    words = [("build it", CYAN), ("break it", RED), ("fix it", GREEN)]
    x = 430 - 300
    positions = [190, 430, 670]
    for i, ((w, col), px) in enumerate(zip(words, positions)):
        body += text(px, 70, w, 26, "#2A3546", MONO, 700, "middle")
        k = a.show(0.2 + i * 1.4, 0.2 + i * 1.4 + 1.6, fade=0.3, static=True)
        body += f'<g class="{k}">{text(px, 70, w, 26, col, MONO, 700, "middle")}</g>'
    body += f'<path d="M285 62 h50 m-8 -6 l8 6 l-8 6" fill="none" stroke="#2A3546" stroke-width="2"/><path d="M525 62 h50 m-8 -6 l8 6 l-8 6" fill="none" stroke="#2A3546" stroke-width="2"/>'
    body += text(430, 100, "l9rins · Cebu, Philippines", 11, MUTED, MONO, anchor="middle")
    save("footer.svg", svg(W, H, body, a.style()))


if __name__ == "__main__":
    hero()
    case_file()
    card_securcoach()
    card_launchup()
    card_kapwafi()
    card_clinic()
    card_client()
    card_sutoydb()
    stack()
    footer()

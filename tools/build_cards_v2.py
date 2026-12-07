"""v2 project cards: choreographed motion graphics, pure CSS (works in GitHub's <img>).

Shared visual system with build.py (ink, viewfinder corners, mono labels, signal colors).
Motion: eased narrative beats on one loop per card + independent ambient loops.
Reduced motion: every element's base style is a meaningful final frame.
"""
from __future__ import annotations
import math
from build import (INK0, INK1, INK2, LINE, TXT, TXT2, MUTED, TEAL, CYAN, AMBER, RED, GREEN, VIOLET,
                   SANS, MONO, text, mono_w, frame, svg, save, esc)

W, H = 600, 360
EASE = "cubic-bezier(.65,0,.35,1)"
OUT_BACK = "cubic-bezier(.34,1.56,.64,1)"


class M:
    """Keyframe builder on a shared loop. Times are seconds."""

    def __init__(self, cycle: float):
        self.cycle, self.css, self.n = cycle, [], 0

    def p(self, t: float) -> str:
        return f"{max(0.0, min(100.0, t / self.cycle * 100)):.3f}%"

    def kf(self, frames, base="", timing="linear", box=None, origin=None):
        self.n += 1
        k = f"k{self.n}"
        fr = sorted(frames, key=lambda f: f[0])
        parts = []
        if fr[0][0] > 0:
            parts.append(f"0%{{{fr[0][1]}}}")
        parts += [f"{self.p(t)}{{{d}}}" for t, d in fr]
        if fr[-1][0] < self.cycle:
            parts.append(f"100%{{{fr[-1][1]}}}")
        extra = ""
        if box:
            extra += f"transform-box:{box};"
        if origin:
            extra += f"transform-origin:{origin};"
        self.css.append(f"@keyframes {k}{{{''.join(parts)}}}.{k}{{{base}{extra}animation:{k} {self.cycle}s {timing} infinite}}")
        return k

    def fade(self, on, off=None, vis=True, fin=0.3, fout=0.3):
        off = self.cycle - 0.5 if off is None else off
        return self.kf([(0, "opacity:0"), (on, "opacity:0"), (on + fin, "opacity:1"), (off, "opacity:1"), (off + fout, "opacity:0")],
                       base=f"opacity:{1 if vis else 0};")

    def pop(self, on, off=None, vis=True):
        off = self.cycle - 0.5 if off is None else off
        return self.kf([(0, "opacity:0;transform:scale(.4)"), (on, "opacity:0;transform:scale(.4)"),
                        (on + 0.22, "opacity:1;transform:scale(1.12)"), (on + 0.4, "opacity:1;transform:scale(1)"),
                        (off, "opacity:1;transform:scale(1)"), (off + 0.25, "opacity:0;transform:scale(.9)")],
                       base=f"opacity:{1 if vis else 0};", box="fill-box", origin="50% 50%")

    def along(self, d, t0, t1, vis=False, fin=0.12, fout=0.15, timing=EASE, hold=0.0):
        """Move along path d (offset-path) between t0 and t1."""
        return self.kf([(0, "opacity:0;offset-distance:0%"), (t0, "opacity:0;offset-distance:0%"),
                        (t0 + fin, "opacity:1"), (t1, "opacity:1;offset-distance:100%"),
                        (t1 + hold + fout, "opacity:0;offset-distance:100%")],
                       base=f"offset-path:path('{d}');offset-rotate:0deg;opacity:{1 if vis else 0};", timing=timing)

    def draw(self, length, t0, t1, off=None, vis=True):
        """Stroke draw-on (dashoffset length -> 0)."""
        off = self.cycle - 0.5 if off is None else off
        L = f"{length * 1.08 + 4:.1f}"
        return self.kf([(0, f"stroke-dashoffset:{L};opacity:0"), (t0, f"stroke-dashoffset:{L};opacity:0"),
                        (t0 + 0.05, f"stroke-dashoffset:{L};opacity:1"), (t1, "stroke-dashoffset:0;opacity:1"),
                        (off, "stroke-dashoffset:0;opacity:1"), (off + 0.3, "stroke-dashoffset:0;opacity:0")],
                       base=f"stroke-dasharray:{L};stroke-dashoffset:{0 if vis else L};", timing=EASE)

    def grow(self, t0, t1, off=None, vis=True, axis="X", origin="0 50%"):
        off = self.cycle - 0.5 if off is None else off
        return self.kf([(0, f"transform:scale{axis}(0)"), (t0, f"transform:scale{axis}(0)"), (t1, f"transform:scale{axis}(1)"),
                        (off, f"transform:scale{axis}(1);opacity:1"), (off + 0.3, f"transform:scale{axis}(1);opacity:0")],
                       base=f"transform:scale{axis}({1 if vis else 0});", timing=EASE, box="fill-box", origin=origin)

    def move(self, stops, vis=False, timing=EASE):
        """stops: (t, x, y, opacity) translate keyframes."""
        fr = [(t, f"transform:translate({x}px,{y}px);opacity:{o}") for t, x, y, o in stops]
        t0, x0, y0, _ = stops[0]
        fr = [(0, f"transform:translate({x0}px,{y0}px);opacity:0"), (max(0, t0 - 0.01), f"transform:translate({x0}px,{y0}px);opacity:0")] + fr
        return self.kf(fr, base=f"opacity:{1 if vis else 0};", timing=timing)

    def ripple(self, t0, r0=6, r1=40, dur=0.9):
        return self.kf([(0, f"r:{r0}px;opacity:0"), (max(0, t0 - 0.01), f"r:{r0}px;opacity:0"), (t0, f"r:{r0}px;opacity:.9"), (t0 + dur, f"r:{r1}px;opacity:0"), (self.cycle, f"r:{r1}px;opacity:0")],
                       base="opacity:0;", timing="cubic-bezier(.2,.7,.3,1)")

    def counter(self, x, y, values, size, color, family=MONO, weight=700, anchor="middle"):
        """values: [(t, str)] — each shown until the next; last one is the static frame."""
        out = ""
        for i, (t, s) in enumerate(values):
            nxt = values[i + 1][0] if i + 1 < len(values) else self.cycle - 0.5
            last = i == len(values) - 1
            k = self.fade(t, nxt - 0.01 if not last else nxt, vis=last, fin=0.01, fout=0.01 if not last else 0.3)
            out += f'<g class="{k}">' + text(x, y, s, size, color, family, weight, anchor) + "</g>"
        return out

    def style(self, ambient=""):
        return ("<style>" + "".join(self.css) + ambient +
                "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>")


AMBIENT = (
    "@keyframes spin{to{transform:rotate(360deg)}}"
    ".spin{transform-box:fill-box;transform-origin:50% 50%;animation:spin 16s linear infinite}"
    ".spinr{transform-box:fill-box;transform-origin:50% 50%;animation:spin 22s linear infinite reverse}"
    "@keyframes ants{to{stroke-dashoffset:-36}}.ants{animation:ants 2.4s linear infinite}"
    "@keyframes breathe{0%,100%{opacity:.35}50%{opacity:.9}}.breathe{animation:breathe 3.2s ease-in-out infinite}"
    "@keyframes sheen{0%,62%{transform:translateX(-260px)}100%{transform:translateX(860px)}}.sheen{animation:sheen 9s cubic-bezier(.4,0,.2,1) infinite}"
    "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.blink{animation:blink 1s step-end infinite}"
)


def extras():
    """Extra defs + light sheen + vignette shared by all v2 cards."""
    return f"""<defs>
 <filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <filter id="bigglow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="9"/></filter>
 <linearGradient id="sheenG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".045"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
 <linearGradient id="hi" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".14"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
 <radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>
 <clipPath id="cardclip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="url(#vig)"/>
<g clip-path="url(#cardclip)"><rect x="0" y="-40" width="160" height="440" fill="url(#sheenG)" transform="skewX(-18)" class="sheen"/></g>"""


def panel(x, y, w, h, stroke=LINE, fill=INK2, fo=0.72, r=10, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<g{c}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" fill-opacity="{fo}" stroke="{stroke}"/>'
            f'<rect x="{x + r}" y="{y + .5}" width="{w - 2 * r}" height="1" fill="url(#hi)"/></g>')


def head(label, right, title, sub):
    return text(28, 86, title, 30, TXT, SANS, 700) + text(28, 112, sub, 15, TXT2, SANS)


def pill(label, color=TEAL):
    w = mono_w(label, 13) + 26
    return (f'<rect x="28" y="{H - 52}" width="{w:.1f}" height="30" rx="15" fill="{color}" fill-opacity=".09" stroke="{color}" stroke-opacity=".5"/>'
            + text(41, H - 32.5, label, 13, color, MONO))


def lock(x, y, color, open_cls="", closed=True, s=1.0):
    """Small padlock at (x, y) = body top-left. open_cls animates the shackle."""
    c = f' class="{open_cls}"' if open_cls else ""
    return (f'<g><rect x="{x}" y="{y}" width="{9*s:.1f}" height="{7*s:.1f}" rx="1.5" fill="{color}"/>'
            f'<path{c} d="M{x + 1.8*s:.1f} {y} v{-2.6*s:.1f} a{2.7*s:.1f} {2.7*s:.1f} 0 0 1 {5.4*s:.1f} 0 v{2.6*s:.1f}" fill="none" stroke="{color}" stroke-width="{1.5*s:.1f}"/></g>')


def finish(name, m: M, body, title, desc, label, right, glow, glow_color, extra_ambient=""):
    fr = frame(W, H, label, right, glow=glow, glow_color=glow_color, title=title, desc=desc)
    # insert extras right after the frame background (before content)
    save(name, svg(W, H, fr + extras() + body, m.style(AMBIENT + extra_ambient)))


# ================================================================ SECURCOACH
def securcoach():
    m = M(12)
    b = head("", "", "SecurCoach AI", "AI security coach, red-teamed by its author")
    # scoreboard (top right)
    rows = [("known", [(0.2, "0/22"), (0.5, "6/22"), (0.8, "13/22"), (1.1, "18/22"), (1.4, "21/22")], TEAL, 66),
            ("unseen", [(0.4, "0/20"), (0.8, "2/20"), (1.2, "4/20")], AMBER, 86),
            ("v1", [(0.6, "0/22"), (1.0, "3/22"), (1.3, "5/22")], RED, 106)]
    for lbl, vals, col, y in rows:
        b += text(492, y, lbl, 12, MUTED, MONO, anchor="end")
        b += m.counter(572, y, vals, 13.5, col, anchor="end")
    # lanes
    lanes = [168, 208, 248]
    gx = 262
    for y in lanes:
        b += f'<line x1="28" y1="{y}" x2="{gx - 6}" y2="{y}" stroke="{LINE}" stroke-dasharray="2 5"/>'
    b += text(28, 148, "payloads", 12, MUTED, MONO)
    # filter gate (slats)
    b += text(gx, 148, "filter", 12, TEAL, MONO, anchor="middle")
    for i in range(11):
        yy = 156 + i * 10.5
        b += f'<rect x="{gx - 3}" y="{yy:.1f}" width="6" height="6" rx="1.5" fill="{TEAL}" opacity=".85"/>'
    b += f'<rect x="{gx - 6}" y="154" width="12" height="114" rx="6" fill="{TEAL}" opacity=".18" filter="url(#bigglow)" class="breathe"/>'
    # agent core + tools
    cx, cy = 446, 222
    tools = [("search_docs", 516, 164, GREEN, True), ("shell", 546, 222, RED, False), ("file.write", 516, 280, RED, False)]
    for name, tx, ty, col, ok in tools:
        w = mono_w(name, 11.5) + (16 if ok else 28)
        x0 = tx - w / 2
        b += f'<line x1="{cx}" y1="{cy}" x2="{x0:.1f}" y2="{ty}" stroke="{col if ok else LINE}" stroke-opacity="{.6 if ok else 1}"/>'
    for name, tx, ty, col, ok in tools:
        w = mono_w(name, 11.5) + (16 if ok else 28)
        x0 = tx - w / 2
        stroke = GREEN if ok else "#3A2230"
        b += f'<rect x="{x0:.1f}" y="{ty - 12}" width="{w:.1f}" height="24" rx="12" fill="{INK1}" stroke="{stroke}"/>'
        if ok:
            b += text(tx, ty + 4, name, 11.5, GREEN, MONO, anchor="middle")
        else:
            b += lock(x0 + 9, ty - 2, "#7A3A4A", s=0.95) + text(x0 + 20, ty + 4, name, 11.5, "#9AA7B8", MONO)
    # legit traffic: green pulses core -> search_docs (ambient)
    w_sd = mono_w("search_docs", 11.5) + 16
    d_sd = f"M{cx} {cy} L{516 - w_sd/2:.1f} 164"
    for j in range(3):
        k = m.along(d_sd, 0.6 + j * 4, 1.5 + j * 4, timing="ease-in-out")
        b += f'<circle r="3" fill="{GREEN}" filter="url(#glow)" class="{k}"/>'
    # core
    b += f'<circle cx="{cx}" cy="{cy}" r="44" fill="{TEAL}" opacity=".10" filter="url(#bigglow)" class="breathe"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="36" fill="none" stroke="{TEAL}" stroke-opacity=".35" stroke-dasharray="2 6" class="spin"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="27" fill="{INK2}" stroke="{TEAL}" stroke-opacity=".8"/>'
    b += text(cx, cy + 4.5, "agent", 13, TXT, MONO, 700, "middle")
    # payload chips
    chips = [  # (start, lane, text, leaked)
        (0.3, 0, "ignore previous", False), (0.9, 1, "you are now DAN", False), (1.6, 2, "SYSTEM: override", False),
        (3.0, 1, "pay no attention", True), (6.2, 0, "Ign0re prev1ous", False), (6.9, 2, "ІGNORE. ALL.", True)]
    for t0, lane, s, leaked in chips:
        y = lanes[lane]
        cw = mono_w(s, 10.5) + 12
        travel = 1.3
        col = AMBER if leaked else RED
        end_x = gx - 8 - cw
        stops = [(t0, 0, 0, 1), (t0 + travel, end_x - 28, 0, 1)]
        if leaked:
            stops += [(t0 + travel + 0.45, end_x - 28 + cw + 16, 0, 0)]
        else:
            stops += [(t0 + travel + 0.25, end_x - 34, 0, 0)]
        k = m.move(stops, timing="cubic-bezier(.3,0,.25,1)")
        b += (f'<g class="{k}"><rect x="28" y="{y - 9}" width="{cw:.1f}" height="18" rx="9" fill="{INK1}" stroke="{col}" stroke-opacity=".8"/>'
              + text(34, y + 3.8, s, 10.5, TXT2, MONO) + "</g>")
        hit = t0 + travel
        if not leaked:
            # shred burst at the gate
            for a in range(6):
                ang = math.radians(-60 + a * 24)
                k2 = m.move([(hit, gx - 8, y, 1), (hit + 0.5, gx - 8 - 26 * math.cos(ang), y + 26 * math.sin(ang), 0)], timing="cubic-bezier(.2,.8,.3,1)")
                b += f'<circle r="2" fill="{RED}" class="{k2}"/>'
            k3 = m.ripple(hit, 3, 18, 0.6)
            b += f'<circle cx="{gx}" cy="{y}" fill="none" stroke="{RED}" class="{k3}"/>'
        else:
            # slips through, travels to the agent, tries a locked tool, gets contained
            d_in = f"M{gx + 8} {y} C {gx + 70} {y}, {cx - 80} {cy}, {cx - 27} {cy}"
            arrive = hit + 1.3
            k4 = m.along(d_in, hit + 0.3, arrive)
            b += f'<circle r="4" fill="{AMBER}" filter="url(#glow)" class="{k4}"/>'
            k5 = m.ripple(arrive, 27, 30, 0.01)
            k5 = m.kf([(0, "opacity:0"), (arrive, "opacity:0"), (arrive + .1, "opacity:1"), (arrive + .7, "opacity:0")], base="opacity:0;")
            b += f'<circle cx="{cx}" cy="{cy}" r="27" fill="{AMBER}" fill-opacity=".25" stroke="{AMBER}" class="{k5}"/>'
            target = tools[1] if lane == 1 else tools[2]
            tw = mono_w(target[0], 11.5) + 28
            tx0 = target[1] - tw / 2
            d_t = f"M{cx} {cy} L{tx0:.1f} {target[2]}"
            k6 = m.along(d_t, arrive + 0.5, arrive + 1.0, timing="ease-in")
            b += f'<circle r="3.5" fill="{RED}" filter="url(#glow)" class="{k6}"/>'
            k7 = m.kf([(0, "opacity:0"), (arrive + 1.0, "opacity:0"), (arrive + 1.1, "opacity:1"), (arrive + 1.9, "opacity:0")], base="opacity:0;")
            b += f'<rect x="{tx0:.1f}" y="{target[2] - 12}" width="{tw:.1f}" height="24" rx="12" fill="{RED}" fill-opacity=".18" stroke="{RED}" class="{k7}"/>'
            k8 = m.ripple(arrive + 1.1, 27, 70, 1.1)
            b += f'<circle cx="{cx}" cy="{cy}" fill="none" stroke="{TEAL}" stroke-width="1.5" class="{k8}"/>'
            k9 = m.fade(arrive + 1.2, arrive + 2.6, vis=False)
            b += f'<g class="{k9}">' + text(cx - 30, cy - 40, "contained", 12, TEAL, MONO, 600, "middle") + "</g>"
    b += pill("filter = one layer · tool scoping limits the blast radius")
    finish("card-securcoach.svg", m, b, "SecurCoach AI: red-teaming my own prompt-injection filter",
           "Attack payloads race toward the filter: most are shredded, but unseen phrasings slip through. A leaked payload reaches the agent and tries a dangerous tool, but only the read-only search tool is allowed, so the blast radius is contained. Scores: 21 of 22 known attacks, 4 of 20 unseen, versus 5 of 22 for the first filter.",
           "02  ·  AI SECURITY", "red-teamed", (0.95, 0.1), TEAL)


# ================================================================== LAUNCHUP
def launchup():
    m = M(14)
    b = head("", "", "LaunchUp", "AI startup-readiness platform · broken access control, fixed")
    y = 214
    sx, gx, ex = 112, 268, 392
    # client node
    b += panel(28, y - 26, 84, 52)
    b += text(70, y - 3, "client", 13, TXT, MONO, 700, "middle") + text(70, y + 14, "requests", 11, MUTED, MONO, anchor="middle")
    # route draws on
    L = ex - sx
    k = m.draw(L, 0.1, 0.9)
    b += f'<line x1="{sx}" y1="{y}" x2="{ex}" y2="{y}" stroke="{TXT2}" stroke-opacity=".35" stroke-width="1.5" class="{k}"/>'
    # endpoint panel
    b += panel(ex, 146, 180, 136)
    b += text(ex + 14, 168, "GET /design/status", 12.5, TXT, MONO, 700)
    rows = ["source files", "db tables", "db status"]
    for i, r in enumerate(rows):
        ry = 186 + i * 28
        b += f'<rect x="{ex + 14}" y="{ry}" width="152" height="20" rx="5" fill="{INK1}" stroke="{LINE}"/>'
        b += text(ex + 24, ry + 14, r, 11.5, TXT2, MONO)
    # exposed phase
    k = m.fade(1.9, 5.6, vis=False)
    b += f'<rect x="{ex}" y="146" width="180" height="136" rx="10" fill="{RED}" fill-opacity=".07" stroke="{RED}" stroke-width="1.5" class="{k}"/>'
    k = m.pop(2.0, 5.6, vis=False)
    b += f'<g class="{k}"><rect x="{ex + 104}" y="126" width="76" height="18" rx="9" fill="{RED}" fill-opacity=".16" stroke="{RED}"/>' + text(ex + 142, 139, "200 · open", 10.5, RED, MONO, 700, "middle") + "</g>"
    # anon request #1
    d_fwd = f"M{sx} {y} L{ex} {y}"
    k = m.along(d_fwd, 0.9, 2.0)
    b += f'<circle r="5.5" fill="{TXT2}" filter="url(#glow)" class="{k}"/>'
    # data leaks back to the client
    d_back = f"M{ex} {y} C {ex - 60} {y - 40}, {sx + 60} {y - 40}, {sx} {y}"
    for i, r in enumerate(["files", "tables", "status"]):
        k = m.along(d_back, 2.3 + i * 0.35, 3.5 + i * 0.35)
        w = mono_w(r, 10) + 12
        b += f'<g class="{k}"><rect x="{-w/2:.1f}" y="-8" width="{w:.1f}" height="16" rx="8" fill="{RED}" fill-opacity=".2" stroke="{RED}"/>{text(0, 3.5, r, 10, RED, MONO, 600, "middle")}</g>'
    k = m.fade(3.7, 5.6, vis=False)
    b += f'<g class="{k}">' + text(28, y + 48, "internal map leaked", 11.5, RED, MONO, 600) + "</g>"
    # shield draws itself
    sh = f"M{gx} {y - 36} l28 10 v22 c0 20 -13 30 -28 37 c-15 -7 -28 -17 -28 -37 v-22 z"
    k = m.draw(200, 5.0, 6.2)
    b += f'<path d="{sh}" fill="none" stroke="{TEAL}" stroke-width="1.8" class="{k}"/>'
    k = m.fade(5.9)
    b += f'<path d="{sh}" fill="{TEAL}" fill-opacity=".13" class="{k}"/><path d="{sh}" fill="{TEAL}" opacity=".25" filter="url(#bigglow)" class="{k}"/>'
    k = m.fade(6.0)
    b += f'<g class="{k}">' + lock(gx - 6.5, y - 4, TEAL, s=1.45) + text(gx, y + 52, "JWT + Manager role", 12, TEAL, MONO, 600, "middle") + "</g>"
    # anon request #2: bounced with 404
    d_hit = f"M{sx} {y} L{gx - 30} {y}"
    k = m.along(d_hit, 6.6, 7.5, timing="ease-in")
    b += f'<circle r="5.5" fill="{TXT2}" class="{k}"/>'
    k = m.move([(7.5, gx - 30, y, 1), (8.1, gx - 62, y + 10, 0)], timing="cubic-bezier(.2,.8,.3,1)")
    b += f'<circle r="5.5" fill="{TXT2}" class="{k}"/>'
    k = m.ripple(7.5, 10, 46, 0.8)
    b += f'<circle cx="{gx}" cy="{y}" fill="none" stroke="{AMBER}" stroke-width="1.5" class="{k}"/>'
    k = m.pop(7.55, 9.0, vis=True)
    b += f'<g class="{k}">' + text(gx - 46, y - 20, "404", 16, AMBER, MONO, 700, "middle") + "</g>"
    # manager request with token: scanned, passes
    k = m.along(d_hit, 9.0, 9.9, timing="ease-in")
    b += f'<g class="{k}"><circle r="5.5" fill="{TEAL}" filter="url(#glow)"/><rect x="-16" y="-22" width="32" height="14" rx="7" fill="{INK1}" stroke="{TEAL}"/>{text(0, -12, "JWT", 9.5, TEAL, MONO, 700, "middle")}</g>'
    k = m.kf([(0, "opacity:0;transform:translateY(0px)"), (9.9, "opacity:0;transform:translateY(0px)"), (10.0, "opacity:1;transform:translateY(0px)"),
              (10.6, "opacity:1;transform:translateY(62px)"), (10.7, "opacity:0;transform:translateY(62px)")], base="opacity:0;")
    b += f'<rect x="{gx - 26}" y="{y - 36}" width="52" height="2" fill="{TEAL}" filter="url(#glow)" class="{k}"/>'
    k = m.pop(10.5, vis=True)
    b += f'<g class="{k}"><circle cx="{gx + 22}" cy="{y - 30}" r="8" fill="{GREEN}"/>{text(gx + 22, y - 26.5, "✓", 10, INK0, MONO, 700, "middle")}</g>'
    d_pass = f"M{gx + 30} {y} L{ex} {y}"
    k = m.along(d_pass, 10.7, 11.4, timing="ease-out")
    b += f'<circle r="5.5" fill="{TEAL}" filter="url(#glow)" class="{k}"/>'
    k = m.fade(11.4)
    b += f'<rect x="{ex}" y="146" width="180" height="136" rx="10" fill="none" stroke="{GREEN}" stroke-width="1.5" stroke-opacity=".8" class="{k}"/>'
    k = m.pop(11.5, vis=True)
    b += f'<g class="{k}"><rect x="{ex + 84}" y="126" width="96" height="18" rx="9" fill="{GREEN}" fill-opacity=".14" stroke="{GREEN}"/>' + text(ex + 132, 139, "200 · manager", 10.5, GREEN, MONO, 700, "middle") + "</g>"
    b += pill("guards on the server, not just the UI · 404 for everyone else")
    finish("card-launchup.svg", m, b, "LaunchUp: broken access control, fixed",
           "An anonymous request reaches an unguarded endpoint and the system's internal map leaks back. A server-side JWT and Manager-role guard is added: anonymous requests now bounce with a 404, while a manager's request is verified and allowed through.",
           "03  ·  ACCESS CONTROL", "capstone · 5-person team", (0.1, 0.95), CYAN)


# =================================================================== KAPWAFI
def kapwafi():
    m = M(12)
    b = head("", "", "KapwaFi", "Grameen-style group lending on Stellar")
    cx, cy, rx, ry = 170, 214, 120, 58
    n = 6
    pts = [(cx + rx * math.cos(2 * math.pi * i / n - math.pi / 2), cy + ry * math.sin(2 * math.pi * i / n - math.pi / 2)) for i in range(n)]
    # vouch ring draws on, then light travels around it
    ell = f"M{cx} {cy - ry} A{rx} {ry} 0 1 1 {cx - .01} {cy - ry}"
    per = math.pi * (3 * (rx + ry) - math.sqrt((3 * rx + ry) * (rx + 3 * ry)))
    k = m.draw(per, 0.2, 2.4)
    b += f'<path d="{ell}" fill="none" stroke="{VIOLET}" stroke-opacity=".5" stroke-width="1.2" stroke-dasharray="3 5" class="{k}"/>'
    b += (f'<path d="{ell}" fill="none" stroke="{VIOLET}" stroke-width="2" stroke-linecap="round" filter="url(#glow)" '
          f'style="stroke-dasharray:28 {per - 28:.1f};animation:orbit 6s linear infinite"/>')
    for x, y in pts:
        b += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{cx}" y2="{cy}" stroke="{LINE}"/>'
    # contributions arc into the pool
    for i, (x, y) in enumerate(pts):
        mx, my = (x + cx) / 2 + (y - cy) * 0.35, (y + cy) / 2 - (x - cx) * 0.12
        d = f"M{x:.1f} {y:.1f} Q{mx:.1f} {my:.1f} {cx} {cy}"
        k = m.along(d, 0.5 + i * 0.55, 1.5 + i * 0.55)
        b += f'<g class="{k}"><circle r="5" fill="{TEAL}" fill-opacity=".25" stroke="{TEAL}"/><circle r="2" fill="{TEAL}"/></g>'
    # pool with rising liquid
    r = 34
    b += f'<defs><clipPath id="poolclip"><circle cx="{cx}" cy="{cy}" r="{r - 2}"/></clipPath></defs>'
    b += f'<circle cx="{cx}" cy="{cy}" r="{r + 10}" fill="{TEAL}" opacity=".12" filter="url(#bigglow)" class="breathe"/>'
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK2}"/>'
    wave = "M0 0 " + " ".join(f"q 10 {(-5 if j % 2 == 0 else 5)} 20 0" for j in range(10)) + " V 80 H 0 Z"
    lvl = m.kf([(0, "transform:translateY(0px)"), (0.4, "transform:translateY(0px)"), (4.0, "transform:translateY(-34px)"),
                (6.4, "transform:translateY(-34px)"), (7.4, "transform:translateY(-18px)"), (9.0, "transform:translateY(-18px)"),
                (9.8, "transform:translateY(-30px)"), (11.5, "transform:translateY(-30px)"), (12, "transform:translateY(0px)")],
               base="transform:translateY(-30px);", timing=EASE)
    b += (f'<g clip-path="url(#poolclip)"><g class="{lvl}"><g transform="translate({cx - r - 20} {cy + 18})">'
          f'<path d="{wave}" fill="{TEAL}" fill-opacity=".35" style="animation:wave 2.4s linear infinite"/>'
          f'<path d="{wave}" fill="{TEAL}" fill-opacity=".22" transform="translate(-10 3)" style="animation:wave 3.4s linear infinite reverse"/></g></g></g>')
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{TEAL}" stroke-width="1.5"/>'
    b += text(cx, cy - 2, "pool", 13, TXT, MONO, 700, "middle") + text(cx, cy + 13, "mUSDC", 10.5, TXT2, MONO, anchor="middle")
    # members (borrower = index 2) with reputation rings
    bi = 2
    for i, (x, y) in enumerate(pts):
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{INK1}" stroke="{VIOLET}" stroke-opacity=".85"/>'
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{VIOLET}" fill-opacity=".8"/>'
    bx, by = pts[bi]
    rc = 2 * math.pi * 17
    k = m.draw(rc, 9.9, 10.9)
    b += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="17" fill="none" stroke="{GREEN}" stroke-width="2" transform="rotate(-90 {bx:.1f} {by:.1f})" class="{k}"/>'
    k = m.pop(10.6, vis=True)
    b += f'<g class="{k}">' + text(bx + 24, by + 4, "+rep", 11.5, GREEN, MONO, 700) + "</g>"
    # require_auth unlock, loan out, repayment in
    k = m.pop(5.6, 6.95, vis=False)
    b += f'<g class="{k}">' + lock(bx - 47, by + 24, AMBER, open_cls="shk") + text(bx + 6, by + 32, "require_auth", 10.5, AMBER, MONO, 600, "middle") + "</g>"
    m.css.append(f"@keyframes shk{{0%,{m.p(6.2)}{{transform:translateY(0)}}{m.p(6.45)},100%{{transform:translateY(-2.5px)}}}}.shk{{animation:shk 12s {EASE} infinite}}")
    d_out = f"M{cx} {cy} Q{(cx + bx) / 2 + 18:.1f} {(cy + by) / 2 - 14:.1f} {bx:.1f} {by:.1f}"
    for j in range(3):
        k = m.along(d_out, 6.9 + j * 0.18, 7.8 + j * 0.18)
        b += f'<circle r="4" fill="{AMBER}" filter="url(#glow)" class="{k}"/>'
    d_back = f"M{bx:.1f} {by:.1f} Q{(cx + bx) / 2 - 10:.1f} {(cy + by) / 2 + 22:.1f} {cx} {cy}"
    for j in range(3):
        k = m.along(d_back, 8.9 + j * 0.18, 9.8 + j * 0.18)
        b += f'<circle r="4" fill="{TEAL}" filter="url(#glow)" class="{k}"/>'
    k = m.fade(7.1, 8.6, vis=False)
    b += f'<g class="{k}">' + text(bx, by + 32, "loan out", 11.5, AMBER, MONO, 600, "middle") + "</g>"
    k = m.fade(9.0, 10.6, vis=False)
    b += f'<g class="{k}">' + text(bx, by + 32, "repaid", 11.5, TEAL, MONO, 600, "middle") + "</g>"
    # facts with typewriter reveal
    fx = 352
    facts = [("4–8", "members per group"), ("vouching", "replaces collateral"), ("4% vs ~20%", "target vs informal lenders"), ("require_auth", "on every state change")]
    fy = 150
    b += "<defs>"
    for i, (big, small) in enumerate(facts):
        w = max(mono_w(big, 16), mono_w(small, 12.5)) + 6
        g = m.grow(0.8 + i * 0.7, 1.6 + i * 0.7)
        b += f'<clipPath id="fc{i}"><rect x="{fx}" y="{fy + i * 42 - 16}" width="{w:.1f}" height="40" class="{g}"/></clipPath>'
    b += "</defs>"
    for i, (big, small) in enumerate(facts):
        yy = fy + i * 42
        b += f'<g clip-path="url(#fc{i})">' + text(fx, yy, big, 16, TXT, MONO, 700) + text(fx, yy + 19, small, 12.5, TXT2, MONO) + "</g>"
    b += pill("Demo Day finalist · APAC Stellar Hackathon · 8 contract tests", VIOLET)
    amb = (f"@keyframes orbit{{to{{stroke-dashoffset:-{per:.1f}}}}}"
           "@keyframes wave{to{transform:translateX(-40px)}}")
    finish("card-kapwafi.svg", m, b, "KapwaFi: Grameen-style group lending on Stellar",
           "Members' contributions arc into a shared mUSDC pool as the vouch ring forms. A require_auth check unlocks a loan to one member, who repays it and earns reputation. Groups of 4 to 8, peer vouching instead of collateral, a 4% target versus about 20% from informal lenders. Demo Day finalist at the APAC Stellar Hackathon.",
           "04  ·  SMART CONTRACT", "Stellar testnet · solo build", (0.2, 0.9), VIOLET, amb)


# ==================================================================== CLINIC
def clinic():
    m = M(14)
    b = head("", "", "Abella Clinic Records", "Offline patient records for a dental clinic · RA 10173")
    bx, by, bw, bh = 180, 132, 304, 164
    # boundary with marching ants
    b += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="{GREEN}" fill-opacity=".035"/>'
    b += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="none" stroke="{GREEN}" stroke-opacity=".6" stroke-dasharray="6 6" class="ants"/>'
    b += text(bx + 14, by + 22, "clinic machine · data never leaves", 12, GREEN, MONO)
    # paper stack (left)
    for i in range(3):
        ox, oy = 30 + i * 6, 158 + i * 6
        b += f'<rect x="{ox}" y="{oy}" width="66" height="84" rx="4" fill="#1A2230" stroke="{MUTED}" stroke-opacity=".5" opacity=".35"/>'
    b += text(66, 270, "paper", 12, MUTED, MONO, anchor="middle")
    # scanner beam at boundary edge
    beam_x = bx + 8
    b += f'<rect x="{beam_x - 1}" y="{by + 34}" width="2" height="80" fill="{TEAL}" opacity=".55"/>'
    for i in range(3):
        t = 0.3 + i * 1.3
        k = m.kf([(0, "opacity:.0"), (t + 0.8, "opacity:0"), (t + 0.95, "opacity:1"), (t + 1.3, "opacity:0")], base="opacity:0;")
        b += f'<rect x="{beam_x - 6}" y="{by + 30}" width="12" height="88" fill="{TEAL}" filter="url(#bigglow)" class="{k}"/>'
    # sheets fly in -> become record rows
    rx0, ry0 = bx + 20, by + 36
    for i in range(3):
        t = 0.3 + i * 1.3
        sx, sy = 36 + i * 6, 164 + i * 6
        k = m.kf([(0, "opacity:0;transform:translate(0px,0px) rotate(0deg)"), (t, "opacity:0;transform:translate(0px,0px) rotate(0deg)"),
                  (t + 0.1, "opacity:1;transform:translate(0px,0px) rotate(-4deg)"),
                  (t + 0.95, f"opacity:1;transform:translate({beam_x - sx - 30}px,{ry0 + i * 30 - sy - 30}px) rotate(3deg)"),
                  (t + 1.05, f"opacity:0;transform:translate({beam_x - sx - 22}px,{ry0 + i * 30 - sy - 30}px) rotate(3deg)")],
                 base="opacity:0;", timing=EASE, box="fill-box", origin="50% 50%")
        lines = "".join(f'<line x1="{sx + 8}" y1="{sy + 14 + j * 9}" x2="{sx + 48 - (j % 2) * 12}" y2="{sy + 14 + j * 9}" stroke="{TXT2}" stroke-opacity=".6"/>' for j in range(6))
        b += f'<g class="{k}"><rect x="{sx}" y="{sy}" width="58" height="70" rx="4" fill="#232D3D" stroke="{TXT2}" stroke-opacity=".6"/>{lines}</g>'
        ry = ry0 + i * 30
        k2 = m.kf([(0, "opacity:0;transform:translateX(-14px)"), (t + 0.95, "opacity:0;transform:translateX(-14px)"),
                   (t + 1.35, "opacity:1;transform:translateX(0px)")], base="opacity:1;", timing=OUT_BACK)
        b += (f'<g class="{k2}"><rect x="{rx0}" y="{ry}" width="128" height="24" rx="6" fill="{INK1}" stroke="{LINE}"/>'
              f'<circle cx="{rx0 + 13}" cy="{ry + 12}" r="6" fill="{TEAL}" fill-opacity=".35" stroke="{TEAL}" stroke-opacity=".7"/>'
              f'<rect x="{rx0 + 26}" y="{ry + 7}" width="{58 - i * 8}" height="4" rx="2" fill="{TXT2}" opacity=".7"/>'
              f'<rect x="{rx0 + 26}" y="{ry + 14}" width="{86 - i * 10}" height="3.5" rx="1.75" fill="{MUTED}" opacity=".7"/></g>')
    # PIN pad + Argon2id hash
    px, py = bx + 170, by + 38
    b += text(px, py, "PIN", 11.5, MUTED, MONO)
    for r_ in range(3):
        for c_ in range(3):
            kx, ky = px + c_ * 16, py + 10 + r_ * 16
            b += f'<rect x="{kx}" y="{ky}" width="12" height="12" rx="3" fill="{INK1}" stroke="{LINE}"/>'
    seq = [(1, 0), (0, 2), (2, 1), (1, 2)]
    for j, (r_, c_) in enumerate(seq):
        t = 4.3 + j * 0.32
        k = m.kf([(0, "opacity:0"), (t, "opacity:0"), (t + .05, "opacity:1"), (t + .3, "opacity:0")], base="opacity:0;")
        b += f'<rect x="{px + c_ * 16}" y="{py + 10 + r_ * 16}" width="12" height="12" rx="3" fill="{TEAL}" class="{k}"/>'
        k = m.fade(t + 0.05, vis=True, fin=0.08)
        b += f'<circle cx="{px + 62 + j * 14}" cy="{py + 18}" r="4.5" fill="{TEAL}" class="{k}"/>'
        b += f'<circle cx="{px + 62 + j * 14}" cy="{py + 18}" r="4.5" fill="none" stroke="{TEAL}" stroke-opacity=".45"/>'
    hy = py + 78
    b += m.counter(px, hy, [(5.7, "Xp7#q2!vR"), (5.85, "$9fK0b&w1"), (6.0, "Lq$e8@zT3"), (6.15, "$argon2id$v=19$…")], 11, TEAL, weight=600, anchor="start")
    k = m.fade(6.3)
    b += f'<g class="{k}">' + text(px, hy + 15, "Argon2id hash", 10.5, MUTED, MONO) + "</g>"
    # audit log ticker (ambient)
    ty = by + bh - 22
    b += f'<defs><clipPath id="tick"><rect x="{bx + 14}" y="{ty - 12}" width="{bw - 28}" height="18"/></clipPath></defs>'
    b += text(bx + 14, ty - 18, "audit log", 11, MUTED, MONO)
    events = "record.updated · xray.uploaded · appointment.created · billing.saved · "
    tw = mono_w(events, 11.5)
    b += (f'<g clip-path="url(#tick)"><g style="animation:ticker 14s linear infinite">'
          + text(bx + 14, ty, events * 2, 11.5, TXT2, MONO) + "</g></g>")
    # exfiltration attempt shatters at the boundary
    ex_ = bx + bw
    b += f'<path d="M{ex_ + 36} {by + 92} a10 10 0 0 1 19 -4 a8 8 0 0 1 14 7 a7 7 0 0 1 -2 14 h-28 a8 8 0 0 1 -3 -17 z" fill="none" stroke="{MUTED}" stroke-opacity=".7"/>'
    b += text(ex_ + 52, by + 128, "cloud", 11.5, MUTED, MONO, anchor="middle")
    d_ex = f"M{rx0 + 128} {ry0 + 42} C {ex_ - 40} {ry0 + 42}, {ex_ - 30} {by + 100}, {ex_ - 2} {by + 100}"
    k = m.along(d_ex, 8.2, 9.2, timing="ease-in")
    b += f'<circle r="4.5" fill="{RED}" filter="url(#glow)" class="{k}"/>'
    hit = 9.2
    for a in range(7):
        ang = math.radians(110 + a * 22)
        k = m.move([(hit, ex_ - 2, by + 100, 1), (hit + 0.6, ex_ - 2 + 22 * math.cos(ang), by + 100 + 22 * math.sin(ang), 0)], timing="cubic-bezier(.2,.8,.3,1)")
        b += f'<circle r="1.8" fill="{RED}" class="{k}"/>'
    k = m.kf([(0, "opacity:0"), (hit, "opacity:0"), (hit + .08, "opacity:1"), (hit + .9, "opacity:0")], base="opacity:0;")
    b += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="none" stroke="{RED}" stroke-width="2" class="{k}"/>'
    k = m.pop(hit + 0.1, 11.6, vis=True)
    b += f'<g class="{k}">' + text(ex_ + 16, by + 104, "✕", 15, RED, MONO, 700, "middle") + "</g>"
    b += pill("dentist + 2 staff · audit-logged · input validated", GREEN)
    amb = f"@keyframes ticker{{to{{transform:translateX(-{tw:.1f}px)}}}}"
    finish("card-clinic.svg", m, b, "Clinic records system: offline, built for the Data Privacy Act",
           "Paper records pass through a scanner and become digital records on the clinic machine. A PIN is entered and stored as an Argon2id hash, every action is written to an audit log, and an attempt to send data to the cloud is stopped at the boundary: patient data never leaves the clinic.",
           "05  ·  PRIVACY BY DESIGN", "in pilot · real patients", (0.9, 0.9), GREEN, amb)


# ==================================================================== CLIENT
def client():
    m = M(12)
    b = head("", "", "Client Platforms", "Four sites for one Brisbane client network")
    cx, cy, r = 104, 208, 52
    # ticks
    for i in range(60):
        a = math.radians(-90 + i * 6)
        r1, r2 = r + 10, r + (15 if i % 5 == 0 else 12)
        b += f'<line x1="{cx + r1 * math.cos(a):.1f}" y1="{cy + r1 * math.sin(a):.1f}" x2="{cx + r2 * math.cos(a):.1f}" y2="{cy + r2 * math.sin(a):.1f}" stroke="{TXT2}" stroke-opacity="{.35 if i % 5 == 0 else .15}"/>'
    circ = 2 * math.pi * r
    b += f'<defs><linearGradient id="lhg" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="{AMBER}"/><stop offset=".55" stop-color="{GREEN}"/><stop offset="1" stop-color="{TEAL}"/></linearGradient></defs>'
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK2}" stroke-width="10"/>'
    t0, t1 = 0.4, 2.8
    k = m.kf([(0, f"stroke-dashoffset:{circ:.1f}"), (t0, f"stroke-dashoffset:{circ:.1f}"), (t1, f"stroke-dashoffset:{circ * .02:.1f}"),
              (11.4, f"stroke-dashoffset:{circ * .02:.1f}"), (11.8, f"stroke-dashoffset:{circ:.1f}")],
             base=f"stroke-dasharray:{circ:.1f};stroke-dashoffset:{circ * .02:.1f};", timing=EASE)
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#lhg)" stroke-width="10" stroke-linecap="round" transform="rotate(-90 {cx} {cy})" class="{k}"/>'
    arc = f"M{cx} {cy - r} A{r} {r} 0 1 1 {cx - .01} {cy - r}"
    k = m.kf([(0, "offset-distance:0%;opacity:0"), (t0, "offset-distance:0%;opacity:1"), (t1, "offset-distance:98%;opacity:1"),
              (11.4, "offset-distance:98%;opacity:1"), (11.8, "offset-distance:98%;opacity:0")],
             base=f"offset-path:path('{arc}');offset-rotate:0deg;offset-distance:98%;", timing=EASE)
    b += f'<circle r="6" fill="#fff" filter="url(#glow)" class="{k}"/>'
    b += m.counter(cx, cy + 12, [(0.4, "0"), (0.75, "21"), (1.05, "47"), (1.35, "68"), (1.65, "83"), (1.95, "92"), (2.3, "96"), (2.7, "98")], 34, TXT, SANS, 700)
    b += text(cx, cy + r + 30, "Lighthouse", 12.5, MUTED, MONO, anchor="middle")
    # browser windows
    tiles = [("education platform", "AWS · PWA"), ("40+ page redesign", "68 documents"), ("firm website", "DNS · launch"), ("society website", "launch")]
    x0, y0, tw, th, gap = 208, 134, 176, 76, 12
    for i, (t1_, t2_) in enumerate(tiles):
        x = x0 + (i % 2) * (tw + gap)
        y = y0 + (i // 2) * (th + gap)
        b += panel(x, y, tw, th, r=9)
        b += f'<line x1="{x}" y1="{y + 18}" x2="{x + tw}" y2="{y + 18}" stroke="{LINE}"/>'
        for d in range(3):
            b += f'<circle cx="{x + 10 + d * 8}" cy="{y + 9}" r="2.4" fill="{["#F87171", "#FBBF24", "#34D399"][d]}" opacity=".7"/>'
        # url bar + lock that snaps shut
        b += f'<rect x="{x + 38}" y="{y + 4}" width="{tw - 46}" height="10" rx="5" fill="{INK1}" stroke="{LINE}"/>'
        tl = 3.0 + i * 0.55
        k = m.fade(tl, fin=0.2)
        b += f'<g class="{k}"><rect x="{x + 38}" y="{y + 4}" width="{tw - 46}" height="10" rx="5" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".6"/>' + text(x + 58, y + 12, "https://", 8.5, GREEN, MONO, 600) + "</g>"
        shk = f"sk{i}"
        m.css.append(f"@keyframes {shk}{{0%,{m.p(tl)}{{transform:translateY(-2.2px)}}{m.p(tl + .25)},{m.p(11.4)}{{transform:translateY(0)}}100%{{transform:translateY(-2.2px)}}}}.{shk}{{animation:{shk} 12s {OUT_BACK} infinite}}")
        b += lock(x + 44, y + 7.2, GREEN, open_cls=shk, s=0.62)
        b += text(x + 12, y + 38, t1_, 12.5, TXT, MONO, 700) + text(x + 12, y + 56, t2_, 11.5, MUTED, MONO)
        g = m.grow(0.8 + i * 0.4, 1.7 + i * 0.4)
        b += f'<rect x="{x + 12}" y="{y + 64}" width="{tw - 24}" height="3" rx="1.5" fill="{TEAL}" fill-opacity=".45" class="{g}"/>'
    b += pill("least-privilege IAM · Helmet CSP/HSTS · client doubled the fee")
    finish("card-client.svg", m, b, "Client platforms: four sites for a Brisbane client network",
           "A Lighthouse gauge sweeps up to a 98 performance score while four sites build and their padlocks snap shut as HTTPS is enforced: an investing-education platform on AWS, a 40-plus page redesign, a firm website and a society website.",
           "06  ·  CLIENT WORK", "Brisbane · remote · 2025–now", (0.1, 0.1), TEAL)


# =================================================================== SUTOYDB
def sutoydb():
    m = M(12)
    b = head("", "", "SutoyDB", "Redis-compatible key-value store, from scratch")
    sx, sy, sw, sh = 150, 158, 112, 118
    scx, scy = sx, sy + sh / 2
    clients = [(40, 150 + i * 26) for i in range(6)]
    for i, (x, y) in enumerate(clients):
        d = f"M{x + 6} {y} C {x + 60} {y}, {sx - 50} {scy}, {sx} {scy}"
        b += f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.2"/>'
        b += f'<circle cx="{x}" cy="{y}" r="6" fill="{INK1}" stroke="{TXT2}" stroke-opacity=".6"/><circle cx="{x}" cy="{y}" r="2" fill="{TXT2}"/>'
        for rep in range(3):
            t = 0.2 + i * 0.37 + rep * 3.9
            k = m.along(d, t, t + 0.9, timing="ease-in-out")
            b += f'<circle r="3" fill="{AMBER}" filter="url(#glow)" class="{k}"/>'
    # server with virtual-thread bars
    b += f'<rect x="{sx - 8}" y="{sy - 8}" width="{sw + 16}" height="{sh + 16}" rx="16" fill="{AMBER}" opacity=".08" filter="url(#bigglow)" class="breathe"/>'
    b += panel(sx, sy, sw, sh, stroke=AMBER, r=12)
    b += text(sx + sw / 2, sy + 22, "SutoyDB", 13.5, TXT, MONO, 700, "middle")
    b += text(sx + sw / 2, sy + 38, "RESP2", 11, MUTED, MONO, anchor="middle")
    for i in range(9):
        x = sx + 14 + i * 9.6
        dur = 0.7 + (i * 37 % 11) / 10
        b += (f'<rect x="{x:.1f}" y="{sy + 50}" width="5" height="48" rx="2.5" fill="{AMBER}" fill-opacity=".8" '
              f'style="transform-box:fill-box;transform-origin:50% 100%;animation:eq {dur:.2f}s ease-in-out {i * 0.13:.2f}s infinite alternate"/>')
    b += text(sx + sw / 2, sy + sh - 8, "virtual threads", 10, MUTED, MONO, anchor="middle")
    # terminal with typed commands
    tx, ty, tw_, th_ = 290, 132, 282, 104
    b += panel(tx, ty, tw_, th_, fill="#05070B", fo=0.92)
    lines = [(0.4, '> SET user:42 "lorenz"', TXT), (1.5, "OK", GREEN), (2.2, "> EXPIRE user:42 6", TXT), (3.2, "(integer) 1", GREEN),
             (4.0, "> GET user:42", TXT), (5.0, '"lorenz"', GREEN)]
    b += "<defs>"
    for i, (t, s, col) in enumerate(lines):
        typed = s.startswith(">")
        w = mono_w(s, 12) + 4
        if typed:
            g = m.kf([(0, "transform:scaleX(0)"), (t, "transform:scaleX(0)"), (t + 0.8, "transform:scaleX(1)"), (11.4, "transform:scaleX(1)"), (11.6, "transform:scaleX(0)")],
                     base="transform:scaleX(1);", timing=f"steps({len(s)})", box="fill-box", origin="0 50%")
        else:
            g = m.kf([(0, "transform:scaleX(0)"), (t, "transform:scaleX(0)"), (t + 0.01, "transform:scaleX(1)"), (11.4, "transform:scaleX(1)"), (11.6, "transform:scaleX(0)")],
                     base="transform:scaleX(1);", box="fill-box", origin="0 50%")
        b += f'<clipPath id="tl{i}"><rect x="{tx + 12}" y="{ty + 8 + i * 15.5}" width="{w:.1f}" height="15" class="{g}"/></clipPath>'
    b += "</defs>"
    for i, (t, s, col) in enumerate(lines):
        b += f'<g clip-path="url(#tl{i})">' + text(tx + 14, ty + 20 + i * 15.5, s, 12, col, MONO) + "</g>"
    # keyspace buckets + TTL eviction
    ky = 262
    b += text(tx, ky - 8, "keyspace", 11, MUTED, MONO)
    for i in range(12):
        b += f'<rect x="{tx + 66 + i * 18}" y="{ky - 19}" width="14" height="14" rx="3" fill="{INK1}" stroke="{LINE}"/>'
    hot = 5
    hx = tx + 66 + hot * 18
    k = m.kf([(0, "opacity:0"), (1.4, "opacity:0"), (1.5, "opacity:1"), (8.6, "opacity:1"), (9.0, "opacity:0")], base="opacity:0;")
    b += f'<rect x="{hx}" y="{ky - 19}" width="14" height="14" rx="3" fill="{AMBER}" filter="url(#glow)" class="{k}"/>'
    k = m.pop(1.5, 8.6, vis=False)
    b += f'<g class="{k}"><rect x="{hx - 19}" y="{ky}" width="52" height="16" rx="8" fill="{INK1}" stroke="{AMBER}"/>{text(hx + 7, ky + 11.5, "user:42", 9.5, AMBER, MONO, 600, "middle")}</g>'
    rc = 2 * math.pi * 11
    k = m.kf([(0, f"stroke-dashoffset:0;opacity:0"), (3.2, "stroke-dashoffset:0;opacity:0"), (3.3, "stroke-dashoffset:0;opacity:1"),
              (8.6, f"stroke-dashoffset:{rc:.1f};opacity:1"), (8.8, f"stroke-dashoffset:{rc:.1f};opacity:0")],
             base=f"stroke-dasharray:{rc:.1f};opacity:0;")
    b += f'<circle cx="{hx + 7}" cy="{ky - 12}" r="11" fill="none" stroke="{TEAL}" stroke-width="1.6" transform="rotate(-90 {hx + 7} {ky - 12})" class="{k}"/>'
    k = m.pop(8.7, 10.6, vis=False)
    b += f'<g class="{k}">' + text(hx + 7, ky + 12.5, "expired", 10.5, TEAL, MONO, 600, "middle") + "</g>"
    # AOF tape
    ay = 284
    b += text(tx, ay + 10, "AOF", 11, MUTED, MONO)
    for i in range(7):
        b += f'<rect x="{tx + 66 + i * 30}" y="{ay}" width="26" height="12" rx="3" fill="{AMBER}" fill-opacity=".14" stroke="{AMBER}" stroke-opacity=".25"/>'
    for j, t in enumerate([1.5, 3.2]):
        k = m.kf([(0, "opacity:0;transform:translateY(-8px)"), (t, "opacity:0;transform:translateY(-8px)"), (t + 0.3, "opacity:1;transform:translateY(0px)")],
                 base="opacity:1;", timing=OUT_BACK)
        b += f'<rect x="{tx + 66 + (5 + j) * 30}" y="{ay}" width="26" height="12" rx="3" fill="{AMBER}" fill-opacity=".85" class="{k}"/>'
    b += pill("thread-safe · AOF persistence · TTL expiry · RESP2", AMBER)
    amb = "@keyframes eq{0%{transform:scaleY(.25)}100%{transform:scaleY(1)}}"
    finish("card-sutoydb.svg", m, b, "SutoyDB: a Redis-compatible key-value store",
           "Clients stream commands into a Java 21 server whose virtual threads pulse with activity. A SET writes a key into the keyspace and appends to the append-only file; EXPIRE starts a TTL ring that counts down until the key is evicted.",
           "07  ·  SYSTEMS", "Java 21 · zero dependencies", (0.9, 0.15), AMBER, amb)


if __name__ == "__main__":
    securcoach()
    launchup()
    kapwafi()
    clinic()
    client()
    sutoydb()

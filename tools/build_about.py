"""About panel: "build it -> break it -> fix it" told as one choreographed loop.

Same design system as build.py / build_cards_v2.py (ink, viewfinder corners, mono labels,
signal colours). CSS-only motion so it plays inside GitHub's <img>; with reduced motion the
base styles are the finished frame: everything built, every finding fixed, shipped.
"""
from __future__ import annotations
from build import (INK0, INK1, INK2, LINE, TXT, TXT2, MUTED, TEAL, CYAN, AMBER, RED, GREEN,
                   SANS, MONO, text, mono_w, chip, frame, svg, save, esc)
from build_cards_v2 import M, AMBIENT, OUT_BACK

W, H = 1200, 640
CYCLE = 13.0
T_BREAK, T_FIX, T_SHIP = 3.1, 6.7, 9.5


def defs():
    return f"""<defs>
 <filter id="gl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <filter id="bgl" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="10"/></filter>
 <linearGradient id="sheenW" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
 <linearGradient id="hi" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".14"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
 <linearGradient id="scanG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".22"/></linearGradient>
 <radialGradient id="vig" cx=".5" cy=".5" r=".8"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>
 <clipPath id="cardclip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="url(#vig)"/>
<g clip-path="url(#cardclip)"><rect x="0" y="-60" width="240" height="760" fill="url(#sheenW)" transform="skewX(-18)" class="sheenw"/></g>"""


def card(x, y, w, h, stroke=LINE, r=12):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{INK2}" fill-opacity=".72" stroke="{stroke}"/>'
            f'<rect x="{x + r}" y="{y + .5}" width="{w - 2 * r}" height="1" fill="url(#hi)"/>')


# ------------------------------------------------------------------ headline
LINES = [[("I ", None), ("build", TEAL), (" it for real clients.", None)],
         [("Then I try to ", None), ("break", RED), (" it.", None)],
         [("Then I ", None), ("fix", GREEN), (" what I find.", None)]]


def hline(i, y, only_verb=False, verb_fill=None, cls="", filt=""):
    spans = ""
    hide = ' fill-opacity="0"' if only_verb else ""
    for s, c in LINES[i]:
        if c is None:
            spans += f'<tspan fill="{TXT}"{hide}>{esc(s)}</tspan>'
        else:
            spans += f'<tspan fill="{verb_fill or c}">{esc(s)}</tspan>'
    c = f' class="{cls}"' if cls else ""
    f = f' filter="url(#{filt})"' if filt else ""
    return (f'<text x="44" y="{y}" font-family="{SANS}" font-size="44" font-weight="700" '
            f'letter-spacing="-0.6"{c}{f}>{spans}</text>')


def headline(m: M):
    ys = [124, 178, 232]
    b = "".join(hline(i, y) for i, y in enumerate(ys))
    # verbs light up in sync with the stepper on the right
    k = m.fade(0.25, T_BREAK - 0.2, vis=False)
    b += hline(0, ys[0], True, cls=k, filt="gl")
    bursts = [3.4, 3.75, 4.75]  # = the three findings
    for col, dx, dy in [(CYAN, -3, 0), (RED, 3, 1)]:
        fr = [(0, "opacity:0;transform:translate(0,0)")]
        for t in bursts:
            fr += [(t - .01, "opacity:0;transform:translate(0,0)"), (t, f"opacity:.9;transform:translate({dx}px,{dy}px)"),
                   (t + .07, f"opacity:.7;transform:translate({-dx / 2}px,{-dy}px)"), (t + .14, f"opacity:.9;transform:translate({dx / 2}px,0)"),
                   (t + .2, "opacity:0;transform:translate(0,0)")]
        k = m.kf(fr, base="opacity:0;", timing="steps(1,end)")
        b += hline(1, ys[1], True, verb_fill=col, cls=k)
    k = m.fade(T_FIX + .1, CYCLE - .5, vis=False)
    b += hline(2, ys[2], True, cls=k, filt="gl")
    b += text(46, 276, "final-year BS IT  ·  Cebu Institute of Technology – University  ·  May 2027", 14, MUTED, MONO)
    b += text(46, 306, "Production work for paying clients, not only labs, aimed at application", 16.5, TXT2, SANS)
    b += text(46, 330, "and cloud security.", 16.5, TXT2, SANS)
    return b


# ------------------------------------------------------------- target window
WX, WY, WW, WH = 772, 62, 384, 284


def window(m: M):
    b = card(WX, WY, WW, WH)
    b += f'<line x1="{WX}" y1="{WY + 32}" x2="{WX + WW}" y2="{WY + 32}" stroke="{LINE}"/>'
    for i, col in enumerate([RED, AMBER, GREEN]):
        b += f'<circle cx="{WX + 18 + i * 14}" cy="{WY + 16}" r="4" fill="{col}" fill-opacity=".55"/>'
    b += text(WX + 66, WY + 20.5, "client-app · pre-launch", 11.5, MUTED, MONO)
    b += text(WX + WW - 34, WY + 20.5, "open findings", 11, MUTED, MONO, anchor="end")
    vals = [(0.2, "0", MUTED), (3.4, "1", RED), (3.75, "2", RED), (4.75, "3", RED),
            (7.2, "2", AMBER), (7.9, "1", AMBER), (8.6, "0", GREEN)]
    for i, (t, s, col) in enumerate(vals):
        last = i == len(vals) - 1
        nxt = vals[i + 1][0] - .01 if not last else CYCLE - .5
        k = m.fade(t, nxt, vis=last, fin=.01, fout=.01 if not last else .3)
        b += f'<g class="{k}">' + text(WX + WW - 16, WY + 21, s, 14, col, MONO, 700, "end") + "</g>"

    bx, by = WX + 16, WY + 46
    blocks = [  # x, y, w, h, build start
        (bx, by, 352, 16, .3), (bx, by + 26, 84, 152, .6),
        (bx + 96, by + 26, 256, 44, .9), (bx + 96, by + 80, 256, 44, 1.2), (bx + 96, by + 134, 256, 44, 1.5)]
    for i, (x, y, w, h, t) in enumerate(blocks):
        g = m.grow(t, t + .55)
        inner = ""
        if i >= 2:
            inner = (f'<rect x="{x + 12}" y="{y + 12}" width="20" height="20" rx="5" fill="{LINE}"/>'
                     f'<rect x="{x + 42}" y="{y + 14}" width="{90 + i * 14}" height="5" rx="2.5" fill="{TXT2}" opacity=".45"/>'
                     f'<rect x="{x + 42}" y="{y + 25}" width="{60 + i * 10}" height="4" rx="2" fill="{MUTED}" opacity=".5"/>')
        elif i == 1:
            inner = "".join(f'<rect x="{x + 12}" y="{y + 14 + j * 22}" width="{44 + (j % 2) * 12}" height="5" rx="2.5" fill="{MUTED}" opacity=".5"/>' for j in range(6))
        b += (f'<g class="{g}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{INK1}" stroke="{LINE}"/>{inner}</g>')
        k = m.fade(t, T_BREAK - .3, vis=False, fin=.15)
        b += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{TEAL}" stroke-opacity=".7" class="{k}"/>'

    # scanner sweep (break phase)
    sy0, span = by - 30, 178 + 30
    k = m.kf([(0, "opacity:0;transform:translateY(0px)"), (3.2, "opacity:0;transform:translateY(0px)"), (3.3, "opacity:1;transform:translateY(0px)"),
              (4.9, f"opacity:1;transform:translateY({span}px)"), (5.1, f"opacity:0;transform:translateY({span}px)")], base="opacity:0;")
    b += (f'<g class="{k}"><rect x="{WX + 1}" y="{sy0}" width="{WW - 2}" height="30" fill="url(#scanG)"/>'
          f'<rect x="{WX + 1}" y="{sy0 + 29}" width="{WW - 2}" height="1.5" fill="{RED}" filter="url(#gl)"/></g>')

    finds = [  # block idx, found, fixed, red tag, green tag
        (0, 3.4, 7.2, "no CSP", "CSP + HSTS"),
        (2, 3.75, 7.9, "unauthenticated route", "JWT + role guard"),
        (4, 4.75, 8.6, "API key in git history", "key rotated")]
    for idx, tf, tx, bad, good in finds:
        x, y, w, h, _ = blocks[idx]
        mx, my = x + w - 14, y + h / 2
        k = m.fade(tf, tx, vis=False, fin=.1, fout=.2)
        b += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{RED}" fill-opacity=".06" stroke="{RED}" stroke-opacity=".8" class="{k}"/>'
        rk = m.ripple(tf, 5, 26, .8)
        b += f'<circle cx="{mx}" cy="{my}" r="5" fill="none" stroke="{RED}" stroke-width="1.5" class="{rk}"/>'
        for s, col, on, off, vis in [(bad, RED, tf, tx - .05, False), (good, GREEN, tx, None, True)]:
            tw = mono_w(s, 11.5) + 18
            k = m.pop(on, off, vis=vis)
            mark = (f'<circle cx="{mx}" cy="{my}" r="6" fill="{col}" fill-opacity=".9"/>' +
                    (f'<path d="M{mx - 2.6} {my} l1.9 2 l3.4 -3.8" fill="none" stroke="{INK0}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
                     if vis else f'<rect x="{mx - .8}" y="{my - 3.4}" width="1.6" height="4.2" rx=".8" fill="{INK0}"/><circle cx="{mx}" cy="{my + 2.6}" r=".9" fill="{INK0}"/>'))
            b += (f'<g class="{k}"><rect x="{mx - 14 - tw:.1f}" y="{my - 10}" width="{tw:.1f}" height="20" rx="10" fill="{INK0}" stroke="{col}" stroke-opacity=".75"/>'
                  + text(mx - 14 - tw / 2, my + 4, s, 11.5, col, MONO, 600, "middle") + mark + "</g>")
        gk = m.ripple(tx, 5, 22, .7)
        b += f'<circle cx="{mx}" cy="{my}" r="5" fill="none" stroke="{GREEN}" stroke-width="1.5" class="{gk}"/>'

    # stepper
    steps = [("BUILD", TEAL, .2, T_BREAK, False), ("BREAK", RED, T_BREAK, T_FIX, False),
             ("FIX", GREEN, T_FIX, T_SHIP, False), ("SHIP", TEAL, T_SHIP, None, True)]
    sy = WY + WH - 40
    pw, gap = 72, 18
    x0 = WX + (WW - (4 * pw + 3 * gap)) / 2
    for i, (lbl, col, on, off, vis) in enumerate(steps):
        x = x0 + i * (pw + gap)
        b += f'<rect x="{x:.1f}" y="{sy}" width="{pw}" height="24" rx="12" fill="{INK1}" stroke="{LINE}"/>'
        b += text(x + pw / 2, sy + 16, lbl, 11, MUTED, MONO, 600, "middle", spacing=1.4)
        k = m.fade(on, off if off else CYCLE - .5, vis=vis, fin=.2, fout=.2)
        b += (f'<g class="{k}"><rect x="{x:.1f}" y="{sy}" width="{pw}" height="24" rx="12" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".8"/>'
              + text(x + pw / 2, sy + 16, lbl, 11, col, MONO, 700, "middle", spacing=1.4) + "</g>")
        if i < 3:
            ax = x + pw + 4
            b += f'<path d="M{ax:.1f} {sy + 12} h{gap - 8}" stroke="{MUTED}" stroke-opacity=".6"/><path d="M{ax + gap - 11:.1f} {sy + 9} l3 3 l-3 3" fill="none" stroke="{MUTED}" stroke-opacity=".6"/>'
    return b


# --------------------------------------------------------------- info panels
PY, PH = 372, 222
PW = (W - 88 - 3 * 16) / 4


def plabel(x, label, col):
    return (f'<rect x="{x + 20}" y="{PY + 22}" width="7" height="7" fill="{col}"/>'
            + text(x + 34, PY + 30, label, 12, col, MONO, 600, spacing=1.5))


def panels(m: M):
    xs = [44 + i * (PW + 16) for i in range(4)]
    b = ""
    for x, col in zip(xs, [TEAL, RED, AMBER, GREEN]):
        b += card(x, PY, PW, PH)

    # NOW
    x = xs[0]
    b += plabel(x, "NOW", TEAL)
    for j in range(4):
        b += f'<circle cx="{x + PW - 24 - j * 12}" cy="{PY + 26}" r="3" fill="{TEAL}" class="breathe" style="animation-delay:{j * .4}s"/>'
    b += text(x + 20, PY + 70, "Freelance full-stack", 21, TXT, SANS, 700)
    b += text(x + 20, PY + 96, "engineer", 21, TXT, SANS, 700)
    b += text(x + 20, PY + 126, "Brisbane client network", 12.5, TXT2, MONO)
    b += text(x + 20, PY + 145, "4 orgs · remote · since 2025", 12.5, TXT2, MONO)
    b += f'<line x1="{x + 20}" y1="{PY + 162}" x2="{x + PW - 20}" y2="{PY + 162}" stroke="{LINE}"/>'
    b += text(x + 20, PY + 184, "+ Abella Clinic Records", 12.5, TEAL, MONO, 600)
    b += text(x + 20, PY + 203, "first digital records · pilot", 12, MUTED, MONO)

    # SECURITY WORK
    x = xs[1]
    b += plabel(x, "SECURITY WORK", RED)
    items = [("pre-launch reviews", 7.2), ("secrets scanning", 7.9), ("access control", 8.6), ("prompt-injection testing", 9.2)]
    for j, (s, t) in enumerate(items):
        y = PY + 56 + j * 34
        b += f'<rect x="{x + 20}" y="{y}" width="16" height="16" rx="4" fill="{INK1}" stroke="{LINE}"/>'
        k = m.fade(t, CYCLE - .5, vis=True, fin=.2)
        b += f'<rect x="{x + 20}" y="{y}" width="16" height="16" rx="4" fill="{GREEN}" fill-opacity=".14" stroke="{GREEN}" stroke-opacity=".7" class="{k}"/>'
        dk = m.draw(13, t, t + .3)
        b += f'<path d="M{x + 24} {y + 8.5} l3 3 l5.5 -6.5" fill="none" stroke="{GREEN}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" class="{dk}"/>'
        b += text(x + 46, y + 12.5, s, 13, TXT, MONO)
    b += text(x + 20, PY + PH - 20, "found before launch, not after", 11.5, MUTED, MONO)

    # NEXT
    x = xs[2]
    b += plabel(x, "NEXT", AMBER)
    tx, ty = x + 20, PY + 52
    b += f'<rect x="{tx - 4}" y="{ty - 4}" width="82" height="96" rx="12" fill="{AMBER}" opacity=".16" filter="url(#bgl)" class="breathe"/>'
    b += f'<rect x="{tx}" y="{ty}" width="74" height="88" rx="9" fill="{INK1}" stroke="{AMBER}" stroke-opacity=".6"/>'
    b += f'<path d="M{tx} {ty + 9} a9 9 0 0 1 9 -9 h56 a9 9 0 0 1 9 9 v15 h-74 z" fill="{AMBER}"/>'
    b += text(tx + 37, ty + 17, "JAN", 12, INK0, MONO, 700, "middle", spacing=2)
    b += text(tx + 37, ty + 62, "2027", 22, TXT, SANS, 700, "middle")
    for j in range(2):
        b += f'<circle cx="{tx + 22 + j * 30}" cy="{ty}" r="3" fill="{INK0}" stroke="{AMBER}"/>'
    b += text(x + 110, PY + 72, "ISC2 AI", 18, TXT, SANS, 700)
    b += text(x + 110, PY + 95, "Security", 18, TXT, SANS, 700)
    b += text(x + 110, PY + 118, "Certification", 18, TXT, SANS, 700)
    b += text(x + 110, PY + 138, "pilot exam", 12.5, AMBER, MONO)
    b += text(x + 20, PY + 176, "certified: Google", 12, TXT2, MONO)
    b += text(x + 20, PY + 195, "Cybersecurity · JumpCloud", 12, TXT2, MONO)

    # LOOKING FOR
    x = xs[3]
    b += plabel(x, "LOOKING FOR", GREEN)
    c1, w1 = chip(x + 20, PY + 48, "application security", GREEN)
    c2, w2 = chip(x + 20, PY + 80, "cloud security", GREEN)
    c3, _ = chip(x + 28 + w2, PY + 80, "SOC", GREEN)
    b += c1 + c2 + c3
    b += text(x + 20, PY + 136, "internships", 21, TXT, SANS, 700)
    cy = PY + 168
    b += f'<circle cx="{x + 26}" cy="{cy}" r="4" fill="none" stroke="{GREEN}" class="ping"/>'
    b += f'<circle cx="{x + 26}" cy="{cy}" r="4" fill="{GREEN}"/>'
    b += text(x + 38, cy + 4.5, "open · Cebu or remote", 13, GREEN, MONO, 600)
    b += text(x + 20, PY + PH - 20, "graduating May 2027", 11.5, MUTED, MONO)
    return b


def about():
    m = M(CYCLE)
    body = defs() + headline(m) + window(m) + panels(m)
    amb = (AMBIENT
           + "@keyframes sheenw{0%,60%{transform:translateX(-400px)}100%{transform:translateX(1500px)}}.sheenw{animation:sheenw 11s cubic-bezier(.4,0,.2,1) infinite}"
           + "@keyframes ping{0%{r:4px;opacity:.9}100%{r:13px;opacity:0}}.ping{animation:ping 2s cubic-bezier(.2,.7,.3,1) infinite}")
    fr = frame(W, H, "01  ·  ABOUT", "Mark Lorenz Barangan  ·  Cebu, PH", glow=(0.82, 0.12), glow_color=TEAL,
               title="About Mark Lorenz Barangan",
               desc=("I build it for real clients. Then I try to break it. Then I fix what I find. "
                     "A client app is built block by block, a scanner sweeps it and raises three findings "
                     "(no CSP, an unauthenticated route, an API key in git history), each one is fixed, and it ships."))
    save("about.svg", svg(W, H, fr + body, m.style(amb)))


if __name__ == "__main__":
    about()

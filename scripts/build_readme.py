"""Builds every UI panel used by README.md into assets/ui/.

Static content lives in CONTENT below. Live numbers (contributions, streaks,
followers, repos) are fetched on each run; if a fetch fails, the FALLBACK
values are used so the build never breaks.

Run:  python scripts/build_readme.py
"""
import json, os, re, hashlib, urllib.request, datetime
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "ui")
USER = os.environ.get("PROFILE_USER", "ahkhan-nafrok")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ICONS = json.load(open(os.path.join(ROOT, "scripts", "icons.json")))

FALLBACK = dict(contributions=2263, best=18, current=0, active=0, followers=42, repos=25)

# ------------------------------------------------------------------ palette (matches pixel-room.svg)
BG, PANEL, INSET, BORDER = "#0d1117", "#161b22", "#11151d", "#30363d"
TEXT, MID, DIM, FAINT = "#e6edf3", "#c9d1d9", "#8b949e", "#6e7681"
GREEN, GREEN2 = "#7ee787", "#2ea043"
HEAT = ["#1b2129", "#0e4429", "#006d32", "#26a641", "#39d353"]
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

# ------------------------------------------------------------------ content
CONTENT = dict(
    lead=dict(tag="LEAD STORY · CIVIC AI", head="A citizen's guide to the RTI, rebuilt with AI",
              repo="GoV-RTI-AI-dev", color="#e3b341",
              body="Puts an AI guidance layer around India's Central Government RTI process. It helps a citizen "
                   "decide whether RTI is the right tool, finds the right public authority, checks the request, "
                   "and explains the reply once it arrives. Filing still happens on the official portal; this "
                   "product is the understanding layer around it.",
              stack=["Next.js", "TypeScript", "Drizzle"], meta="337 commits"),
    cards=[
        dict(file="card-agentic", tag="AGENTS", title="Agentic Engine", color="#a371f7",
             body="Four engines that research, write, optimise and audit articles, each held for human approval. "
                  "AI does the language work; code decides when anything moves forward.",
             stack=["Next.js", "Inngest", "MongoDB", "Zod"], meta="design + build"),
        dict(file="card-gitstreak", tag="DEV TOOLS", title="GITSTREAK", color="#3fb950",
             body="A Chrome extension that turns GitHub into a personal dashboard: contribution streaks, a "
                  "tracked-repo board and XP progression. 44 tests, plus one that fails the build if the docs "
                  "drift from the code.",
             stack=["Chrome", "JavaScript"], meta="342 commits"),
        dict(file="card-aml", tag="IN PRODUCTION", title="AML Motors technician system", color="#f0883e",
             body="Performance and incentive tracking across a multi-branch Ashok Leyland service network, with "
                  "role-based access, attendance and an incentive engine. Built for a paying client and running live.",
             stack=["React", "Express", "MongoDB", "JWT"], meta="live"),
        dict(file="card-seo", tag="OPEN SOURCE", title="SEO Analyzer", color="#58a6ff",
             body="Scrapes a site, scores it out of 100 across 30+ factors, and has Gemini rewrite the title, "
                  "meta description and content plan.",
             stack=["Python", "Gemini"], meta="open source"),
    ],
    brief=[
        dict(file="brief-dpdp", title="DPDP Compliance Centre", color="#e3b341",
             body="Tracks obligations under India's data protection act, with risk scores and AI recommendations."),
        dict(file="brief-ews", title="Early Warning System", color="#f85149",
             body="Generates ML-backed PDF alerts for floods, earthquakes and heatwaves."),
        dict(file="brief-papers", title="Research papers", color="#d2a8ff",
             body="Papers on LLM ROI, published version by version."),
    ],
    labs=[
        dict(file="lab-nafrok", title="NAFROK", tag="SOFTWARE LAB · EST. 2024", color="#58a6ff", url="nafrok.com",
             body="Production software and full-stack web applications for businesses, delivered at fixed prices "
                  "on fixed timelines. 30+ client builds, including SlateBooks and Gopal Pet Shop."),
        dict(file="lab-aixrobo", title="AIxRobo", tag="AI & ROBOTICS RESEARCH LAB", color="#f778ba", url="aixrobo.com",
             body="AIxDrone fuses LiDAR, GPS and IMU data for flight where GPS alone isn't enough. AIxRescue is a "
                  "disaster-intelligence dashboard built on satellite imagery and anomaly detection. Plus research "
                  "into LLMs and physical intelligence."),
    ],
    stack=[
        ("LANGUAGES", ["Python", "TypeScript", "JavaScript", "C++", "Kotlin"]),
        ("FRONTEND", ["Next.js", "React", "Tailwind CSS", "React Native"]),
        ("BACKEND & DATA", ["Node.js", "Express", "FastAPI", "MongoDB", "PostgreSQL", "Redis"]),
        ("AI & AGENTS", ["PyTorch", "TensorFlow", "OpenCV", "LLM APIs", "Inngest"]),
        ("HARDWARE", ["Raspberry Pi", "Arduino", "ROS"]),
        ("OPERATIONS", ["Docker", "Linux", "Git", "Vercel", "Render"]),
    ],
    about=("Ahmed Hussain Khan, known on the wire as Ah Khan and Ra9, builds software at NAFROK and autonomous "
           "systems at AIxRobo. He wrote his first line of code at 16, with no roadmap."),
    editorial=("I started at 16 with HTML, CSS and JavaScript and no idea where it would lead. Today I ship "
               "software to paying clients and build AI that leaves the screen. One rule runs through all of it: "
               "code does the predictable work, AI does the language."),
    buttons=["PORTFOLIO", "NAFROK", "AIXROBO", "LINKEDIN", "EMAIL", "X"],
)

# ------------------------------------------------------------------ 5x7 pixel font
G = {
 "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#", "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
 "C": ".###.|#...#|#....|#....|#....|#...#|.###.", "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
 "E": "#####|#....|#....|####.|#....|#....|#####", "F": "#####|#....|#....|####.|#....|#....|#....",
 "G": ".###.|#...#|#....|#.###|#...#|#...#|.####", "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
 "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.", "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
 "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#", "L": "#....|#....|#....|#....|#....|#....|#####",
 "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#", "N": "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#",
 "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.", "P": "####.|#...#|#...#|####.|#....|#....|#....",
 "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#", "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
 "S": ".####|#....|#....|.###.|....#|....#|####.", "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
 "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.", "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
 "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.", "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
 "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..", "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
 "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
 "2": ".###.|#...#|....#|...#.|..#..|.#...|#####", "3": "####.|....#|....#|.###.|....#|....#|####.",
 "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.", "5": "#####|#....|####.|....#|....#|#...#|.###.",
 "6": ".###.|#....|#....|####.|#...#|#...#|.###.", "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
 "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.", "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
 ".": ".....|.....|.....|.....|.....|.##..|.##..", ",": ".....|.....|.....|.....|.##..|..#..|.#...",
 ">": "#....|.#...|..#..|...#.|..#..|.#...|#....", "-": ".....|.....|.....|#####|.....|.....|.....",
 "+": ".....|..#..|..#..|#####|..#..|..#..|.....", "&": ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#",
 "/": "....#|....#|...#.|..#..|.#...|#....|#....", ":": ".....|.##..|.##..|.....|.##..|.##..|.....",
 "·": ".....|.....|.....|..#..|.....|.....|.....", "'": "..#..|..#..|.#...|.....|.....|.....|.....",
 "\"": ".#.#.|.#.#.|.....|.....|.....|.....|.....", " ": ".....|.....|.....|.....|.....|.....|.....",
}


def pw(s, px):
    return max(0, len(s) * 6 - 1) * px


def ptext(s, x, y, px, fill, extra=""):
    """Pixel text as one merged path. (x, y) is the top-left corner."""
    d = []
    for i, ch in enumerate(s.upper()):
        rows = G.get(ch, G[" "]).split("|")
        for r, row in enumerate(rows):
            c = 0
            while c < 5:
                if row[c] == "#":
                    run = 1
                    while c + run < 5 and row[c + run] == "#":
                        run += 1
                    d.append(f"M{x + (i * 6 + c) * px} {y + r * px}h{run * px}v{px}h-{run * px}z")
                    c += run
                else:
                    c += 1
    return f'<path d="{"".join(d)}" fill="{fill}" {extra}/>'


# ------------------------------------------------------------------ helpers
def wrap(text, chars):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + (1 if cur else 0) > chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    return lines + ([cur] if cur else [])


def svg(w, h, body, label, style=""):
    css = ("@keyframes up{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
           ".up{animation:up .6s ease-out backwards}"
           "@keyframes blink{50%{opacity:0}}.blink{animation:blink 1.1s steps(1) infinite}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}" + style)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title><style>{css}</style>{body}</svg>')


def panel(w, h, accent=None):
    s = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>'
    if accent:
        s += f'<rect x="1" y="14" width="3" height="{h - 28}" rx="1.5" fill="{accent}"/>'
    return s


def mono(x, y, s, size=11, fill=DIM, extra=""):
    ls = "" if "letter-spacing" in extra else 'letter-spacing="1" '
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" '
            f'{ls}{extra}>{escape(s)}</text>')


def sans(x, y, s, size=14, fill=MID, weight=400, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" {extra}>{escape(s)}</text>')


def lum(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def icon(name, x, y, size=14):
    ic = ICONS[name]
    col = "#" + ic["hex"] if lum(ic["hex"]) > 0.22 else TEXT
    return (f'<g transform="translate({x},{y}) scale({size / 24})"><path d="{ic["path"]}" fill="{col}"/></g>')


def chip(name, x, y, h=26, size=12):
    w = 10 + 14 + 7 + int(len(name) * size * 0.61) + 10
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{INSET}" stroke="{BORDER}"/>'
         + icon(name, x + 10, y + (h - 14) / 2)
         + mono(x + 31, y + h / 2 + 4, name, size, MID, 'letter-spacing="0"'))
    return s, w


def sprite(seed, x, y, box, color):
    """Symmetric 8x8 invader sprite on a tinted tile, like a game icon."""
    h = hashlib.sha256(seed.encode()).digest()
    px = box // 10
    off = (box - px * 8) / 2
    d, bit = [], 0
    for r in range(8):
        for c in range(4):
            on = (h[bit // 8] >> (bit % 8)) & 1 or (c == 3 and r in (2, 3, 4))
            bit += 1
            if on and not (r == 0 and c < 2):
                for cc in (c, 7 - c):
                    d.append(f"M{x + off + cc * px} {y + off + r * px}h{px}v{px}h-{px}z")
    return (f'<rect x="{x}" y="{y}" width="{box}" height="{box}" rx="8" fill="{color}" fill-opacity=".14" '
            f'stroke="{color}" stroke-opacity=".35"/><path d="{"".join(d)}" fill="{color}"/>')


def put(name, data):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(data)


# ------------------------------------------------------------------ live data
def http(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (readme-bot)", **(headers or {})})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")


def fetch_calendar():
    page = http(f"https://github.com/users/{USER}/contributions")
    tips = {m.group(1): m.group(2) for m in re.finditer(
        r'<tool-tip[^>]*\bfor="(contribution-day-component-\d+-\d+)"[^>]*>\s*(No|[\d,]+)\s+contributions?', page)}
    days = []
    for m in re.finditer(r'<td\b([^>]*\bdata-date="[^"]+"[^>]*)>', page):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        if not re.match(r"contribution-day-component-\d+-\d+", a.get("id", "")):
            continue
        t = tips.get(a["id"], "No")
        days.append(dict(date=a["data-date"], level=int(a.get("data-level", "0")),
                         count=0 if t == "No" else int(t.replace(",", ""))))
    if len(days) < 300:
        raise RuntimeError("calendar parse failed")
    return sorted(days, key=lambda d: d["date"])


def streaks(days):
    cur = best = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        best = max(best, run)
    for d in reversed(days[:-1] if not days[-1]["count"] else days):
        if not d["count"]:
            break
        cur += 1
    return cur, best


def live():
    data, days = dict(FALLBACK), None
    try:
        days = fetch_calendar()
        cur, best = streaks(days)
        data.update(contributions=sum(d["count"] for d in days), current=cur, best=best,
                    active=sum(1 for d in days if d["count"]))
    except Exception as ex:
        print("calendar fallback:", ex)
    try:
        h = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}
        u = json.loads(http(f"https://api.github.com/users/{USER}", h))
        data.update(followers=u["followers"], repos=u["public_repos"])
    except Exception as ex:
        print("profile fallback:", ex)
    return data, days


# ------------------------------------------------------------------ panels
W = 880


def masthead(n):
    h = 176
    title = "THE A.H. KHAN TIMES"
    tw = pw(title, 5)
    tx = (W - tw) // 2
    b = panel(W, h)
    b += f'<path d="M32 44H{W - 32}M32 47H{W - 32}M32 {h - 44}H{W - 32}M32 {h - 41}H{W - 32}" stroke="{BORDER}"/>'
    b += mono(W / 2, 32, f"VOL. 2026 · No. {n:,} · BENGALURU · GITHUB.COM/{USER.upper()}", 11, DIM,
              'text-anchor="middle" letter-spacing="2"')
    b += f'<g class="up">{ptext(title, tx, 66, 5, TEXT)}</g>'
    b += f'<rect class="blink" x="{tx + tw + 10}" y="66" width="15" height="35" fill="{GREEN}"/>'
    b += (f'<text x="{W / 2}" y="{h - 18}" font-family="{MONO}" font-size="11" fill="{DIM}" text-anchor="middle" '
          f'letter-spacing="1"><tspan fill="{GREEN}" font-weight="700">SOFTWARE ENGINEER · AI &amp; ROBOTICS</tspan>'
          f'<tspan fill="{DIM}"> // ALL THE CODE THAT&#39;S FIT TO SHIP</tspan></text>')
    b += mono(W / 2, 122, "> cat ./front-page.md", 12, FAINT, 'text-anchor="middle"')
    put("masthead.svg", svg(W, h, b, "The A.H. Khan Times: software engineer, AI and robotics"))


def section(file, label, num):
    h = 52
    b = f'<g class="blink">{ptext(">", 0, 16, 3, GREEN)}</g>{ptext(label, 30, 16, 3, GREEN)}'
    x0 = 30 + pw(label, 3) + 18
    b += f'<path d="M{x0} 27H{W - 60}" stroke="{BORDER}" stroke-dasharray="4 6"/>'
    b += mono(W, 31, f"[{num:02d}]", 12, FAINT, 'text-anchor="end"')
    put(f"h-{file}.svg", svg(W, h, b, label.title()))


def about():
    lines = wrap(CONTENT["about"], 80)
    h = 192 + len(lines) * 22
    b = panel(W, h)
    b += ptext("> ABOUT", 32, 30, 2, GREEN)
    b += sans(32, 82, "A.H. Khan", 28, TEXT, 700)
    for i, line in enumerate(lines):
        b += sans(32, 112 + i * 22, line, 15, MID)
    b += mono(32, h - 26, "Bengaluru · NAFROK · AIxRobo · Ah Khan / Ra9", 11, FAINT)
    b += sprite("ahkhan-ra9", W - 32 - 112, (h - 112) // 2, 112, GREEN)
    put("about.svg", svg(W, h, b, "About A.H. Khan: " + CONTENT["about"]))


def stats(d):
    h = 104
    items = [(f"{d['contributions']:,}", "CONTRIBUTIONS"), (str(d["repos"]), "REPOSITORIES"),
             (f"{d['best']}D", "BEST STREAK"), ("30+", "CLIENT SITES"), ("2", "LABS RUNNING"),
             (str(d["followers"]), "FOLLOWERS")]
    b = panel(W, h)
    cw = (W - 48) / len(items)
    for i, (num, lab) in enumerate(items):
        x = 24 + i * cw + 12
        b += f'<g class="up" style="animation-delay:{i * .08:.2f}s">{ptext(num, x, 30, 3, TEXT)}'
        b += mono(x, 78, lab, 10, DIM) + "</g>"
        if i:
            b += f'<path d="M{24 + i * cw} 24V{h - 24}" stroke="{BORDER}"/>'
    put("stats.svg", svg(W, h, b, "By the numbers: " + ", ".join(f"{n} {l.lower()}" for n, l in items)))


def footer_row(x, y, names, meta, color):
    b = ""
    for n in names:
        b += icon(n, x, y - 11, 13)
        b += mono(x + 18, y, n, 11, DIM, 'letter-spacing="0"')
        x += 18 + int(len(n) * 7) + 16
    b += mono(x, y, f"· {meta}", 11, color, 'letter-spacing="0"')
    return b


def lead():
    L = CONTENT["lead"]
    lines = wrap(L["body"], 84)
    h = 192 + len(lines) * 22
    b = panel(W, h, L["color"])
    b += mono(32, 38, L["tag"], 11, L["color"], 'letter-spacing="2"')
    b += sans(32, 74, L["head"], 24, TEXT, 700)
    b += mono(32, 102, f"{USER}/{L['repo']}", 13, GREEN, 'letter-spacing="0"')
    for i, line in enumerate(lines):
        b += sans(32, 132 + i * 22, line, 15, MID)
    b += footer_row(32, h - 26, L["stack"], L["meta"], L["color"])
    b += mono(W - 32, 38, "OPEN REPO ↗", 11, FAINT, 'text-anchor="end" letter-spacing="2"')
    b += sprite(L["repo"], W - 32 - 72, 60, 72, L["color"])
    put("lead.svg", svg(W, h, b, f"Lead story: {L['head']}. {L['body']}"))


def card(c, w=430, h=232):
    b = panel(w, h, c["color"])
    b += sprite(c["title"], 24, 24, 56, c["color"])
    b += mono(96, 40, c["tag"], 10, c["color"], 'letter-spacing="2"')
    b += sans(96, 66, c["title"], 17, TEXT, 700)
    for i, line in enumerate(wrap(c["body"], 52)):
        b += sans(24, 108 + i * 20, line, 13.5, MID)
    b += f'<path d="M24 {h - 46}H{w - 24}" stroke="{BORDER}" stroke-dasharray="3 5"/>'
    b += footer_row(24, h - 20, c["stack"], c["meta"], c["color"])
    put(c["file"] + ".svg", svg(w, h, b, f"{c['title']}: {c['body']}"))


def brief(c, w=282, h=132):
    b = panel(w, h, c["color"])
    b += mono(20, 30, "IN BRIEF", 10, c["color"], 'letter-spacing="2"')
    b += sans(20, 54, c["title"], 15, TEXT, 700)
    for i, line in enumerate(wrap(c["body"], 36)):
        b += sans(20, 80 + i * 18, line, 12.5, DIM)
    put(c["file"] + ".svg", svg(w, h, b, f"{c['title']}: {c['body']}"))


def lab(c, w=430, h=224):
    b = panel(w, h, c["color"])
    b += sans(24, 50, c["title"], 22, TEXT, 700)
    b += mono(24, 70, c["tag"], 10, c["color"], 'letter-spacing="2"')
    for i, line in enumerate(wrap(c["body"], 52)):
        b += sans(24, 100 + i * 20, line, 13.5, MID)
    b += mono(w - 24, 40, c["url"] + " ↗", 11, FAINT, 'text-anchor="end"')
    put(c["file"] + ".svg", svg(w, h, b, f"{c['title']}, {c['tag'].lower()}: {c['body']}"))


def stack():
    rows = CONTENT["stack"]
    rh, top = 50, 20
    h = top * 2 + rh * len(rows)
    b = panel(W, h)
    k = 0
    for i, (label, names) in enumerate(rows):
        y = top + i * rh
        b += mono(28, y + 30, f"{i + 1:02d}", 11, FAINT)
        b += ptext(label, 58, y + 19, 2, GREEN)
        x = 250
        for n in names:
            s, cw = chip(n, x, y + 12)
            b += f'<g class="up" style="animation-delay:{k * .04:.2f}s">{s}</g>'
            x += cw + 8
            k += 1
        if i < len(rows) - 1:
            b += f'<path d="M24 {y + rh}H{W - 24}" stroke="{BORDER}" stroke-dasharray="3 5"/>'
    label = "Tech stack. " + " ".join(f"{l.title()}: {', '.join(n)}." for l, n in rows)
    put("stack.svg", svg(W, h, b, label))


def activity(d, days):
    h = 214
    b = panel(W, h)
    cell, gap, x0, y0 = 10, 3, 28, 52
    if days:
        first = datetime.date.fromisoformat(days[0]["date"])
        pad = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
        last_m = None
        for i, dd in enumerate(days):
            k = i + pad
            col, row = k // 7, k % 7
            x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
            b += (f'<rect class="up" style="animation-delay:{col * .018:.2f}s" x="{x}" y="{y}" width="{cell}" '
                  f'height="{cell}" rx="2" fill="{HEAT[dd["level"]]}"/>')
            m = dd["date"][5:7]
            if row == 0 and m != last_m and col < 51:
                b += mono(x, y0 - 12, datetime.date.fromisoformat(dd["date"]).strftime("%b").upper(), 9, FAINT, 'letter-spacing="0"')
                last_m = m
    lx = x0
    b += mono(lx, h - 20, "LESS", 9, FAINT)
    for i, c in enumerate(HEAT):
        b += f'<rect x="{lx + 36 + i * 14}" y="{h - 29}" width="10" height="10" rx="2" fill="{c}"/>'
    b += mono(lx + 36 + 5 * 14 + 4, h - 20, "MORE", 9, FAINT)
    sx = 744
    b += f'<path d="M{sx - 20} 28V{h - 28}" stroke="{BORDER}"/>'
    for i, (num, lab) in enumerate([(f"{d['current']} DAY" + ("" if d["current"] == 1 else "S"), "CURRENT STREAK"), (f"{d['best']} DAYS", "BEST STREAK"),
                                    (f"{d['contributions']:,}", "THIS YEAR")]):
        y = 30 + i * 58
        b += mono(sx, y + 8, lab, 9, DIM)
        b += ptext(num, sx, y + 18, 2, TEXT if i else GREEN)
    put("activity.svg", svg(W, h, b, f"Contribution activity: {d['contributions']} contributions in the last year, "
                                     f"{d['current']} day current streak, {d['best']} day best streak"))


def editorial():
    lines = wrap(CONTENT["editorial"], 82)
    h = 86 + len(lines) * 24
    b = panel(W, h, GREEN)
    b += ptext("\"", 30, 30, 4, GREEN, 'opacity=".6"')
    for i, line in enumerate(lines):
        b += sans(76, 50 + i * 24, line, 16, TEXT, 400, 'font-style="italic"')
    b += ptext("- A.H. KHAN", 76, h - 34, 2, DIM)
    put("editorial.svg", svg(W, h, b, "Editorial by A.H. Khan: " + CONTENT["editorial"]))


def classifieds():
    h = 92
    b = panel(W, h)
    b += ptext("CLASSIFIEDS", 32, 28, 2, GREEN)
    b += mono(32, 70, "WANTED: collaborators on agents, autonomy and civic tech. Apply within.", 12, MID, 'letter-spacing="0.5"')
    b += f'<rect class="blink" x="{32 + 72 * 7.7 + 6}" y="59" width="8" height="14" fill="{GREEN}"/>'
    put("classifieds.svg", svg(W, h, b, "Classifieds. Wanted: collaborators on agents, autonomy and civic tech."))
    for name in CONTENT["buttons"]:
        bw, bh = 132, 40
        bb = (f'<rect x="1" y="1" width="{bw - 2}" height="{bh - 2}" rx="8" fill="{PANEL}" stroke="{BORDER}"/>'
              f'<rect x="1" y="{bh - 5}" width="{bw - 2}" height="4" rx="2" fill="{GREEN2}" opacity=".7"/>')
        bb += ptext(name, (bw - pw(name, 2)) // 2, 12, 2, TEXT)
        put(f"btn-{name.lower()}.svg", svg(bw, bh, bb, name.title()))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    d, days = live()
    masthead(d["contributions"])
    for f, l, n in [("front", "FRONT PAGE", 1), ("labs", "THE LABS", 2), ("markets", "MARKETS", 3),
                    ("metro", "METRO", 4), ("activity", "ACTIVITY FORECAST", 5), ("editorial", "EDITORIAL", 6),
                    ("classifieds", "CLASSIFIEDS", 7)]:
        section(f, l, n)
    about(); stats(d); lead()
    for c in CONTENT["cards"]: card(c)
    for c in CONTENT["brief"]: brief(c)
    for c in CONTENT["labs"]: lab(c)
    stack(); activity(d, days); editorial(); classifieds()
    print("ok:", d)

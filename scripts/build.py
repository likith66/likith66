"""Draws the profile cards. Set MOCK=1 for sample data (local preview only)."""
import json, os, random, datetime as dt, urllib.request
from html import escape
USER = "likith66"
LIGHT = dict(bg="#fbf6ee", card="#ffffff", ink="#22201c", mute="#66615a", edge="#22201c", sh="#22201c",
             blue="#cfe6ff", green="#d6f2dc", orange="#ffe1b8", purple="#e7defc", pink="#ffd3cf", teal="#cdefef",
             heat=["#ebe9e4", "#d6f2dc", "#86d9a8", "#33bd74", "#228b57"])
DARK = dict(bg="#171a2e", card="#212645", ink="#f3f1ff", mute="#bbb8d4", edge="#090a14", sh="#07080f",
            blue="#274a7d", green="#215c3d", orange="#7a4e20", purple="#4c3d82", pink="#7c303d", teal="#1d5862",
            heat=["#373b5a", "#215c3d", "#329660", "#48c87c", "#6aeaa0"])
ACC = "#ff7a00"
ANIM = ("<style>.f{animation:f 5s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes f{0%,70%,100%{transform:none}82%{transform:translateY(-6px) rotate(-1.2deg)}92%{transform:translateY(-2px) rotate(.8deg)}}"
        "@media (prefers-reduced-motion:reduce){.f{animation:none}}</style>")
def floating(svg, delay=0): return f'{ANIM}<g class="f" style="animation-delay:{delay}s">{svg}</g>' 
FONTS = open(os.path.join(os.path.dirname(__file__), "fonts.css")).read()
SANS = "PF,'Baloo 2','Nunito','Trebuchet MS',sans-serif"
MONO = "'DM Mono',ui-monospace,Menlo,Consolas,monospace"

def T(x, y, s, size, fill, w=500, f=SANS, a="start"):
    return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{escape(str(s))}</text>'
def box(t, x, y, w, h, fill, r=14, off=4, rot=0):
    g = (f'<rect x="{x+off}" y="{y+off}" width="{w}" height="{h}" rx="{r}" fill="{t["sh"]}"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{t["edge"]}" stroke-width="2"/>')
    return f'<g transform="rotate({rot} {x+w/2} {y+h/2})">{g}</g>' if rot else g
def pill(t, x, y, s, fill, size=14):
    w = int(len(s) * size * .62) + 28
    return box(t, x, y, w, 30, fill, 9, 3) + T(x + w/2, y + 20, s, size, t["ink"], 600, a="middle"), w
def save(name, w, h, draw, panel=True):
    for mode, t in (("light", LIGHT), ("dark", DARK)):
        bg = ""
        if panel:
            bg = (f'<defs><pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.3" fill="{t["mute"]}" opacity=".25"/></pattern></defs>'
                  f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{t["bg"]}" stroke="{t["edge"]}" stroke-width="2"/>'
                  f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="17" fill="url(#d)"/>')
        open(f"assets/{name}-{mode}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{FONTS}</style>{bg}{draw(t)}</svg>')

def fetch():
    if os.getenv("MOCK"):
        today = dt.date.today()
        days = [(today - dt.timedelta(i), random.choice([0, 0, 1, 2, 4, 7, 12])) for i in range(370, -1, -1)]
        return dict(days=days, total=sum(n for _, n in days), repos=6, stars=0, followers=0)
    tok = os.getenv("GITHUB_TOKEN")
    if not tok: return None
    q = ('{user(login:"%s"){followers{totalCount} repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER){totalCount nodes{stargazerCount}}'
         ' contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}') % USER
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(), {"Authorization": "bearer " + tok})
    u = json.load(urllib.request.urlopen(r))["data"]["user"]
    c = u["contributionsCollection"]["contributionCalendar"]
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in c["weeks"] for d in w["contributionDays"]]
    return dict(days=days, total=c["totalContributions"], repos=u["repositories"]["totalCount"],
                stars=sum(n["stargazerCount"] for n in u["repositories"]["nodes"]), followers=u["followers"]["totalCount"])

def hero(t):
    o = box(t, 40, 52, 92, 92, t["bg"], 20, 6) + T(86, 121, "L", 66, t["ink"], 700, a="middle")
    o += f'<rect x="348" y="50" width="200" height="68" rx="12" fill="{t["pink"]}"/>'
    o += T(172, 104, "Hi, I\'m", 52, t["ink"], 700) + f'<text x="448" y="104" text-anchor="middle" textLength="172" lengthAdjust="spacingAndGlyphs" font-family="{SANS}" font-size="52" font-weight="700" fill="{t["ink"]}">Likith</text>'
    o += T(172, 148, "I build things for the web, in public.", 19, t["mute"])
    x = 172
    for s, c in [("web apps", "blue"), ("IPO tracking", "orange"), ("vision experiments", "purple"), ("small tools", "pink")]:
        p, w = pill(t, x, 172, s, t[c]); o += p; x += w + 12
    return o + floating(box(t, 716, 34, 130, 44, ACC, 10, 4, 5) + T(781, 63, "@likith66", 18, "#22201c", 700, a="middle"))

ICONS = dict(
    calendar="M4 6h16v14H4zM4 10h16M8 3v5M16 3v5",
    flame="M12 3c1 5 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4 3-6 1 2 2 2 2 2 1-2 1-4 1-7z",
    cup="M7 4h10v5a5 5 0 0 1-10 0zM7 6H4c0 3 1 4 3 4M17 6h3c0 3-1 4-3 4M12 14v4M8 20h8",
    folder="M3 6h7l2 3h9v10H3z",
    star="M12 3l2.7 5.8 6.3.8-4.6 4.3 1.2 6.1-5.6-3.1L6.400 20l1.200-6.100L3 9.600l6.300-.8z",
    people="M9 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM3 20c0-8 12-8 12 0zM16 5a3 3 0 0 1 0 6M18 14c2 1 3 3 3 6")
def icon(t, name, x, y):
    return f'<path transform="translate({x} {y})" d="{ICONS[name]}" fill="{ACC}" fill-opacity=".85" stroke="{t["ink"]}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>'

data = fetch()
def title(t, n, label):
    return f'<text x="46" y="62" fill="{t["ink"]}"><tspan font-family="{SANS}" font-size="22" font-weight="700">{n:,}</tspan><tspan dx="10" font-family="{MONO}" font-size="15">{label}</tspan></text>'
def waiting(t): return T(440, 80, "Stats appear after the next workflow run.", 17, t["mute"], f=MONO, a="middle")
def streaks(days):
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0; best = max(best, run)
    cur = 0
    for _, n in reversed(days if days[-1][1] else days[:-1]):
        if not n: break
        cur += 1
    return cur, best
def github(t):
    if not data: return waiting(t)
    cur, best = streaks(data["days"])
    o = T(30, 48, "On GitHub", 28, t["ink"], 700) + T(850, 46, f"redrawn every night · {dt.date.today():%d %b %Y}", 13, t["mute"], f=MONO, a="end")
    tiles = [(f'{data["total"]:,}', "contributions", "in the last year", "blue"), (f"{cur} days", "current", "streak", "green"),
             (f"{best} days", "longest streak", "this year", "orange"), (data["repos"], "public", "repos", "purple")]
    for i, (v, a, b, c) in enumerate(tiles):
        x = 30 + i * 208
        o += box(t, x, 72, 192, 132, t[c], rot=(-1, 1)[i % 2]) + icon(t, ("calendar", "flame", "cup", "folder")[i], x+152, 84) + T(x+16, 131, v, 30, t["ink"], 700) + T(x+16, 160, a, 13, t["ink"], f=MONO) + T(x+16, 180, b, 13, t["ink"], f=MONO)
    for i, (v, l, c) in enumerate([(data["stars"], "stars earned", "pink"), (data["followers"], "followers", "teal")]):
        x = 30 + i * 416
        o += box(t, x, 224, 400, 62, t[c], rot=(.6, -.6)[i]) + icon(t, ("star", "people")[i], x+22, 243) + f'<text x="{x+62}" y="265" fill="{t["ink"]}"><tspan font-family="{SANS}" font-size="28" font-weight="700">{v}</tspan><tspan dx="12" font-family="{MONO}" font-size="15">{l}</tspan></text>'
    return o
def heat(t):
    if not data: return waiting(t)
    days = data["days"]
    start = days[-1][0] - dt.timedelta(days=(days[-1][0].weekday()+1) % 7 + 25*7)
    sel = [(d, n) for d, n in days if d >= start]
    o = box(t, 28, 26, 820, 306, t["card"]) + title(t, sum(n for _, n in sel), "contributions in the last 6 months")
    mx = max([n for _, n in sel] + [1]); month = None
    for d, n in sel:
        w, r = divmod((d - start).days, 7); x, y = 46 + w*30.3, 100 + r*29
        if r == 0 and d.month != month:
            month = d.month; o += T(x, 90, f"{d:%b}", 13, t["mute"], f=MONO)
        lv = 0 if not n else min(4, 1 + int(3.99 * n / mx))
        o += f'<rect x="{x:.1f}" y="{y}" width="26" height="26" rx="6" fill="{t["heat"][lv]}"/>' + T(round(x+13, 1), y+17, n, 11, t["ink"] if lv < 3 else ("#0b1a12" if t is DARK else "#ffffff"), 600, MONO, "middle")
    o += T(46, 318, "contributions per day", 12, t["mute"], f=MONO) + T(724, 318, "Less", 12, t["mute"], f=MONO, a="end") + T(830, 318, "More", 12, t["mute"], f=MONO, a="end")
    return o + "".join(f'<rect x="{732+i*13}" y="308" width="11" height="11" rx="2" fill="{c}"/>' for i, c in enumerate(t["heat"]))
def line(t):
    if not data: return waiting(t)
    sel = data["days"][-30:]; mx = max([n for _, n in sel] + [4])
    pts = [(80 + i*25.8, 280 - n/mx*190) for i, (_, n) in enumerate(sel)]
    o = box(t, 28, 26, 820, 306, t["card"]) + title(t, sum(n for _, n in sel), "contributions in the last 30 days")
    for v in (0, mx//2, mx):
        y = 280 - v/mx*190
        o += f'<path d="M80 {y}H830" stroke="{t["mute"]}" opacity=".35" stroke-dasharray="5 5"/>' + T(68, y+4, v, 12, t["mute"], f=MONO, a="end")
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    o += f'<polygon points="80,280 {p} {pts[-1][0]:.1f},280" fill="{ACC}" opacity=".15"/><polyline points="{p}" fill="none" stroke="{ACC}" stroke-width="4" stroke-linejoin="round"/>'
    for (d, _), (x, y) in zip(sel, pts):
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{ACC}" stroke="{t["edge"]}" stroke-width="1.5"/>' + T(round(x, 1), 304, d.day, 11, t["mute"], f=MONO, a="middle")
    return o
def whoami(t):
    o = box(t, 28, 26, 820, 278, "#10111f" if t is DARK else "#1f1e30")
    o += "".join(f'<circle cx="{50+i*20}" cy="48" r="5.5" fill="{c}"/>' for i, c in enumerate(["#ff5a36", "#ffe1b8", "#33bd74"]))
    rows = [("$ whoami", "#33bd74"), ("likith · web developer", "#ffffff"), ("I build web apps and small browser tools.", "#c9c6e0"),
            ("$ cat now.txt", "#33bd74"), ("→ Sloth, a live Indian IPO tracker", "#ffe1b8"), ("→ Vision-Precomp, an experiment against screen blur", "#e7defc"), ("█", "#ffffff")]
    return o + "".join(T(52, 92 + i*32, s, 16, c, f=MONO) for i, (s, c) in enumerate(rows))
save("hero", 880, 244, hero); save("stats", 880, 314, github); save("graph", 880, 360, heat); save("line", 880, 360, line); save("whoami", 880, 330, whoami)
save("label", 880, 60, lambda t: box(t, 12, 8, 190, 42, t["orange"], rot=-1.5) + T(107, 38, "What I ship", 24, t["ink"], 700, a="middle"), False)
def app(t, name, tag, desc, tech, mark, c):
    o = box(t, 12, 12, 400, 236, t["card"], 18, 5) + box(t, 32, 34, 66, 66, t[c], 16, 0) + T(65, 79, mark, 32, t["ink"], 700, a="middle")
    o += T(116, 62, name, 24, t["ink"], 700) + pill(t, 116, 74, tag, t["green"], 12)[0] + T(32, 142, desc, 16, t["ink"])
    x = 32
    for s in tech:
        p, w = pill(t, x, 172, s, t[c], 12); o += p; x += w + 10
    return o + T(32, 230, "github.com/likith66", 12, t["mute"], f=MONO) + box(t, 362, 28, 32, 32, ACC, 9, 2) + T(378, 51, "↗", 20, "#22201c", 700, a="middle")
for slug, *a in [("ipo", "IPO-View", "live site", "Sloth: a live Indian IPO tracker.", ["JavaScript", "CSS"], "S", "blue"),
                 ("vision", "Vision-Precomp", "prototype", "Pre-filters text to offset myopic blur.", ["JavaScript", "HTML"], "V", "purple"),
                 ("text", "Text-Separator", "tool", "Split text and copy each field.", ["HTML", "JavaScript"], "T", "orange")]:
    save(slug, 430, 264, lambda t: floating(app(t, *a), {"ipo": 0, "vision": .6, "text": 1.2}[slug]), False)

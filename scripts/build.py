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
ACC = "#5b5bf0"
SANS = "Fredoka,'Baloo 2','Nunito','Trebuchet MS',sans-serif"
MONO = "'DM Mono',ui-monospace,Menlo,Consolas,monospace"

def T(x, y, s, size, fill, w=500, f=SANS, a="start"):
    return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{escape(str(s))}</text>'
def box(t, x, y, w, h, fill, r=14, off=4, rot=0):
    g = (f'<rect x="{x+off}" y="{y+off}" width="{w}" height="{h}" rx="{r}" fill="{t["sh"]}"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{t["edge"]}" stroke-width="2"/>')
    return f'<g transform="rotate({rot} {x+w/2} {y+h/2})">{g}</g>' if rot else g
def pill(t, x, y, s, fill, size=14):
    w = int(len(s) * size * .62) + 26
    return box(t, x, y, w, 30, fill, 9, 3) + T(x + w/2, y + 20, s, size, t["ink"], 600, a="middle"), w
def save(name, w, h, draw, panel=True):
    for mode, t in (("light", LIGHT), ("dark", DARK)):
        bg = ""
        if panel:
            bg = (f'<defs><pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.3" fill="{t["mute"]}" opacity=".25"/></pattern></defs>'
                  f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{t["bg"]}" stroke="{t["edge"]}" stroke-width="2"/>'
                  f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="17" fill="url(#d)"/>')
        open(f"assets/{name}-{mode}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{bg}{draw(t)}</svg>')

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
    o += f'<rect x="350" y="50" width="170" height="68" rx="12" fill="{t["pink"]}"/>'
    o += f'<text x="172" y="104" font-family="{SANS}" font-size="56" font-weight="700" fill="{t["ink"]}">Hi, I\'m <tspan x="360" textLength="150" lengthAdjust="spacingAndGlyphs">Likith</tspan></text>'
    o += T(172, 148, "I build things for the web, in public.", 19, t["mute"])
    x = 172
    for s, c in [("web apps", "blue"), ("IPO tracking", "orange"), ("vision experiments", "purple"), ("small tools", "pink")]:
        p, w = pill(t, x, 172, s, t[c]); o += p; x += w + 12
    return o + box(t, 716, 34, 130, 44, ACC, 10, 4, 5) + T(781, 63, "@likith66", 18, "#ffffff", 700, a="middle")

data = fetch()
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
        o += box(t, x, 72, 192, 132, t[c], rot=(-1, 1)[i % 2]) + T(x+16, 131, v, 36, t["ink"], 700) + T(x+16, 160, a, 14, t["ink"], f=MONO) + T(x+16, 180, b, 14, t["ink"], f=MONO)
    for i, (v, l, c) in enumerate([(data["stars"], "stars earned", "pink"), (data["followers"], "followers", "teal")]):
        x = 30 + i * 416
        o += box(t, x, 224, 400, 62, t[c], rot=(.6, -.6)[i]) + T(x+24, 266, v, 30, t["ink"], 700) + T(x+90, 262, l, 15, t["ink"], f=MONO)
    return o
def heat(t):
    if not data: return waiting(t)
    days = data["days"]
    start = days[-1][0] - dt.timedelta(days=(days[-1][0].weekday()+1) % 7 + 25*7)
    sel = [(d, n) for d, n in days if d >= start]
    o = box(t, 28, 26, 820, 306, t["card"]) + T(46, 62, f"{sum(n for _, n in sel):,}", 22, t["ink"], 700) + T(120, 62, "contributions in the last 6 months", 15, t["ink"], f=MONO)
    mx = max([n for _, n in sel] + [1]); month = None
    for d, n in sel:
        w, r = divmod((d - start).days, 7); x, y = 46 + w*30.3, 100 + r*29
        if r == 0 and d.month != month:
            month = d.month; o += T(x, 90, f"{d:%b}", 13, t["mute"], f=MONO)
        lv = 0 if not n else min(4, 1 + int(3.99 * n / mx))
        o += f'<rect x="{x:.1f}" y="{y}" width="26" height="26" rx="6" fill="{t["heat"][lv]}"/>' + T(round(x+13, 1), y+17, n, 11, t["ink"] if lv < 3 else ("#0b1a12" if t is DARK else "#ffffff"), 600, MONO, "middle")
    return o + T(46, 320, "contributions per day", 12, t["mute"], f=MONO)
def line(t):
    if not data: return waiting(t)
    sel = data["days"][-30:]; mx = max([n for _, n in sel] + [4])
    pts = [(80 + i*25.8, 280 - n/mx*190) for i, (_, n) in enumerate(sel)]
    o = box(t, 28, 26, 820, 306, t["card"]) + T(46, 62, f"{sum(n for _, n in sel):,}", 22, t["ink"], 700) + T(120, 62, "contributions in the last 30 days", 15, t["ink"], f=MONO)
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
    return o + T(32, 230, "github.com/likith66", 12, t["mute"], f=MONO) + box(t, 362, 28, 32, 32, ACC, 9, 2) + T(378, 51, "↗", 20, "#ffffff", 700, a="middle")
for slug, *a in [("ipo", "IPO-View", "live site", "Sloth: a live Indian IPO tracker.", ["JavaScript", "CSS"], "S", "blue"),
                 ("vision", "Vision-Precomp", "prototype", "Pre-filters text to offset myopic blur.", ["JavaScript", "HTML"], "V", "purple"),
                 ("text", "Text-Separator", "tool", "Split text and copy each field.", ["HTML", "JavaScript"], "T", "orange")]:
    save(slug, 430, 264, lambda t: app(t, *a), False)

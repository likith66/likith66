"""Draws the profile. Edit ../config.json and ../REPOS.md, not this file.
Set MOCK=1 for sample data (local preview only)."""
import base64, glob, io, json, mimetypes, os, random, re, textwrap, datetime as dt, urllib.request
from html import escape
CFG = json.load(open("config.json", encoding="utf-8"))
USER, LIGHT, DARK, ACC = CFG["username"], CFG["light"], CFG["dark"], CFG["accent"]
ON_ACC = CFG["on_accent"]
SECS = CFG["animation"]["float_seconds"]
ANIM = (f"<style>.f{{animation:f {SECS}s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}"
        "@keyframes f{0%,70%,100%{transform:none}82%{transform:translateY(-6px) rotate(-1.2deg)}92%{transform:translateY(-2px) rotate(.8deg)}}"
        "@media (prefers-reduced-motion:reduce){.f{animation:none}}</style>")
def floating(svg, delay=0):
    if not CFG["animation"]["float_cards"]: return svg
    return f'{ANIM}<g class="f" style="animation-delay:{delay}s">{svg}</g>'
def data_uri(path, mime=None):
    return f"data:{mime or mimetypes.guess_type(path)[0]};base64," + base64.b64encode(open(path, "rb").read()).decode()
def fonts():
    custom = {w: p for w, p in CFG["font"].items() if p}
    if not custom: return open("scripts/fonts.css").read()
    return "".join(f"@font-face{{font-family:PF;font-weight:{w};src:url({data_uri(p, 'font/' + p.rsplit('.', 1)[-1])})}}" for w, p in custom.items())
FONTS = fonts()
SANS = "PF,'Baloo 2','Nunito','Trebuchet MS',sans-serif"
MONO = CFG["mono_font"]

def T(x, y, s, size, fill, w=500, f=SANS, a="start"):
    return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{escape(str(s))}</text>'
def box(t, x, y, w, h, fill, r=14, off=4, rot=0):
    g = (f'<rect x="{x+off}" y="{y+off}" width="{w}" height="{h}" rx="{r}" fill="{t["sh"]}"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{t["edge"]}" stroke-width="2"/>')
    return f'<g transform="rotate({rot} {x+w/2} {y+h/2})">{g}</g>' if rot else g
def pill(t, x, y, s, fill, size=14):
    w = int(len(s) * size * .62) + 28
    return box(t, x, y, w, 30, fill, 9, 3) + T(x + w/2, y + 20, s, size, t["ink"], 600, a="middle"), w
# irregular shapes, drawn around (0,0) with a radius of roughly 1
SHAPES = [
    "M.9-.3C1.2.2.7.5.3.5S-.2 1-.7.7-.8.1-1-.3-.6-1-.1-.7.6-.8.9-.3Z",
    "M-1 0C-1-.6-.4-.5 0-.4S.8-.9 1.1-.3.8.5.3.4-.2.8-.6.7-1 .4-1 0Z",
    "M0-1C.5-1 .3-.3.8-.1S1 .8.4.9 0 .4-.5.6-1.1.3-.8-.2-.5-1 0-1Z",
    "M-.2-.9C.4-.7 1.1-.8 1-.1S.2.2.2.7-.7 1.2-.8.5-.3.1-.7-.4-.7-1-.2-.9Z"]
def blobs(w, h, view=None, still=False):
    b = CFG["blob"]
    if not b["enabled"]: return ""
    spots = [(.08, .2), (.88, .78), (.62, .12), (.28, .88), (.46, .5), (.97, .3)]
    css, shapes = "", ""
    for i in range(min(b["count"], len(spots))):
        x, y = spots[i]; dx, dy = (90, -70, -110, 120, 80, -90)[i], (35, -30, 45, -35, -40, 40)[i]
        r = b["size"] * (1, 1.15, .8, .9, .75, .85)[i]
        if not still: css += (f".b{i}{{animation:b{i} {b['seconds'] + i*3}s ease-in-out infinite alternate}}"
                f"@keyframes b{i}{{0%{{transform:translate(0,0) rotate(0) scale(1)}}50%{{transform:translate({dx*.6}px,{dy}px) rotate({60 + i*20}deg) scale(1.18,.86)}}100%{{transform:translate({dx}px,{-dy*.4}px) rotate({130 + i*25}deg) scale(.9,1.12)}}}}")
        shapes += f'<g transform="translate({w*x:.0f} {h*y:.0f})"><g class="b{i}"><path d="{SHAPES[i % len(SHAPES)]}" transform="scale({r:.0f})" fill="{ACC}"/></g></g>'
    fade = defs = ""
    if view and not still:   # tiles load at different moments, so keep blobs away from the seams where tiles meet
        vx, vy, vw, vh = view
        defs = (f'<filter id="fe" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="22"/></filter>'
                f'<mask id="fm" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}"><rect x="{vx+40}" y="{vy+40}" width="{vw-80}" height="{vh-80}" fill="#fff" filter="url(#fe)"/></mask>')
        fade = ' mask="url(#fm)"'
    return (f"<style>{css}@media (prefers-reduced-motion:reduce){{[class^=b]{{animation:none!important}}}}</style>"
            f'<defs>{defs}<filter id="soft" filterUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><feGaussianBlur stdDeviation="{b["blur"]}"/></filter>'
            f'<clipPath id="panel"><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="17"/></clipPath></defs>'
            f'<g clip-path="url(#panel)"{fade}><g filter="url(#soft)" opacity="{b["opacity"]}">{shapes}</g></g>')

def save(name, w, h, draw, panel=True, view=None, still=False):
    for mode, t in (("light", LIGHT), ("dark", DARK)):
        bg = ""
        if panel:
            bg = (f'<defs><pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.3" fill="{t["mute"]}" opacity=".25"/></pattern></defs>'
                  f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{t["bg"]}" stroke="{t["edge"]}" stroke-width="2"/>'
                  f'{blobs(w, h, view, still)}<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="17" fill="url(#d)"/>')
        open(f"assets/{name}-{mode}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{(view or (0, 0, w, h))[2]}" height="{(view or (0, 0, w, h))[3]}" viewBox="{" ".join(map(str, view or (0, 0, w, h)))}"><style>{FONTS}</style>{bg}{draw(t)}</svg>')

def fetch():
    if os.getenv("MOCK"):
        today = dt.date.today()
        days = [(today - dt.timedelta(i), random.choice([0, 0, 1, 2, 4, 7, 12])) for i in range(370, -1, -1)]
        return dict(days=days, total=sum(n for _, n in days), repos=6, stars=0, followers=0, list=[], joined=2021, ever=2400)
    tok = os.getenv("GITHUB_TOKEN")
    if not tok: return None
    q = ('{user(login:"%s"){createdAt followers{totalCount} repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,orderBy:{field:PUSHED_AT,direction:DESC}){totalCount nodes{name description homepageUrl stargazerCount languages(first:3,orderBy:{field:SIZE,direction:DESC}){nodes{name}} repositoryTopics(first:1){nodes{topic{name}}} readme:object(expression:"HEAD:README.md"){... on Blob{text}}}}'
         ' contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}') % USER
    def ask(query):
        r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(), {"Authorization": "bearer " + tok})
        return json.load(urllib.request.urlopen(r))["data"]["user"]
    u = ask(q)
    joined, now = int(u["createdAt"][:4]), dt.date.today().year
    years = " ".join('y%d:contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%d-12-31T23:59:59Z"){contributionCalendar{totalContributions}}' % (y, y, y) for y in range(joined, now + 1))
    ever = sum(v["contributionCalendar"]["totalContributions"] for v in ask('{user(login:"%s"){%s}}' % (USER, years)).values())
    c = u["contributionsCollection"]["contributionCalendar"]
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in c["weeks"] for d in w["contributionDays"]]
    nodes = u["repositories"]["nodes"]
    return dict(days=days, joined=joined, ever=ever, total=c["totalContributions"], repos=u["repositories"]["totalCount"],
                stars=sum(n["stargazerCount"] for n in nodes), followers=u["followers"]["totalCount"], list=nodes)

def hero(t):
    logo = CFG["logo"]
    o = box(t, 40, 52, 92, 92, t["bg"], 20, 6)
    if logo["image"]: o += f'<image x="48" y="60" width="76" height="76" href="{data_uri(logo["image"])}"/>'
    else: o += T(86, 121, logo["letter"], 66, t["ink"], 700, a="middle")
    name = CFG["name"]; nw = min(int(len(name) * 28.7), 300)
    o += f'<rect x="340" y="50" width="{nw+28}" height="68" rx="12" fill="{t["pink"]}"/>'
    for x, w, s in ((172, 154, "Hi, I\'m"), (354, nw, name)):
        o += f'<text x="{x}" y="104" textLength="{w}" lengthAdjust="spacingAndGlyphs" font-family="{SANS}" font-size="52" font-weight="700" fill="{t["ink"]}">{escape(s)}</text>'
    o += T(172, 148, CFG["tagline"], 19, t["mute"])
    x = 172
    for i, s in enumerate(CFG["tags"]):
        p, w = pill(t, x, 172, s, t[("blue", "orange", "purple", "pink")[i % 4]]); o += p; x += w + 12
    handle = USER
    return o + floating(box(t, 716, 34, 130, 44, ACC, 10, 4, 5) + T(781, 63, handle, 18 if len(handle) < 12 else 13, ON_ACC, 700, a="middle"))

ICONS = dict(
    chart="M4 13h4v7H4zM10 4h4v16h-4zM16 9h4v11h-4z",
    calendar="M4 6h16v14H4zM4 10h16M8 3v5M16 3v5",
    flame="M12 3c1 5 6 6 6 11a6 6 0 0 1-12 0c0-3 2-4 3-6 1 2 2 2 2 2 1-2 1-4 1-7z",
    cup="M7 4h10v5a5 5 0 0 1-10 0zM7 6H4c0 3 1 4 3 4M17 6h3c0 3-1 4-3 4M12 14v4M8 20h8",
    folder="M3 6h7l2 3h9v10H3z",
    star="M12 3l2.7 5.8 6.3.8-4.6 4.3 1.2 6.1-5.6-3.1L6.400 20l1.200-6.100L3 9.600l6.300-.8z",
    people="M9 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM3 20c0-8 12-8 12 0zM16 5a3 3 0 0 1 0 6M18 14c2 1 3 3 3 6")
def icon(t, name, x, y):
    return f'<path transform="translate({x} {y})" d="{ICONS[name]}" fill="{ACC}" fill-opacity=".85" stroke="{t["iconInk"]}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>'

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
    tiles = [(f'{data["total"]:,}', "contributions", "in the last year", "blue"), (f"{cur} day{'' if cur == 1 else 's'}", "current", "streak", "green"),
             (f"{best} day{'' if best == 1 else 's'}", "longest streak", "this year", "orange"),
             (f'{data["ever"]:,}', "contributions", f'since {data["joined"]}', "purple")]
    for i, (v, a, b, c) in enumerate(tiles):
        x = 30 + i * 208
        o += box(t, x, 72, 192, 132, t[c], rot=(-1, 1)[i % 2]) + icon(t, ("calendar", "flame", "cup", "chart")[i], x+152, 84) + T(x+16, 131, v, 30, t["ink"], 700) + T(x+16, 160, a, 13, t["ink"], f=MONO) + T(x+16, 180, b, 13, t["ink"], f=MONO)
    for i, (v, l, c) in enumerate([(data["repos"], "public repos", "purple"), (data["stars"], "stars earned", "pink"), (data["followers"], "followers", "teal")]):
        x = 30 + i * 278
        o += box(t, x, 224, 264, 62, t[c], rot=(.6, -.6, .6)[i]) + icon(t, ("folder", "star", "people")[i], x+22, 243) + f'<text x="{x+62}" y="265" fill="{t["ink"]}"><tspan font-family="{SANS}" font-size="28" font-weight="700">{v}</tspan><tspan dx="12" font-family="{MONO}" font-size="15">{l}</tspan></text>'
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
    area = f'points="80,280 {p} {pts[-1][0]:.1f},280"'
    o += f'<polygon {area} fill="{t["card"]}"/><polygon {area} fill="{ACC}" opacity=".18"/>'
    shadow = "".join(f"M{a[0]+4:.1f} {a[1]+4:.1f}L{b[0]+4:.1f} {b[1]+4:.1f}" for k, (a, b) in enumerate(zip(pts, pts[1:])) if sel[k][1] or sel[k+1][1])
    if shadow: o += f'<path d="{shadow}" fill="none" stroke="{t["sh"]}" stroke-width="4" stroke-linecap="round"/>'
    o += f'<polyline points="{p}" fill="none" stroke="{ACC}" stroke-width="4" stroke-linejoin="round"/>'
    for (d, _), (x, y) in zip(sel, pts):
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{ACC}" stroke="{t["edge"]}" stroke-width="1.5"/>' + T(round(x, 1), 304, d.day, 11, t["mute"], f=MONO, a="middle")
    return o
def whoami(t):
    o = box(t, 28, 26, 820, 278, "#10111f" if t is DARK else "#1f1e30")
    o += "".join(f'<circle cx="{50+i*20}" cy="48" r="5.5" fill="{c}"/>' for i, c in enumerate(["#ff5a36", "#ffe1b8", "#33bd74"]))
    rows = CFG["whoami"][:6]
    def colour(s): return "#33bd74" if s.startswith("$") else "#ffe1b8" if s.startswith("→") else "#ffffff"
    o += "".join(T(52, 92 + i*32, s, 16, colour(s), f=MONO) for i, s in enumerate(rows))
    y = 92 + len(rows)*32
    return (o + T(52, y, "$", 16, "#33bd74", f=MONO)
            + "<style>.cur{animation:blink 1.06s step-end infinite}@keyframes blink{50%{opacity:0}}@media (prefers-reduced-motion:reduce){.cur{animation:none}}</style>"
            + f'<rect class="cur" x="70" y="{y-14}" width="9" height="18" fill="#ffffff"/>')
def app(t, name, tag, desc, tech, mark, c, colours):
    o = box(t, 12, 12, 400, 236, t["card"], 18, 5) + box(t, 32, 34, 66, 66, t[c], 16, 0) + T(65, 79, mark, 32, t["ink"], 700, a="middle")
    o += T(116, 62, name, 24 if len(name) <= 16 else 17, t["ink"], 700)
    if tag: o += pill(t, 116, 74, tag, t["green"], 12)[0]
    for i, row in enumerate(textwrap.wrap(desc, 42, max_lines=2, placeholder="…")):
        o += T(32, 132 + i*22, row, 15, t["ink"])
    x = 32
    for s in tech[:3]:
        p, w = pill(t, x, 176, s, t[colours[s]], 12); o += p; x += w + 10
    return o + T(32, 232, f"github.com/{USER}", 12, t["mute"], f=MONO) + box(t, 362, 28, 32, 32, ACC, 9, 2) + T(378, 51, "↗", 20, ON_ACC, 700, a="middle")

def selection():
    """Syncs REPOS.md with the public repos (ticks are kept) and returns the ticked names in order."""
    text = open("REPOS.md", encoding="utf-8").read()
    live = [r["name"] for r in (data or {}).get("list", [])]
    known = re.findall(r"^- \[([ xX])\] (\S+)", text, re.M)
    if live:
        known = [(m, n) for m, n in known if n in live or m.lower() == "x"]   # keep ticks if a repo is briefly missing
        known += [(" ", n) for n in live if n not in {k for _, k in known}]
        head = re.split(r"^- \[", text, maxsplit=1, flags=re.M)[0].rstrip()
        open("REPOS.md", "w", encoding="utf-8").write(head + "\n\n" + "".join(f"- [{m}] {n}\n" for m, n in known))
    return [n for m, n in known if m.lower() == "x" and (n in live or not live)]

def readme_summary(text):
    """First ordinary paragraph of a README, as plain text."""
    for block in re.split(r"\n\s*\n", text or ""):
        block = " ".join(l for l in block.splitlines() if not l.lstrip().startswith(("#", "<", "!", "[!", "|", "```", "-")))
        block = re.sub(r"\[([^\]]*)\]\([^)]*\)|[*_`>]", lambda m: m.group(1) or "", block).strip()
        if block: return block
    return ""

def project(repo, r):
    """What the repo says about itself wins; config.json only fills gaps."""
    c = CFG.get("projects", {}).get(repo, {})
    topics = [n["topic"]["name"] for n in (r.get("repositoryTopics") or {}).get("nodes", [])]
    tech = [n["name"] for n in (r.get("languages") or {}).get("nodes", [])] or c.get("tech", [])
    tag = (topics[0] if topics else "") or c.get("tag") or ("live site" if r.get("homepageUrl") else "")
    desc = r.get("description") or c.get("description") or readme_summary((r.get("readme") or {}).get("text"))
    return dict(name=repo, tag=tag[:18], desc=desc, tech=tech[:3], mark=c.get("mark", repo[0].upper()))

def pic(n, alt, w="100%", phone=None):
    p = phone and (f'<source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="assets/{phone}-dark.svg">'
                   f'<source media="(max-width: 600px)" srcset="assets/{phone}-light.svg">') or ""
    return f'<picture>{p}<source media="(prefers-color-scheme: dark)" srcset="assets/{n}-dark.svg"><img src="assets/{n}-light.svg" width="{w}" alt="{escape(alt)}"></picture>'

for f in glob.glob("assets/*.svg"): os.remove(f)
on = CFG["sections"]
parts = []
def section(name, h, draw, alt, panel=True):
    save(name, 880, h, draw, panel); parts.append(pic(name, alt))
section("hero", 244, hero, f'Hi, I\'m {CFG["name"]}. {CFG["tagline"]}')
LABELS = dict(linkedin="LinkedIn", instagram="Instagram", x="X", youtube="YouTube", website="Website", email="Email")
badges = []
for n, (key, url) in enumerate((k, v.strip()) for k, v in CFG.get("social", {}).items() if v.strip()):
    label = LABELS.get(key, key.title())
    if key == "email" and not url.startswith("mailto:"): url = "mailto:" + url
    elif key != "email" and "://" not in url: url = "https://" + url
    w = int(len(label) * 15 * .62) + 28
    save("social-" + key, w + 8, 40, lambda t: pill(t, 2, 3, label, t[("blue", "orange", "purple", "pink")[n % 4]], 15)[0], False)
    badges.append(f'<a href="{escape(url)}">{pic("social-" + key, label, str(w + 8))}</a>')
if badges: parts.append('<p align="center">\n' + "\n".join(badges) + "\n</p>")
if on["stats"]: section("stats", 314, github, "On GitHub")
if on["graph"]: section("graph", 360, heat, "Contributions in the last 6 months")
if on["line_chart"]: section("line", 360, line, "Contributions in the last 30 days")
if on["whoami"]: section("whoami", 330, whoami, " ".join(CFG["whoami"]))
info = {r["name"]: r for r in (data or {}).get("list", [])}
projects = [project(n, info.get(n, {})) for n in selection()]
if projects:
    langs = sorted({l for p in projects for l in p["tech"]})
    palette = ["blue", "orange", "pink", "teal", "purple", "green"]
    random.Random(7).shuffle(palette)   # fixed seed: mixed colours that don't change every night
    colours = {l: palette[i % len(palette)] for i, l in enumerate(langs)}
    height = 90 + 264 * ((len(projects) + 1) // 2) + 10
    rows = (len(projects) + 1) // 2
    def tile(name, view, draw, alt, repo=None, title=""):
        # every tile shows its own window onto the same panel, so dots, blobs and border line up
        save(name, 880, height, draw, view=view)
        save(name + "-phone", 880, height, draw, view=view, still=True)   # phones: still blobs, so tiles can't drift apart
        width = f"{int(view[2] / 880 * 1000000) / 10000}%"
        img = pic(name, alt, width, name + "-phone").replace("<img ", '<img align="top" ')
        return f'<a href="https://github.com/{USER}/{repo}" title="{escape(title)}">{img}</a>' if repo else img
    def heading(t): return box(t, 30, 22, 190, 42, t["orange"], rot=-1.5) + T(125, 52, "What I ship", 24, t["ink"], 700, a="middle")
    lines = [tile("ship-head", (0, 0, 880, 80), heading, "What I ship")]
    for row in range(rows):
        y = 80 + 264 * row
        h = height - y if row == rows - 1 else 264
        pair = list(enumerate(projects))[row*2:row*2+2]
        cells = []
        for i, p in pair:
            x = 225 if len(pair) == 1 else 8 + 434 * (i % 2)
            def draw(t, i=i, p=p, x=x):
                card = app(t, p["name"], p["tag"], p["desc"], p["tech"], p["mark"], ("blue", "purple", "orange", "pink", "teal")[i % 5], colours)
                return f'<g transform="translate({x} {y})">{floating(card, round(i * .6, 1))}</g>'
            view = (225, y, 430, h) if len(pair) == 1 else (440 * (i % 2), y, 440, h)
            cells.append(tile("ship-" + p["name"], view, draw, p["name"], p["name"], p["desc"]))
        if len(pair) == 1:
            blank = lambda t: ""
            cells = [tile(f"ship-left{row}", (0, y, 225, h), blank, "")] + cells + [tile(f"ship-right{row}", (655, y, 225, h), blank, "")]
        lines.append("".join(cells))
    parts.append("<p>" + "<br>".join(lines) + "</p>")
parts.append('<p align="center"><sub>Redrawn every night by a GitHub Action</sub></p>')
open("README.md", "w", encoding="utf-8").write("\n\n".join(parts) + "\n")

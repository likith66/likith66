"""Draws the profile cards. Stats need GITHUB_TOKEN; without it that card shows a placeholder."""
import json, os, urllib.request, datetime
from html import escape
USER="likith66"
THEMES={"light":dict(bg="#ffffff",fg="#14213d",mute="#5c677d",line="#d9dee8",acc="#0f766e"),
        "dark":dict(bg="#0f1624",fg="#eef2f8",mute="#93a0b8",line="#26324a",acc="#2dd4bf")}
def text(x,y,s,size,color,w=400): return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{color}">{escape(s)}</text>'
def save(name,w,h,draw):
    for mode,t in THEMES.items():
        svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="ui-monospace,Menlo,Consolas,monospace">'
             f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="2"/>{draw(t)}</svg>')
        open(f"assets/{name}-{mode}.svg","w").write(svg)
def stats():
    tok=os.getenv("GITHUB_TOKEN")
    if not tok: return None
    q='{user(login:"%s"){repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'%USER
    r=urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":q}).encode(),{"Authorization":"bearer "+tok})
    return json.load(urllib.request.urlopen(r))["data"]["user"]
save("hero",880,200,lambda t: text(40,85,"Hi, I'm Likith.",44,t["fg"],700)+text(40,128,"I build things for the web, in public.",20,t["mute"])+f'<rect x="40" y="152" width="90" height="6" rx="3" fill="{t["acc"]}"/>')
save("whoami",880,190,lambda t: text(32,45,"$ whoami",18,t["acc"],700)+text(32,80,"likith · web developer",17,t["fg"])+text(32,110,"Building: Sloth, a live Indian IPO tracker",17,t["fg"])+text(32,140,"Experimenting: pre-filtering on-screen text against blur",17,t["fg"])+text(32,170,"Mostly: JavaScript, HTML, CSS",17,t["mute"]))
for slug,title,a,b in [("ipo","IPO-View (Sloth)","Live Indian IPO tracker.","JavaScript"),("vision","Vision-Precomp","Prototype: offset myopic blur.","JavaScript"),("text","Text-Separator","Split text and copy each field.","HTML")]:
    save(slug,430,140,lambda t: text(24,42,title,20,t["fg"],700)+text(24,76,a,15,t["mute"])+text(24,114,b,14,t["acc"],700))
s=stats()
def graph(t):
    if not s: return text(32,95,"Stats appear after the first workflow run.",17,t["mute"])
    c=s["contributionsCollection"]["contributionCalendar"]
    out=text(32,38,f'{c["totalContributions"]:,} contributions in the last year · {s["repositories"]["totalCount"]} public repos',17,t["fg"],700)
    for i,wk in enumerate(c["weeks"][-53:]):
        for j,d in enumerate(wk["contributionDays"]):
            n=d["contributionCount"]; op=1 if not n else min(.35+n*.13,1)
            out+=f'<rect x="{32+i*15.4:.1f}" y="{58+j*15}" width="12" height="12" rx="3" fill="{t["acc"] if n else t["line"]}" opacity="{op}"/>'
    return out
save("stats",880,180,graph)

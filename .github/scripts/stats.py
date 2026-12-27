"""Draws stats, trophies and languages cards (Catppuccin Mocha) into assets/."""
import datetime as dt, json, os, sys, urllib.request
from html import escape
USER = "mrx7014"
BASE, MANTLE, S0, TEXT, SUB = "#1e1e2e", "#181825", "#313244", "#cdd6f4", "#a6adc8"
MAUVE, PINK, PEACH, YEL, GREEN, TEAL, BLUE, RED = "#cba6f7", "#f5c2e7", "#fab387", "#f9e2af", "#a6e3a1", "#94e2d5", "#89b4fa", "#f38ba8"
COL = [MAUVE, BLUE, GREEN, PEACH, PINK, TEAL, YEL, RED]

def T(x, y, s, z, c=TEXT, w=500, a="start"):
    return f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{a}">{escape(str(s))}</text>'

def save(name, h, title, body):
    os.makedirs("assets", exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{h}" viewBox="0 0 640 {h}" font-family="ui-monospace,Menlo,Consolas,monospace">'
           '<style>.f{animation:f 3s ease-in-out infinite}@keyframes f{50%{transform:translateY(-6px)}}.p{animation:p 2.5s ease-in-out infinite}@keyframes p{50%{opacity:.6}}.g{animation:g 3s linear infinite}@keyframes g{from{transform:translateX(-120px)}to{transform:translateX(760px)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
           f'<rect width="640" height="{h}" rx="16" fill="{BASE}"/>' + T(24, 38, title, 22, MAUVE, 700) + body + "</svg>")
    open(f"assets/{name}.svg", "w", encoding="utf-8").write(svg)

def draw(d):
    body = ""
    for i, (label, value) in enumerate(d["stats"]):
        x, y = 16 + (i % 3) * 205, 58 + (i // 3) * 96
        body += f'<rect x="{x}" y="{y}" width="198" height="86" rx="12" fill="{S0}"/>'
        body += f'<g class="p" style="animation-delay:{i*.3}s">' + T(x + 99, y + 42, value, 32, COL[i % 8], 800, "middle") + "</g>"
        body += T(x + 99, y + 68, label, 15, SUB, 500, "middle")
    save("stats", 58 + (len(d["stats"]) + 2) // 3 * 96 + 6, "GitHub stats", body)

    body = ""
    for i, (label, value, steps) in enumerate(d["trophies"]):
        x, y = 16 + (i % 3) * 205, 58 + (i // 3) * 176
        rank = sum(value >= s for s in steps)
        name, c = [("Starter", SUB), ("Bronze", PEACH), ("Silver", BLUE), ("Gold", YEL), ("Mocha", MAUVE)][rank]
        body += f'<rect x="{x}" y="{y}" width="198" height="166" rx="12" fill="{MANTLE}" stroke="{c}" stroke-width="2"/>'
        body += (f'<g class="f" style="animation-delay:{i*.4}s"><g transform="translate({x+99} {y+16})" fill="{c}"><path d="M-22 0H22V16A22 22 0 0 1 -22 16Z"/>'
                 f'<path d="M-22 6C-40 6 -36 28 -18 28M22 6C40 6 36 28 18 28" fill="none" stroke="{c}" stroke-width="5"/>'
                 '<path d="M-5 36H5V48H16V56H-16V48H-5Z"/></g></g>')
        body += T(x + 99, y + 100, label, 17, TEXT, 700, "middle") + T(x + 99, y + 128, value, 24, c, 800, "middle")
        body += T(x + 99, y + 152, name, 14, SUB, 500, "middle")
    save("trophies", 58 + (len(d["trophies"]) + 2) // 3 * 176 + 6, "Trophy shelf", body)

    if not d["langs"]:
        save("langs", 190, "Languages across my repos",
             T(24, 58, "No language data yet", 16, SUB))
        return
    total = sum(n for _, n in d["langs"])
    x, body, legend = 24, "", ""
    for i, (lang, n) in enumerate(d["langs"]):
        w = 592 * n / total
        body += f'<rect x="{x:.1f}" y="58" width="{w:.1f}" height="18" fill="{COL[i % 8]}"/>'
        x += w
        lx, ly = 24 + (i % 3) * 205, 110 + (i // 3) * 32
        legend += f'<circle cx="{lx+7}" cy="{ly-5}" r="7" fill="{COL[i % 8]}"/>' + T(lx + 22, ly, f"{lang} {n/total:.0%}", 16)
    shine = '<clipPath id="bar"><rect x="24" y="58" width="592" height="18"/></clipPath><g clip-path="url(#bar)"><rect class="g" y="58" width="80" height="18" fill="#fff" opacity=".35"/></g>'
    save("langs", 190, "Languages across my repos", body + shine + legend)

def make(stars, followers, repos, top, langs, extra=(), extra_trophies=()):
    return {"stats": [("Total stars", stars), ("Followers", followers), ("Own repos", repos), ("Top repo stars", top), *extra],
            "trophies": [("Stars", stars, (10, 50, 200, 1000)), ("Followers", followers, (10, 50, 200, 1000)),
                         ("Repositories", repos, (5, 20, 50, 100)), *extra_trophies],
            "langs": langs}

def api(url, payload=None):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required")
    req = urllib.request.Request("https://api.github.com/" + url, data=json.dumps(payload).encode() if payload else None,
                                 headers={"Authorization": "Bearer " + token,
                                          "Accept": "application/vnd.github+json",
                                          "User-Agent": "mrx7014-profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def live():
    user = api(f"users/{USER}")
    repos, page = [], 1
    while True:
        batch = api(f"users/{USER}/repos?per_page=100&page={page}")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"]]
    count = {}
    for r in own:
        if r["language"]:
            count[r["language"]] = count.get(r["language"], 0) + 1
    q = 'query{user(login:"%s"){pullRequests{totalCount} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}' % USER
    u = api("graphql", {"query": q})["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    best = run = 0
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            run = run + 1 if day["contributionCount"] else 0
            best = max(best, run)
    years = dt.date.today().year - int(user["created_at"][:4])
    prs, total = u["pullRequests"]["totalCount"], cal["totalContributions"]
    return make(sum(r["stargazers_count"] for r in own), user["followers"], len(own),
                max((r["stargazers_count"] for r in own), default=0),
                sorted(count.items(), key=lambda k: -k[1])[:6],
                [("Contributions, 1y", total), ("Longest streak, days", best)],
                [("Contributions", total, (50, 250, 1000, 3000)), ("Pull requests", prs, (1, 10, 50, 200)), ("Years on GitHub", years, (1, 3, 5, 10))])

if __name__ == "__main__":
    draw(live())

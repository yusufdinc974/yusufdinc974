"""Generate assets/contrib-dark.svg and assets/contrib-light.svg: a contribution
calendar for the last year, drawn from the GitHub GraphQL API.

Usage: python gen_graph.py <username> <output_dir>
Requires GITHUB_TOKEN in the environment.
"""
import json, os, sys, urllib.request

USER, OUT = sys.argv[1], sys.argv[2]
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionCount } }
      }
    }
  }
}
"""

def fetch():
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
        "Content-Type": "application/json",
        "User-Agent": "profile-graph",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(str(data["errors"]))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

cal = fetch()
weeks = cal["weeks"]
total = cal["totalContributions"]
peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=0) or 1

THEMES = {
    "dark": dict(levels=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"], text="#8b949e", strong="#e6edf3"),
    "light": dict(levels=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"], text="#57606a", strong="#1f2328"),
}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
CELL, GAP = 11, 3
STEP = CELL + GAP
LEFT, TOP = 34, 44
W = LEFT + len(weeks) * STEP + 8
H = TOP + 7 * STEP + 34

def level(n):
    if n <= 0:
        return 0
    return min(4, 1 + (n - 1) * 4 // peak)

os.makedirs(OUT, exist_ok=True)
for theme, T in THEMES.items():
    out = []
    font = "font-family=\"-apple-system,'Segoe UI',Helvetica,Arial,sans-serif\""
    out.append(f'<text x="{LEFT}" y="22" {font} font-size="14" font-weight="600" fill="{T["strong"]}">{total} contributions in the last year</text>')
    last_x = -100
    for wi, w in enumerate(weeks):
        days = w["contributionDays"]
        x = LEFT + wi * STEP
        month = int(days[0]["date"][5:7]) - 1
        if wi == 0 or int(weeks[wi - 1]["contributionDays"][0]["date"][5:7]) - 1 != month:
            if x - last_x >= 40:
                out.append(f'<text x="{x}" y="{TOP - 8}" {font} font-size="10" fill="{T["text"]}">{MONTHS[month]}</text>')
                last_x = x
        for d in days:
            y = TOP + d["weekday"] * STEP
            n = d["contributionCount"]
            out.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{T["levels"][level(n)]}"><title>{n} on {d["date"]}</title></rect>')
    for label, wd in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        out.append(f'<text x="0" y="{TOP + wd * STEP + 9}" {font} font-size="10" fill="{T["text"]}">{label}</text>')
    ly = TOP + 7 * STEP + 18
    lx = W - 8 - (5 * STEP) - 70
    out.append(f'<text x="{lx}" y="{ly + 9}" {font} font-size="10" fill="{T["text"]}">Less</text>')
    for i, c in enumerate(T["levels"]):
        out.append(f'<rect x="{lx + 30 + i * STEP}" y="{ly}" width="{CELL}" height="{CELL}" rx="2" fill="{c}"/>')
    out.append(f'<text x="{lx + 30 + 5 * STEP + 4}" y="{ly + 9}" {font} font-size="10" fill="{T["text"]}">More</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="GitHub contribution graph">' + "".join(out) + "</svg>" + chr(10))
    with open(os.path.join(OUT, f"contrib-{theme}.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
print("total", total, "weeks", len(weeks), "peak", peak)

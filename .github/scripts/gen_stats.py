"""Generate assets/stats.svg: a pixel-art stats card from public GitHub data.

Usage: python gen_stats.py <username> <output_dir>
Reads GITHUB_TOKEN from the environment if set (higher rate limit).
Counts only public, non-fork repositories. Jupyter Notebook is left out of the
language chart because notebook output inflates its byte count.
"""
import json, os, sys, urllib.request

USER, OUT = sys.argv[1], sys.argv[2]
EXCLUDE_LANGS = {"Jupyter Notebook"}

def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

user = api(f"/users/{USER}")
repos = [r for r in api(f"/users/{USER}/repos?per_page=100&type=owner") if not r["fork"] and not r["private"]]
stars = sum(r["stargazers_count"] for r in repos)
langs = {}
for r in repos:
    for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
        if k not in EXCLUDE_LANGS:
            langs[k] = langs.get(k, 0) + v
total = sum(langs.values()) or 1
top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]

FONT_SRC = """
A|.###.|#...#|#...#|#####|#...#|#...#|#...#
B|####.|#...#|#...#|####.|#...#|#...#|####.
C|.###.|#...#|#....|#....|#....|#...#|.###.
D|####.|#...#|#...#|#...#|#...#|#...#|####.
E|#####|#....|#....|####.|#....|#....|#####
F|#####|#....|#....|####.|#....|#....|#....
G|.###.|#...#|#....|#.###|#...#|#...#|.####
H|#...#|#...#|#...#|#####|#...#|#...#|#...#
I|#####|..#..|..#..|..#..|..#..|..#..|#####
J|..###|...#.|...#.|...#.|...#.|#..#.|.##..
K|#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#
L|#....|#....|#....|#....|#....|#....|#####
M|#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#
N|#...#|##..#|#.#.#|#..##|#...#|#...#|#...#
O|.###.|#...#|#...#|#...#|#...#|#...#|.###.
P|####.|#...#|#...#|####.|#....|#....|#....
Q|.###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#
R|####.|#...#|#...#|####.|#.#..|#..#.|#...#
S|.####|#....|#....|.###.|....#|....#|####.
T|#####|..#..|..#..|..#..|..#..|..#..|..#..
U|#...#|#...#|#...#|#...#|#...#|#...#|.###.
V|#...#|#...#|#...#|#...#|#...#|.#.#.|..#..
W|#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#
X|#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#
Y|#...#|#...#|.#.#.|..#..|..#..|..#..|..#..
Z|#####|....#|...#.|..#..|.#...|#....|#####
0|.###.|#...#|#..##|#.#.#|##..#|#...#|.###.
1|..#..|.##..|..#..|..#..|..#..|..#..|.###.
2|.###.|#...#|....#|...#.|..#..|.#...|#####
3|.###.|#...#|....#|..##.|....#|#...#|.###.
4|...#.|..##.|.#.#.|#..#.|#####|...#.|...#.
5|#####|#....|####.|....#|....#|#...#|.###.
6|..##.|.#...|#....|####.|#...#|#...#|.###.
7|#####|....#|...#.|..#..|.#...|.#...|.#...
8|.###.|#...#|#...#|.###.|#...#|#...#|.###.
9|.###.|#...#|#...#|.####|....#|...#.|.##..
%|##..#|##.#.|...#.|..#..|.#...|#.##.|#..##
+|.....|..#..|..#..|#####|..#..|..#..|.....
.|.....|.....|.....|.....|.....|.##..|.##..
"""
FONT = {l.split("|")[0]: l.split("|")[1:] for l in FONT_SRC.strip().splitlines()}

def rect(x, y, w, h, c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'

def text(s, x, y, px, color):
    out, cx = [], x
    for ch in s.upper():
        if ch == " " or ch not in FONT:
            cx += (4 if ch == " " else 6) * px
            continue
        for r, row in enumerate(FONT[ch]):
            c = 0
            while c < 5:
                if row[c] == "#":
                    c2 = c
                    while c2 < 5 and row[c2] == "#":
                        c2 += 1
                    out.append(rect(cx + c * px, y + r * px, (c2 - c) * px, px, color))
                    c = c2
                else:
                    c += 1
        cx += 6 * px
    return "".join(out)

def width(s, px):
    return sum(4 * px if ch == " " else 6 * px for ch in s) - px

THEMES = {
    "dark": dict(outer="#2e2a6e", inner="#0f1230", title="#7df9ff", label="#9be7ff", value="#ffd166", rule="#2e2a6e",
                 name="#e2e8f0", empty="#1d1b4d", pct="#ffd166",
                 on=["#7df9ff", "#7df9ff", "#6bd6ff", "#a78bfa", "#a78bfa", "#d36bff", "#d36bff", "#d36bff", "#ff9f43", "#ff9f43", "#ffd166", "#ffd166"]),
    "light": dict(outer="#c4b5fd", inner="#f5f3ff", title="#4f46e5", label="#4338ca", value="#b45309", rule="#ddd6fe",
                  name="#1e1b4b", empty="#e4defc", pct="#b45309",
                  on=["#2563eb", "#2563eb", "#3b82f6", "#6366f1", "#6366f1", "#8b5cf6", "#8b5cf6", "#a855f7", "#d946ef", "#d946ef", "#f59e0b", "#f59e0b"]),
}
SEG = 12
os.makedirs(OUT, exist_ok=True)
for theme, T in THEMES.items():
    parts = [rect(0, 0, 1000, 250, T["outer"]), rect(4, 4, 992, 242, T["inner"])]
    parts.append(text("STATS", 28, 22, 5, T["title"]))
    rows = [("PUBLIC REPOS", len(repos)), ("STARS EARNED", stars), ("FOLLOWERS", user["followers"]), ("LANGUAGES", len(langs))]
    for i, (label, val) in enumerate(rows):
        y = 80 + i * 40
        parts.append(text(label, 28, y, 4, T["label"]))
        v = str(val)
        parts.append(text(v, 440 - width(v, 4), y, 4, T["value"]))
        for x in range(28, 440, 12):
            parts.append(rect(x, y + 32, 6, 2, T["rule"]))
    for y in range(20, 232, 10):
        parts.append(rect(478, y, 4, 5, T["rule"]))
    parts.append(text("TOP LANGUAGES", 520, 22, 5, T["title"]))
    for i, (name, size) in enumerate(top):
        y = 78 + i * 31
        pct = size * 100 / total
        parts.append(text(name[:11], 520, y, 3, T["name"]))
        filled = max(1, round(size / top[0][1] * SEG))
        for s_ in range(SEG):
            parts.append(rect(724 + s_ * 17, y - 1, 14, 18, T["on"][s_] if s_ < filled else T["empty"]))
        parts.append(text(f"{round(pct)}%", 936, y, 3, T["pct"]))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 250" width="1000" height="250" '
           'shape-rendering="crispEdges" role="img" aria-label="GitHub stats and top languages"><title>GitHub stats and top languages</title>'
           + "".join(parts) + "</svg>" + chr(10))
    with open(os.path.join(OUT, f"stats-{theme}.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
print("repos", len(repos), "stars", stars, "followers", user["followers"], "top", [(n, round(s * 100 / total)) for n, s in top])

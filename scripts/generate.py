
#!/usr/bin/env python3
"""Generates personalized GitHub profile SVGs for Shivam Pandey."""

import base64
import json
import os
import sys
import random
import datetime as dt
from html import escape
from urllib.request import Request, urlopen

HERE = os.path.dirname(os.path.abspath(__file__))
USER = os.environ.get("GH_USER", "shivampandey2006")
NAME = "Shivam Pandey"
OUT = os.environ.get("PROFILE_IMG_DIR", os.path.join(HERE, "..", "img"))
STATIC = os.environ.get("STATIC") == "1"

BG, CARD, LINE, YEL = "#0e0e11", "#15151a", "#26262d", "#fff500"
INK, SOFT, MUTE, DIM = "#f1f1ec", "#b9b9c0", "#9d9da5", "#7f7f88"


def b64(name):
    path = os.path.join(HERE, "fonts", name)
    if not os.path.isfile(path):
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


CSS = (
    f"@font-face{{font-family:'SG';src:url(data:font/woff2;base64,{b64('sg.woff2')}) format('woff2')}}"
    f"@font-face{{font-family:'JB';src:url(data:font/woff2;base64,{b64('jb.woff2')}) format('woff2')}}"
    ".s{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}"
    ".m{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}"
)

if not STATIC:
    CSS += (
        ".up{animation:up .7s cubic-bezier(.2,.8,.2,1) both}"
        "@keyframes up{from{opacity:0;transform:translateY(12px)}}"
        ".ty{animation:ty .5s steps(18) both}"
        "@keyframes ty{from{clip-path:inset(0 100% 0 0)}}"
        ".bl{animation:bl 1.1s steps(1) infinite}"
        "@keyframes bl{50%{opacity:0}}"
        ".tg{transform-box:fill-box;transform-origin:center;animation:tg .6s cubic-bezier(.34,1.56,.64,1) .7s both}"
        "@keyframes tg{from{opacity:0;transform:rotate(-14deg) scale(.6)}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    )


# ---------- helpers ----------

def T(x, y, s, cls="s", size=16, weight=400, fill=INK,
      anchor=None, ls=None, extra=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    l = f' letter-spacing="{ls}"' if ls is not None else ""
    return (
        f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}"{a}{l} {extra}>'
        f'{escape(str(s))}</text>'
    )


def frame(w, h, body, label, grid=True, rx=22):
    g = (
        '<defs><pattern id="g" width="22" height="22" '
        'patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r="1.2" fill="#1e1e25"/>'
        '</pattern></defs>'
    ) if grid else ""

    bgr = (
        f'<rect width="{w}" height="{h}" rx="{rx}" fill="{BG}"/>'
        + (f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#g)"/>' if grid else "")
        + f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx-.5}" fill="none" stroke="{LINE}"/>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{escape(label)}">'
        f'<style>{CSS}</style>{g}{bgr}{body}</svg>'
    )


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def up(delay, inner):
    return f'<g class="up" style="animation-delay:{delay}s">{inner}</g>'


def pill(x, y, label, hot=False):
    w = len(label) * 8.4 + 30
    return (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="36" rx="18" '
        f'fill="{CARD}" stroke="{YEL if hot else LINE}"/>'
        + T(x + 15, y + 23, label, "m", 14, 400, INK),
        x + w + 10
    )


# ---------- GitHub data ----------

QUERY = """
query($login:String!){
  user(login:$login){
    followers{totalCount}
    contributionsCollection{
      contributionCalendar{
        totalContributions
        weeks{
          contributionDays{
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch():
    token = os.environ.get("GH_TOKEN")

    if not token:
        raise SystemExit(
            "Missing GH_TOKEN. Set your GitHub token in the environment."
        )

    req = Request(
        "https://api.github.com/graphql",
        data=json.dumps({
            "query": QUERY,
            "variables": {"login": USER}
        }).encode(),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-readme"
        }
    )

    with urlopen(req) as response:
        data = json.load(response)

    if data.get("errors"):
        raise SystemExit(f"GitHub API error: {data['errors']}")

    user = data.get("data", {}).get("user")

    if user is None:
        raise SystemExit(f"GitHub user not found: {USER}")

    return user


def demo():
    rnd = random.Random(11)
    today = dt.date.today()
    start = today - dt.timedelta(days=today.isoweekday() % 7 + 52 * 7)
    weeks = []

    for w in range(53):
        days = []

        for d in range(7):
            date = start + dt.timedelta(days=w * 7 + d)

            if date <= today:
                n = 0 if rnd.random() < .3 else rnd.randint(1, 14)
                days.append({
                    "date": date.isoformat(),
                    "contributionCount": n
                })

        weeks.append({"contributionDays": days})

    total = sum(
        d["contributionCount"]
        for w in weeks
        for d in w["contributionDays"]
    )

    return {
        "followers": {"totalCount": 7},
        "contributionsCollection": {
            "contributionCalendar": {
                "totalContributions": total,
                "weeks": weeks
            }
        }
    }


def all_days(u):
    return [
        d
        for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    ]


# ---------- Hero ----------

def hero():
    shield = (
        f'<g class="up" transform="translate(40,52) scale(.72)">'
        f'<path d="M46 18 H154 V122 C154 152 130 170 100 182 C70 170 46 152 46 122 Z" '
        f'fill="none" stroke="{INK}" stroke-width="9"/>'
        f'<rect x="62" y="34" width="76" height="8" fill="{YEL}"/>'
        + T(100, 138, "S", "s", 104, 800, INK, "middle")
        + '</g>'
    )

    pills, x = [], 208

    for i, lab in enumerate([
        "frontend developer",
        "React.js + C++",
        "UIT-RGPV Bhopal"
    ]):
        p, x = pill(x, 214, lab, i == 0)
        pills.append(p)

    tag_txt = f"@{USER}"
    tw = len(tag_txt) * 10.2 + 36
    tx = 1152 - tw

    tag = (
        f'<g class="tg"><g transform="rotate(4 {tx+tw/2:.0f} 66)">'
        f'<rect x="{tx:.0f}" y="42" width="{tw:.0f}" height="48" rx="12" fill="{YEL}"/>'
        + T(f"{tx+18:.0f}", 73, tag_txt, "m", 17, 700, BG)
        + '</g></g>'
    )

    body = (
        shield
        + T(206, 118, "Hi, I'm", "s up", 68, 800, INK,
            ls=-2.4, extra='style="animation-delay:.1s"')
        + f'<rect x="410" y="60" width="246" height="76" rx="12" fill="{YEL}" class="up"/>'
        + T(422, 118, NAME, "s up", 68, 800, BG,
            ls=-2.4, extra='style="animation-delay:.2s"')
        + T(
            208, 176,
            "B.Tech CSE student at UIT-RGPV Bhopal. Focused on frontend development.",
            "s up", 23, 400, SOFT,
            extra='style="animation-delay:.3s"'
        )
        + up(.45, "".join(pills))
        + tag
    )

    return frame(
        1200, 300, body,
        "Hi, I'm Shivam Pandey. B.Tech CSE student at UIT-RGPV Bhopal, focused on frontend development."
    )


# ---------- Buttons ----------

def button(label, primary):
    w, h = 140, 46
    fill, stroke, ink = (
        (YEL, YEL, BG) if primary else (CARD, LINE, INK)
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{escape(label)}">'
        f'<style>{CSS}</style>'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" '
        f'fill="{fill}" stroke="{stroke}"/>'
        + T(22, 29, label, "m", 17, 700, ink)
        + '</svg>'
    )


# ---------- Statistics ----------

def stats(u):
    days = all_days(u)
    total = u["contributionsCollection"]["contributionCalendar"]["totalContributions"]

    months_data = {}

    for d in days:
        key = d["date"][:7]
        months_data[key] = months_data.get(key, 0) + d["contributionCount"]

    mk = max(months_data, key=months_data.get)
    mname = dt.date.fromisoformat(mk + "-01").strftime("%B %Y")

    best = max(days, key=lambda d: d["contributionCount"])
    bdate = dt.date.fromisoformat(best["date"]).strftime("%d %b %Y").lstrip("0")

    cards = [
        (f"{total:,}", ["contributions in", "the last year"], True),
        (f"{months_data[mk]:,}", ["my most productive month,", mname], False),
        (f"{best['contributionCount']:,}", ["my record for a single day,", bdate], False)
    ]

    b = [
        T(48, 72, "On GitHub", "s up", 34, 800, INK, ls=-1),
        T(
            1152, 70,
            f"redrawn every night · {dt.date.today().strftime('%d %b %Y').lstrip('0')}",
            "m up", 14, 400, DIM, "end"
        )
    ]

    for i, (num, lines, hot) in enumerate(cards):
        x = 48 + i * 376

        inner = (
            f'<rect x="{x}" y="108" width="352" height="168" rx="16" '
            f'fill="{YEL if hot else CARD}" stroke="{YEL if hot else LINE}"/>'
            + T(x + 22, 182, num, "s", 66, 800,
                BG if hot else INK, ls=-2.4)
            + T(x + 22, 220, lines[0], "m", 14, 400,
                "#3d3b12" if hot else MUTE)
            + T(x + 22, 242, lines[1], "m", 14, 400,
                "#3d3b12" if hot else MUTE)
        )

        b.append(up(.15 + i * .1, inner))

    return frame(
        1200, 316, "".join(b),
        f"On GitHub: {total:,} contributions in the last year."
    )


# ---------- Heatmap ----------

def heatmap(u):
    weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"][-26:]

    vals = sorted(
        d["contributionCount"]
        for w in weeks
        for d in w["contributionDays"]
        if d["contributionCount"] > 0
    )

    total = sum(
        d["contributionCount"]
        for w in weeks
        for d in w["contributionDays"]
    )

    q = [vals[int(len(vals) * f)] if vals else 1 for f in (.25, .5, .75)]

    def lvl(n):
        if n == 0:
            return 0
        if n <= q[0]:
            return 1
        if n <= q[1]:
            return 2
        if n <= q[2]:
            return 3
        return 4

    pal = [CARD, "#33320f", "#6b6a14", "#b3b00f", YEL]
    cell, px, py, x0, y0 = 36, 42.4, 40, 48, 150

    b = [
        f'<text x="48" y="72" class="s up" font-weight="800" '
        f'letter-spacing="-1" fill="{INK}">'
        f'<tspan font-size="34" fill="{YEL}">{total:,}</tspan>'
        f'<tspan font-size="24" font-weight="600" dx="10">'
        f'contributions in the last 6 months</tspan></text>'
    ]

    last_m, last_x = None, -99

    for wi, w in enumerate(weeks):
        first = dt.date.fromisoformat(w["contributionDays"][0]["date"])

        if first.month != last_m:
            if wi - last_x >= 3:
                b.append(T(
                    f"{x0 + wi * px:.0f}", 126,
                    first.strftime("%b"), "m", 14, 400, DIM
                ))
                last_x = wi

            last_m = first.month

        for d in w["contributionDays"]:
            dow = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            n = d["contributionCount"]
            l = lvl(n)

            x, y = x0 + wi * px, y0 + dow * py
            ink = BG if l >= 3 else (SOFT if l == 2 else DIM)

            b.append(
                f'<rect x="{x:.1f}" y="{y}" width="{cell}" '
                f'height="{cell-4}" rx="6" fill="{pal[l]}"/>'
            )

            if n:
                b.append(T(
                    f"{x + cell/2:.1f}", y + 21,
                    n, "m", 12, 700, ink, "middle"
                ))

    b.append(T(48, 456, "contributions per day", "m", 14, 400, DIM))

    lx = 1152 - 5 * 22 - 90
    b.append(T(lx, 456, "less", "m", 14, 400, DIM))

    for i, c in enumerate(pal):
        b.append(
            f'<rect x="{lx+46+i*22}" y="443" width="16" height="16" '
            f'rx="4" fill="{c}"/>'
        )

    b.append(T(1152, 456, "more", "m", 14, 400, DIM, "end"))

    return frame(
        1200, 488, "".join(b),
        f"{total:,} contributions per day in the last 6 months"
    )


# ---------- Monthly chart ----------

def months(u):
    agg = {}

    for d in all_days(u):
        agg[d["date"][:7]] = agg.get(d["date"][:7], 0) + d["contributionCount"]

    keys = sorted(agg)[-12:]
    mx = max([agg[k] for k in keys] + [1])
    top = max(keys, key=lambda k: agg[k])

    base, maxh, slot = 340, 200, 92

    b = [
        T(48, 72, "Month by month", "s up", 34, 800, INK, ls=-1),
        T(1152, 70, "contributions per month", "m up", 14, 400, DIM, "end"),
        f'<line x1="48" y1="{base}" x2="1152" y2="{base}" stroke="{LINE}"/>'
    ]

    for i, k in enumerate(keys):
        cx = 48 + slot * i + slot / 2
        h = max(5, int(agg[k] / mx * maxh)) if agg[k] else 5

        fill = YEL if k == top else ("#b3b00f" if agg[k] else LINE)

        bar = (
            f'<rect x="{cx-28:.0f}" y="{base-h}" width="56" '
            f'height="{h}" rx="8" fill="{fill}"/>'
            + (
                T(f"{cx:.0f}", base-h-10, f"{agg[k]:,}",
                  "m", 13, 700, SOFT, "middle")
                if agg[k] else ""
            )
        )

        b.append(up(.1 + i * .04, bar))

        b.append(T(
            f"{cx:.0f}", base + 28,
            dt.date.fromisoformat(k + "-01").strftime("%b"),
            "m", 14, 400, MUTE, "middle"
        ))

        if i == len(keys) - 1:
            b.append(T(
                f"{cx:.0f}", base + 46,
                "so far", "m", 11, 400, DIM, "middle"
            ))

    return frame(1200, 414, "".join(b), "Contributions per month, last 12 months")


# ---------- Terminal ----------

def terminal(u):
    rows = [
        (112, "cmd", "whoami"),
        (146, "b", "shivam pandey  ·  B.Tech CSE student"),
        (180, "soft", "Focused on frontend development and problem solving."),
        (226, "cmd", "cat now.txt"),
        (260, "b", "→ second-year CSE student at UIT-RGPV Bhopal"),
        (294, "b", "→ building frontend projects with React.js"),
        (328, "b", "→ learning backend with Node.js, Express.js and MongoDB"),
        (374, "cmd", "cat stack.txt"),
        (408, "soft", "React.js  ·  Node.js  ·  Express.js  ·  MongoDB  ·  C++  ·  DSA")
    ]

    b = [
        f'<rect x="24" y="24" width="1152" height="472" rx="14" fill="#121217" stroke="{LINE}"/>',
        '<circle cx="50" cy="52" r="6" fill="#ff6b6b"/>'
        '<circle cx="70" cy="52" r="6" fill="#3a3a42"/>'
        f'<circle cx="90" cy="52" r="6" fill="{YEL}"/>',
        T(600, 57, f"{NAME.lower()}@github: ~", "m", 14, 400, DIM, "middle"),
        f'<line x1="24" y1="76" x2="1176" y2="76" stroke="{LINE}"/>'
    ]

    for i, (y, kind, s) in enumerate(rows):
        delay = f"{.4 + i * .35:.2f}"

        if kind == "cmd":
            g = (
                T(64, y, "$", "m", 18, 700, YEL)
                + T(90, y, s, "m", 18, 700, INK)
            )
        else:
            g = T(
                64, y, s, "m", 18,
                700 if kind == "b" else 400,
                INK if kind == "b" else SOFT
            )

        b.append(f'<g class="ty" style="animation-delay:{delay}s">{g}</g>')

    b.append(T(64, 454, "$", "m", 18, 700, YEL))
    b.append(f'<rect x="88" y="438" width="11" height="20" fill="{YEL}" class="bl"/>')

    return frame(
        1200, 520, "".join(b),
        f"whoami: {NAME}, B.Tech CSE student focused on frontend development."
    )


# ---------- GitHub followers ----------

def follow_gh(u):
    n = u["followers"]["totalCount"]

    goal = next(
        (g for g in (10, 25, 50, 100, 250, 500, 1000, 5000) if g > n),
        n + 1000
    )

    pct = n / goal

    b = [
        T(28, 48, "GitHub", "m", 14, 400, DIM),
        f'<rect x="444" y="26" width="118" height="34" rx="17" fill="{YEL}"/>'
        + T(503, 48, "follow →", "m", 14, 700, BG, "middle"),
        T(28, 130, f"{n:,}", "s", 66, 800, INK, ls=-2.4),
        T(28 + len(f"{n:,}") * 37 + 14, 130, "followers", "s", 24, 600, SOFT),
        f'<rect x="28" y="160" width="534" height="10" rx="5" fill="#1e1e25"/>',
        f'<rect x="28" y="160" width="{max(10, 534*pct):.0f}" height="10" rx="5" fill="{YEL}"/>',
        T(28, 196, f"{pct*100:.0f}% of {goal:,} followers, next milestone", "m", 14, 400, DIM)
    ]

    return frame(590, 224, "".join(b), f"{n} followers on GitHub, follow")


# ---------- LinkedIn ----------

def connect_li():
    b = [
        T(28, 48, "LinkedIn", "m", 14, 400, DIM),
        f'<rect x="444" y="26" width="118" height="34" rx="17" fill="{CARD}" stroke="{LINE}"/>'
        + T(503, 48, "connect →", "m", 14, 700, INK, "middle"),
        T(28, 122, "Let's connect", "s", 50, 800, INK, ls=-1.6),
        T(28, 168, "Always up for talking web dev,", "m", 14, 400, MUTE),
        T(28, 190, "projects and learning in public.", "m", 14, 400, MUTE)
    ]

    return frame(590, 224, "".join(b), "Let's connect on LinkedIn")


# ---------- Tech stack ----------

def stack():
    chips = [
        "React.js",
        "Node.js",
        "Express.js",
        "MongoDB",
        "C++",
        "DSA"
    ]

    b = [
        T(48, 72, "Stack", "s up", 34, 800, INK, ls=-1),
        T(1152, 70, "tools I build with", "m up", 14, 400, DIM, "end")
    ]

    x = 48

    for i, c in enumerate(chips):
        w = len(c) * 9.6 + 56

        inner = (
            f'<rect x="{x:.0f}" y="112" width="{w:.0f}" height="46" '
            f'rx="14" fill="{CARD}" stroke="{YEL if i == 0 else LINE}"/>'
            f'<circle cx="{x+24:.0f}" cy="135" r="5" fill="{YEL}"/>'
            + T(f"{x+40:.0f}", 141, c, "m", 16, 700, INK)
        )

        b.append(up(.1 + i * .06, inner))
        x += w + 14

    return frame(
        1200, 184, "".join(b),
        "Stack: React.js, Node.js, Express.js, MongoDB, C++, DSA"
    )


# ---------- Main ----------

def main():
    u = demo() if "--demo" in sys.argv else fetch()

    write("hero.svg", hero())
    write("btn-github.svg", button("GitHub", True))
    write("btn-linkedin.svg", button("LinkedIn", False))
    write("stats.svg", stats(u))
    write("heatmap.svg", heatmap(u))
    write("months.svg", months(u))
    write("terminal.svg", terminal(u))
    write("follow-gh.svg", follow_gh(u))
    write("connect-li.svg", connect_li())
    write("stack.svg", stack())

    print("done")


if __name__ == "__main__":
    main()

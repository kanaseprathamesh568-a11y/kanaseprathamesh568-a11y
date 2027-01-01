"""Draws my recent GitHub contributions as a city at night.

One building is one week and one lit window is one contribution. The GitHub Action
runs this every day. To try it at home without a token:

    python3 scripts/skyline.py --data days.json     # {"total": 244, "days": {"2026-12-23": 6}}
"""
import argparse
import datetime as dt
import json
import math
import os
import urllib.request

from comic import *

WEEKS = 20
ACROSS = 4          # windows per floor
FLOORS = 14         # tallest building
W, H, GROUND, TOP = 840, 350, 300, 30
NIGHT, VIOLET = "#1a1363", "#5a2fd0"


def from_github(login, token):
    query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"login": login}}).encode(),
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": login},
    )
    with urllib.request.urlopen(request, timeout=30) as reply:
        answer = json.load(reply)
    if answer.get("errors"):
        raise SystemExit(f"GitHub refused the query: {answer['errors']}")
    calendar = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = {d["date"]: d["contributionCount"] for w in calendar["weeks"] for d in w["contributionDays"]}
    return calendar["totalContributions"], days


def by_week(days, today):
    """Totals for the last WEEKS weeks. Weeks start on Sunday, as on GitHub."""
    sunday = today - dt.timedelta(days=(today.weekday() + 1) % 7)
    starts = [sunday - dt.timedelta(weeks=WEEKS - 1 - i) for i in range(WEEKS)]
    return [(s, sum(days.get((s + dt.timedelta(days=d)).isoformat(), 0) for d in range(7))) for s in starts]


def walker():
    """The box-head from the cover, small enough to stand on a roof. His feet are at 0,0."""
    return (f'<path d="M-6 -10V-1M6 -10V-1" stroke="{WHITE}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M-15 -36l6-8h28l-4 8Z" fill="#7fdcff" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M15 -36l4-8v22l-4 12Z" fill="#0079b0" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<rect x="-15" y="-36" width="30" height="27" fill="{CYAN}" stroke="{INK}" stroke-width="2.5"/>'
            f'<path d="M-7 -28h7v8h-7ZM6 -28h7v8h-7Z" fill="{INK}"/><path d="M-3 -26h3v3h-3ZM10 -26h3v3h-3Z" fill="{WHITE}"/>')


def hops(roofs, pitch):
    """Keyframes for a run over the rooftops: crouch on each roof, then jump to the next."""
    stops = [(-40, GROUND)] + roofs + [(W + 40, GROUND)]
    frames, n = [], len(stops) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = stops[i], stops[i + 1]
        lift = 26 + max(0, y0 - y1) * 0.45    # jump higher to clear a taller wall
        for k in range(8):
            t = max(0, (k - 2) / 6)        # the first quarter of every hop is spent standing
            y = y0 + (y1 - y0) * t - 4 * lift * t * (1 - t)
            if k == 1:
                continue
            frames.append((100 * (i + k / 8) / n, x0 + (x1 - x0) * t, y))
    frames.append((100, *stops[-1]))
    steps = "".join(f"{p:.2f}%{{transform:translate({x:.0f}px,{y:.0f}px)}}" for p, x, y in frames)
    return f"@keyframes run{{{steps}}}", n * 0.72


def draw(total, days, today):
    weeks = by_week(days, today)
    busiest = max(n for _, n in weeks)
    per_window = max(1, math.ceil(busiest / (ACROSS * FLOORS)))
    pitch = (W - 40) / WEEKS
    wide = pitch - 6

    body = halftone(0, 150, W, GROUND, 13, MAGENTA, lambda x, y: (y - 165) / 190, 0.75)
    for i in range(34):                     # stars, always in the same places
        x, y = (i * 197 + 31) % (W - 40) + 20, (i * 89 + 17) % 150 + 14
        if x < 560 and y < 115:             # keep the lettering clear
            continue
        body += f'<circle class="tw" style="animation-delay:-{i % 7 * .6:.1f}s" cx="{x}" cy="{y}" r="{1.3 + i % 3 * .6:.1f}" fill="{WHITE}"/>'
    body += f'<circle cx="748" cy="74" r="40" fill="{YELLOW}" stroke="{INK}" stroke-width="4"/>'
    body += '<clipPath id="moon"><circle cx="748" cy="74" r="38"/></clipPath><g clip-path="url(#moon)">'
    body += halftone(705, 30, 792, 116, 8, "#ffb400", lambda x, y: (x + y - 790) / 90) + "</g>"

    roofs, month = [], None
    for i, (start, n) in enumerate(weeks):
        x = 20 + i * pitch + 3
        lit = math.ceil(n / per_window)
        floors = math.ceil(lit / ACROSS)
        tall = floors * 12 + 8 if n else 0
        y = GROUND - tall
        roofs.append((x + wide / 2, y))
        if n:
            shade = (MAGENTA, VIOLET, "#0086c9")[i % 3]
            if i % 4 == 1:
                body += f'<path d="M{num(x + 9)} {num(y)}v-14" stroke="{INK}" stroke-width="3"/><circle class="tw" cx="{num(x + 9)}" cy="{num(y - 15)}" r="3.4" fill="{YELLOW}" stroke="{INK}" stroke-width="1.5"/>'
            body += box(x, y, wide, tall + 10, shade, 3)
            on, off, blink = [], [], []
            gap = (wide - 8) / ACROSS
            for w in range(floors * ACROSS):
                # windows fill from the ground up
                wx, wy = x + 4 + (w % ACROSS) * gap + gap / 2 - 2.6, GROUND - 12 - (w // ACROSS) * 12
                spot = f"M{num(wx)} {num(wy)}h5.2v7h-5.2Z"
                (off if w >= lit else blink if (w * 7 + i * 3) % 11 == 0 else on).append(spot)
            body += f'<path d="{"".join(on)}" fill="{YELLOW}"/><path d="{"".join(off)}" fill="{INK}" opacity=".45"/>'
            body += f'<path class="tw" style="animation-delay:-{i % 5 * .8:.1f}s" d="{"".join(blink)}" fill="{YELLOW}"/>'
    body += f'<rect y="{GROUND}" width="{W}" height="60" fill="{INK}"/>'
    for i, (start, _) in enumerate(weeks):
        last = start + dt.timedelta(days=6)
        if last.month != month and i < WEEKS - 1:
            body += text(f"{last:%b}", 24 + i * pitch, GROUND + 28, 20, fill=WHITE)
            month = last.month

    run, seconds = hops(roofs, pitch)
    rest = min(roofs, key=lambda r: r[1])
    body += f'<g class="run">{walker()}</g>'
    body += shout(f"{total} contribution{'s' if total != 1 else ''}", 24, TOP + 42, 50, YELLOW, depth=4)
    body += text("in the last year", 24 + width(f"{total} contributions", 50, track=1) + 18, TOP + 40, 22, fill=WHITE)
    unit = "1 lit window = 1 contribution" if per_window == 1 else f"1 lit window = {per_window} contributions"
    body += text(f"1 building = 1 week, {unit}", 26, TOP + 72, 19, fill=WHITE)
    css = (f".run{{transform:translate({rest[0]:.0f}px,{rest[1]:.0f}px);animation:run {seconds:.1f}s linear infinite}}{run}"
           ".tw{animation:tw 4s ease-in-out infinite}@keyframes tw{0%,60%,100%{opacity:1}75%{opacity:.25}}")
    return page(W, H, f"{total} contributions in the last year, drawn as a city", css, body, NIGHT)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--data")
    args.add_argument("--today", type=dt.date.fromisoformat, default=dt.datetime.now(dt.timezone.utc).date())
    args = args.parse_args()
    if args.data:
        saved = json.loads(Path(args.data).read_text(encoding="utf-8"))
        total, days = saved["total"], saved["days"]
    else:
        total, days = from_github(os.environ["GITHUB_REPOSITORY_OWNER"], os.environ["GITHUB_TOKEN"])
    save("skyline.svg", draw(total, days, args.today))

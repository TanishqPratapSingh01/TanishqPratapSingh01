from datetime import datetime, timedelta, timezone
from itertools import groupby
import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from art import city, static_art



def api(path, data=None, method=None):
    headers = {"Authorization": "Bearer " + os.environ["GH_TOKEN"],
               "Accept": "application/vnd.github+json", "Content-Type": "application/json"}
    payload = json.dumps(data).encode() if data is not None else None
    with urlopen(Request("https://api.github.com" + path, payload, headers, method=method), timeout=30) as response:
        return json.load(response)


def calendar(owner, now):
    start = (now - timedelta(days=364)).strftime("%Y-%m-%dT00:00:00Z")
    query = """query($login:String!, $start:DateTime!, $end:DateTime!) {
      user(login:$login) { contributionsCollection(from:$start, to:$end) {
        contributionCalendar { weeks { contributionDays { date contributionCount } } }
      } }
    }"""
    result = api("/graphql", {"query": query, "variables": {
        "login": owner, "start": start, "end": now.strftime("%Y-%m-%dT%H:%M:%SZ")}})
    if result.get("errors"):
        raise ValueError(result["errors"])
    weeks = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    lookup = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    dates = [(now.date() - timedelta(days=i)).isoformat() for i in reversed(range(365))]
    counts = [lookup[d] for d in dates]
    if not all(isinstance(c, int) and c >= 0 for c in counts):
        raise ValueError("Unexpected calendar data")
    return counts


def streaks(counts):
    runs = [len(list(days)) for active, days in groupby(counts, key=bool) if active]
    # Leave the current UTC day open until midnight.
    current = 0
    for count in reversed(counts if counts[-1] else counts[:-1]):
        if not count:
            break
        current += 1
    return current, max(runs, default=0)


def render(counts, today):
    current, longest = streaks(counts)
    start = today - timedelta(days=364)
    offset = (start.weekday() + 1) % 7
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 302" width="960" height="302" role="img" aria-labelledby="title desc">',
           '<title id="title">GitHub contributions over 365 days</title>',
           f'<desc id="desc">{sum(counts)} contributions, {current} day current streak, {longest} day best streak in this period. Updated {today} UTC.</desc>',
           '<style>text{font-family:Arial,sans-serif;fill:#f0f6ff}.label{font-size:14px;fill:#aabed1}.num{font-size:32px;font-weight:bold}.small{font-size:13px;fill:#aabed1}@media(prefers-reduced-motion:reduce){.snake{display:none}}</style>',
           '<rect width="960" height="302" rx="18" fill="#080e19"/>']
    for i, (label, value) in enumerate([("Contributions",sum(counts)),("Active days",sum(bool(n) for n in counts)),
                                       ("Current streak",current),("Best streak",longest)]):
        x = 32 + 232*i
        unit = (" day" if value == 1 else " days") if i >= 2 else ""
        svg.append(f'<text class="label" x="{x}" y="33">{label}</text><text class="num" x="{x}" y="71">{value:,}{unit}</text>')
        if i:
            svg.append(f'<path stroke="#2a4055" d="M{x-22} 23v50"/>')
    svg.append('<path stroke="#2a4055" d="M32 91H928"/>')
    colors = ["#20314a","#115b63","#11877c","#24bba0","#6eefd1"]
    for i, n in enumerate(counts):
        col, row = divmod(offset+i, 7)
        x, y = 32+17*col, 132+17*row
        if (start + timedelta(days=i)).day == 1 and 1 <= col <= 50:
            month = (start + timedelta(days=i)).strftime("%b")
            svg.append(f'<text class="small" x="{x}" y="119">{month}</text>')
        shade = colors[sum(n >= k for k in (1,3,6,10))]
        svg.append(f'<rect x="{x}" y="{y}" width="13" height="13" rx="3" fill="{shade}"/>')
    # Follow the grid in alternating directions, then return along the bottom edge.
    path = "M0 0" + "v17".join(["H884" if i%2 == 0 else "H0" for i in range(7)]) + "v17H-17V0Z"
    svg.append('<g class="snake" transform="translate(38.5 138.5)">')
    for j in reversed(range(12)):
        radius = 7.5-j*0.31
        color = ["#fff2c6","#ffdb84","#ffc052","#ffaa3d"][min(3,j//2)]
        svg.append(f'<g><animateMotion dur="39s" begin="{-3+j*0.077:.3f}s" repeatCount="indefinite" rotate="auto" path="{path}"/><rect x="{-radius}" y="{-radius}" width="{2*radius}" height="{2*radius}" rx="4" fill="{color}"/>')
        if j == 0:
            svg.append('<path stroke="#132039" stroke-linecap="round" stroke-width="3" d="M3 -3h.1M3 3h.1"/>')
        svg.append('</g>')
    svg.append(f'</g><text class="small" x="32" y="285">Rolling 365 days &#183; {today:%d %b %Y} UTC</text>')
    svg.append('<text class="small" text-anchor="end" x="928" y="285">Contributions per day</text>')
    for j, label in enumerate(["0","1+","3+","6+","10+"]):
        x = 517+j*52
        svg.append(f'<rect x="{x}" y="274" width="12" height="12" rx="3" fill="{colors[j]}"/><text class="small" x="{x+16}" y="285">{label}</text>')
    svg.append('</svg>')
    image = "\n".join(svg)
    ET.fromstring(image)
    return image



def graphics(counts, today):
    images = static_art()
    images["activity.svg"] = render(counts, today)
    images["terrain.svg"] = city(counts, today, *streaks(counts))
    for image in images.values():
        ET.fromstring(image)
    return images


def publish(images):
    repo = "/repos/" + os.environ["GITHUB_REPOSITORY"] + "/git"
    branch = "profile-assets"
    try:
        parent = api(repo + "/ref/heads/" + branch)["object"]["sha"]
    except HTTPError as error:
        if error.code != 404:
            raise
        parent = None
    change = {"tree": [
        {"path": name, "mode": "100644", "type": "blob", "content": image}
        for name, image in sorted(images.items())
    ]}
    if parent:
        change["base_tree"] = api(repo + "/commits/" + parent)["tree"]["sha"]
    tree = api(repo + "/trees", change)["sha"]
    if tree == change.get("base_tree"):
        print("Calendar is already up to date.")
        return
    commit = api(repo + "/commits", {"message": "Refresh profile graphics", "tree": tree,
                                      "parents": [parent] if parent else []})
    if parent:
        api(repo + "/refs/heads/" + branch, {"sha": commit["sha"]}, "PATCH")
    else:
        api(repo + "/refs", {"ref": "refs/heads/" + branch, "sha": commit["sha"]})
    print("Published profile graphics on", branch)

if __name__ == "__main__":
    now = datetime.now(timezone.utc)
    days = calendar(os.environ["GITHUB_REPOSITORY_OWNER"], now)
    publish(graphics(days, now.date()))

"""Render the most recent 52 weeks of the public GitHub calendar."""
from datetime import date
from pathlib import Path
import re
from urllib.request import urlopen

with urlopen("https://github.com/users/qqwozz/contributions", timeout=30) as response:
    html = response.read().decode()
cells = re.findall(r'data-date="([0-9-]+)" id="([^"]+)" data-level="([0-4])"', html)
counts = dict(re.findall(r'<tool-tip [^>]*for="([^"]+)"[^>]*>(No|[0-9,]+) contributions? ', html))
days = sorted((date.fromisoformat(d), int(level), int(counts[key].replace(",", "").replace("No", "0")))
              for d, key, level in cells)[-364:]
if len(days) != 364 or (days[-1][0] - days[0][0]).days != 363:
    raise ValueError("Incomplete contribution calendar")

total = sum(n for _, _, n in days)
active = sum(n > 0 for _, _, n in days)
peak = max(n for _, _, n in days)
print(days[0], days[-1], total, active, peak)
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="470" viewBox="0 0 1200 470">
<title>{total} contributions over 52 weeks ending {days[-1][0]}</title>
<rect width="1200" height="470" fill="#171614"/>
<g fill="#faebd7" font-family="monospace">
<text x="36" y="61" font-size="32" font-weight="bold">CONTRIBUTIONS<tspan fill="#ff4025"> / 52 WEEKS</tspan></text>
<text x="1160" y="59" font-size="23" text-anchor="end">{days[0][0]} — {days[-1][0]}</text>
<path stroke="#75685e" d="M36 86H1164M36 390H1164"/>
<text x="36" y="441" font-size="26">{total} contributions</text>
<text x="600" y="441" font-size="26" text-anchor="middle">{active} active days</text>
<text x="1164" y="441" font-size="26" text-anchor="end">Peak / {peak} in a day</text></g>"""]
for row in range(7):
    for week in reversed(range(52)):
        day, level, n = days[week * 7 + row]
        x, y = 44 + 20 * week + 13 * row, 245 - week + 17 * row
        h = 4 + round(85 * (n / max(peak, 1)) ** .5)
        top = ["#716c63", "#ffe4c5", "#ff9463", "#ff5031", "#ff2511"][level]
        side, front = ("#8f170d", "#d53117") if n else ("#373331", "#514b45")
        svg.append(f"""<g transform="translate({x} {y-h})"><title>{day} / {n}</title>
<path fill="{side}" d="M18 -1l12 15v{h}l-12 -15Z"/>
<path fill="{front}" d="M12 15l18 -1v{h}l-18 1Z"/>
<path fill="{top}" d="M0 0l18 -1 12 15 -18 1Z"/></g>""")
svg.append("</svg>")
Path("assets/activity.svg").write_text("\n".join(svg), encoding="utf-8")

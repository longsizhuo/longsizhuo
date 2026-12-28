"""Publish only the weekly total and top languages from WakaTime."""

import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen


START = "<!--START_SECTION:waka-->"
END = "<!--END_SECTION:waka-->"


def update(readme, stats):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise ValueError("Expected one WakaTime section")
    before, rest = readme.split(START)
    _, after = rest.split(END)
    seconds = stats.get("total_seconds_including_other_language")
    if seconds is None:
        seconds = stats["total_seconds"]
    hours, minutes = divmod(round(seconds / 60), 60)
    lines = [f"**Coding activity over the last 7 days** · {hours}h {minutes}m"]
    languages = []
    for row in stats["languages"][:5]:
        name, percent = row["name"], row["percent"]
        if re.fullmatch(r"[\w .+#/-]{1,48}", name) and 0 < percent <= 100:
            languages.append(f"`{name}` {percent:.1f}%")
    if languages:
        lines.append(" · ".join(languages))
    return before + START + "\n\n" + "\n\n".join(lines) + "\n\n" + END + after


def main():
    token = os.environ["WAKATIME_API_KEY"].strip()
    if not token:
        raise SystemExit("WAKATIME_API_KEY must contain a WakaTime OAuth access token")
    request = Request("https://wakatime.com/api/v1/users/current/stats/last_7_days")
    request.add_unredirected_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise SystemExit("WakaTime stats are not ready")
        stats = json.load(response)["data"]
    readme = Path("README.md")
    readme.write_text(update(readme.read_text(), stats))


if __name__ == "__main__":
    main()

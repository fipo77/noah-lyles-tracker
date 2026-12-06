import json
import re
import urllib.request
from datetime import datetime, timezone

SOURCES = [
    {
        "name": "Wanda Diamond League",
        "url": "https://www.diamondleague.com/athlete/14536762/"
    },
    {
        "name": "World Athletics",
        "url": "https://worldathletics.org/athletes/-/14536762"
    }
]

MEETS = [
    {"date": "2027-05-07", "city": "Doha", "country": "Qatar", "event": "200m"},
    {"date": "2027-05-30", "city": "Rabat", "country": "Morocco", "event": "200m"},
    {"date": "2027-06-06", "city": "Stockholm", "country": "Sweden", "event": "200m"},
    {"date": "2027-07-03", "city": "Eugene", "country": "USA", "event": "200m"},
    {"date": "2027-07-09", "city": "Monaco", "country": "Monaco", "event": "200m"},
    {"date": "2027-08-15", "city": "Silesia", "country": "Poland", "event": "200m"},
    {"date": "2027-08-20", "city": "Brussels", "country": "Belgium", "event": "200m"},
    {"date": "2027-08-25", "city": "Zurich Final", "country": "Switzerland", "event": "200m"}
]

def download(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 Noah-Lyles-Tracker/1.0"
        }
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="ignore")

def check_source(source):
    try:
        html = download(source["url"])

        return {
            "name": source["name"],
            "url": source["url"],
            "reachable": True,
            "noah_found": bool(
                re.search(r"Noah\\s+Lyles", html, re.IGNORECASE)
            )
        }

    except Exception as error:
        return {
            "name": source["name"],
            "url": source["url"],
            "reachable": False,
            "noah_found": False,
            "error": str(error)
        }

results = [check_source(source) for source in SOURCES]

data = {
    "athlete": "Noah Lyles",
    "athlete_id": "14536762",

    "last_checked": datetime.now(
        timezone.utc
    ).isoformat(),

    "sources": results,

    "meetings": []
}

for meet in MEETS:

    meeting = meet.copy()

    meeting["status"] = "POSSIBLE"

    meeting["reason"] = (
        "Men's 200m is scheduled. "
        "Noah Lyles has not yet been confirmed."
    )

    data["meetings"].append(meeting)

with open(
    "data.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        data,
        file,
        indent=2,
        ensure_ascii=False
    )

print("Noah Lyles check completed.")
print("Checked:", data["last_checked"])

for source in results:
    print(
        source["name"],
        "reachable:",
        source["reachable"]
    )

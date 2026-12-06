import json
import re
import urllib.request
from datetime import datetime, timezone


MEETINGS = [
    {
        "date": "2027-05-07",
        "city": "Doha",
        "country": "Qatar",
        "event": "200m Men",
        "source_url": "https://doha.diamondleague.com/programme-results/"
    },
    {
        "date": "2027-05-30",
        "city": "Rabat",
        "country": "Morocco",
        "event": "200m Men",
        "source_url": "https://rabat.diamondleague.com/programme-results/"
    },
    {
        "date": "2027-06-06",
        "city": "Stockholm",
        "country": "Sweden",
        "event": "200m Men",
        "source_url": "https://stockholm.diamondleague.com/programme-results/"
    },
    {
        "date": "2027-07-03",
        "city": "Eugene",
        "country": "USA",
        "event": "200m Men",
        "source_url": "https://eugene.diamondleague.com/programme-results/"
    },
    {
        "date": "2027-07-09",
        "city": "Monaco",
        "country": "Monaco",
        "event": "200m Men",
        "source_url": "https://monaco.diamondleague.com/en/programme-results/"
    },
    {
        "date": "2027-08-15",
        "city": "Silesia",
        "country": "Poland",
        "event": "200m Men",
        "source_url": "https://silesia.diamondleague.com/programme-results/"
    },
    {
        "date": "2027-08-20",
        "city": "Brussels",
        "country": "Belgium",
        "event": "200m Men",
        "source_url": "https://brussels.diamondleague.com/programme-results/"
    },
    {
        "date": "2027-08-25",
        "city": "Zurich Final",
        "country": "Switzerland",
        "event": "200m Men",
        "source_url": "https://zurich.diamondleague.com/programme-results/"
    }
]


def download(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 "
                "(compatible; Noah-Lyles-Meet-Tracker/2.0)"
            ),
            "Accept-Language": "en-US,en;q=0.9"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=30
    ) as response:
        return response.read().decode(
            "utf-8",
            errors="ignore"
        )


def clean_html(html):
    html = re.sub(
        r"<script.*?</script>",
        " ",
        html,
        flags=re.IGNORECASE | re.DOTALL
    )

    html = re.sub(
        r"<style.*?</style>",
        " ",
        html,
        flags=re.IGNORECASE | re.DOTALL
    )

    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)

    return text


def evidence_window(text, phrase, size=1200):
    match = re.search(
        phrase,
        text,
        re.IGNORECASE
    )

    if not match:
        return ""

    start = max(
        0,
        match.start() - size
    )

    end = min(
        len(text),
        match.end() + size
    )

    return text[start:end]


def check_meeting(meeting):
    result = meeting.copy()

    result["status"] = "POSSIBLE"
    result["reason"] = (
        "Men's 200m is scheduled. "
        "Noah Lyles is not yet confirmed."
    )
    result["source_reachable"] = False
    result["evidence_found"] = False
    result["evidence"] = ""

    try:
        html = download(
            meeting["source_url"]
        )

        text = clean_html(html)

        result["source_reachable"] = True

        noah_window = evidence_window(
            text,
            r"Noah\s+Lyles"
        )

        has_noah = bool(noah_window)

        has_2027 = bool(
            re.search(
                r"2027|07\s+May|30\s+May|"
                r"06\s+Jun|03\s+Jul|"
                r"09\s+Jul|15\s+Aug|"
                r"20\s+Aug|25\s+Aug",
                noah_window,
                re.IGNORECASE
            )
        )

        has_entry_language = bool(
            re.search(
                r"start\s*list|startlist|"
                r"confirmed|entry|entries|"
                r"line[- ]?up|will compete|"
                r"will race|set to compete",
                noah_window,
                re.IGNORECASE
            )
        )

        if has_noah and has_2027:
            result["status"] = "REVIEW"
            result["evidence_found"] = True

            if has_entry_language:
                result["reason"] = (
                    "Possible official entry evidence found. "
                    "Open the source and verify it."
                )
            else:
                result["reason"] = (
                    "Noah Lyles and 2027 information were found "
                    "near each other. Manual verification required."
                )

            result["evidence"] = noah_window[:500]

    except Exception as error:
        result["status"] = "SOURCE_ERROR"
        result["reason"] = (
            "The official source could not be checked."
        )
        result["error"] = str(error)

    return result


checked_meetings = [
    check_meeting(meeting)
    for meeting in MEETINGS
]

review_count = sum(
    1
    for meeting in checked_meetings
    if meeting["status"] == "REVIEW"
)

reachable_count = sum(
    1
    for meeting in checked_meetings
    if meeting["source_reachable"]
)

data = {
    "athlete": "Noah Lyles",
    "athlete_id": "14536762",
    "last_checked": datetime.now(
        timezone.utc
    ).isoformat(),
    "tracker_version": "2.0",
    "summary": {
        "confirmed": 0,
        "review": review_count,
        "possible": sum(
            1
            for meeting in checked_meetings
            if meeting["status"] == "POSSIBLE"
        ),
        "source_errors": sum(
            1
            for meeting in checked_meetings
            if meeting["status"] == "SOURCE_ERROR"
        ),
        "sources_reachable": reachable_count,
        "sources_total": len(checked_meetings)
    },
    "meetings": checked_meetings,
    "safety_note": (
        "The tracker uses public competition information only. "
        "It does not track live location, hotels or private training."
    )
}

# Load previous tracker state
previous_data = {}

try:
    with open(
        "data.json",
        "r",
        encoding="utf-8"
    ) as previous_file:
        previous_data = json.load(previous_file)
except Exception:
    previous_data = {}


previous_status = {}

for meeting in previous_data.get(
    "meetings",
    []
):
    previous_status[
        meeting.get("city")
    ] = meeting.get("status")


# Detect newly confirmed meetings
new_confirmations = []

for meeting in checked_meetings:

    old_status = previous_status.get(
        meeting["city"]
    )

    new_status = meeting["status"]

    if (
        new_status == "CONFIRMED"
        and old_status != "CONFIRMED"
    ):
        new_confirmations.append({
            "city": meeting["city"],
            "country": meeting["country"],
            "date": meeting["date"],
            "event": meeting["event"],
            "source_url": meeting["source_url"]
        })


data["new_confirmations"] = new_confirmations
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


print("Noah Lyles Meet Tracker 2.0 completed.")
print("Checked:", data["last_checked"])
print(
    "Sources reachable:",
    reachable_count,
    "/",
    len(checked_meetings)
)
print("Review items:", review_count)

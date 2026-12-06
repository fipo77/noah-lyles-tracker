import json, re, urllib.request
from datetime import datetime, timezone

def load(path):
    with open(path,"r",encoding="utf-8") as f:return json.load(f)
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; Athletics-Meet-Tracker/4.0)","Accept-Language":"en-US,en;q=0.9"})
    with urllib.request.urlopen(req,timeout=30) as r:return r.read().decode("utf-8",errors="ignore")
def textify(s):
    s=re.sub(r"<script.*?</script>"," ",s,flags=re.I|re.S);s=re.sub(r"<style.*?</style>"," ",s,flags=re.I|re.S)
    return re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",s))
athletes=load("athletes.json"); meetings=load("meetings.json"); now=datetime.now(timezone.utc)
cache={}; entries=[]
for meet in meetings:
    reachable=False;text="";error=""
    try:
        if meet["source_url"] not in cache:cache[meet["source_url"]]=textify(fetch(meet["source_url"]))
        text=cache[meet["source_url"]];reachable=True
    except Exception as e:error=str(e)
    for athlete in athletes:
        if athlete.get("aliasOf"):continue
        status="NO_INFORMATION";reason="No athlete-specific confirmation found on the monitored official page."
        matching=sorted(set(athlete["events"]) & set(meet.get("events",[])))
        if matching:
            status="POSSIBLE";reason="The meeting programme includes a matching event, but the athlete is not confirmed."
        if not reachable:
            status="SOURCE_ERROR";reason="The official source could not be checked."
        elif re.search(r"\b"+re.escape(athlete["name"])+r"\b",text,re.I):
            window=text[max(0,re.search(r"\b"+re.escape(athlete["name"])+r"\b",text,re.I).start()-1000):][:2200]
            if re.search(r"start\s*list|entries|entry list|confirmed|will compete|will race|line[- ]?up",window,re.I):
                status="REVIEW";reason="The athlete and entry-related wording were found together. Open the source for verification."
        entries.append({"athlete_id":athlete["id"],"meeting_id":meet["id"],"status":status,"reason":reason,"matching_events":matching,"source_url":meet["source_url"],"source_reachable":reachable,"error":error})
out={"tracker_version":"4.0","last_checked":now.isoformat(),"athlete_count":len([a for a in athletes if not a.get("aliasOf")]),"meeting_count":len(meetings),"entries":entries,"note":"CONFIRMED is reserved for unambiguous official start-list evidence. REVIEW requires manual verification."}
with open("entries.json","w",encoding="utf-8") as f:json.dump(out,f,indent=2,ensure_ascii=False)
print("Athletics Meet Tracker 4.0",out["athlete_count"],out["meeting_count"],len(entries))

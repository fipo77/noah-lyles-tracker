import json, re, urllib.request
from datetime import datetime, timezone, timedelta

MEETINGS = [
 {"date":"2027-05-07","city":"Doha","country":"Qatar","event":"200m Men","source_url":"https://doha.diamondleague.com/programme-results/"},
 {"date":"2027-05-30","city":"Rabat","country":"Morocco","event":"200m Men","source_url":"https://rabat.diamondleague.com/programme-results/"},
 {"date":"2027-06-06","city":"Stockholm","country":"Sweden","event":"200m Men","source_url":"https://stockholm.diamondleague.com/programme-results/"},
 {"date":"2027-07-03","city":"Eugene","country":"USA","event":"200m Men","source_url":"https://eugene.diamondleague.com/programme-results/"},
 {"date":"2027-07-09","city":"Monaco","country":"Monaco","event":"200m Men","source_url":"https://monaco.diamondleague.com/en/programme-results/"},
 {"date":"2027-08-15","city":"Silesia","country":"Poland","event":"200m Men","source_url":"https://silesia.diamondleague.com/programme-results/"},
 {"date":"2027-08-20","city":"Brussels","country":"Belgium","event":"200m Men","source_url":"https://brussels.diamondleague.com/programme-results/"},
 {"date":"2027-08-25","city":"Zurich Final","country":"Switzerland","event":"200m Men","source_url":"https://zurich.diamondleague.com/programme-results/"}
]

def download(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; Noah-Lyles-Meet-Tracker/3.0)","Accept-Language":"en-US,en;q=0.9"})
    with urllib.request.urlopen(req,timeout=30) as r: return r.read().decode("utf-8",errors="ignore")

def textify(html):
    html=re.sub(r"<script.*?</script>"," ",html,flags=re.I|re.S); html=re.sub(r"<style.*?</style>"," ",html,flags=re.I|re.S)
    return re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",html))

def check(m):
    x=m.copy(); x.update(status="POSSIBLE",reason="Men's 200m is scheduled. Noah Lyles is not yet confirmed.",source_reachable=False,evidence_found=False,evidence="")
    try:
        text=textify(download(m["source_url"])); x["source_reachable"]=True
        hit=re.search(r"Noah\s+Lyles",text,re.I)
        if hit:
            w=text[max(0,hit.start()-1200):min(len(text),hit.end()+1200)]
            if re.search(r"2027|07\s+May|30\s+May|06\s+Jun|03\s+Jul|09\s+Jul|15\s+Aug|20\s+Aug|25\s+Aug",w,re.I):
                x.update(status="REVIEW",reason="Noah Lyles and 2027 information were found near each other. Verify the official source.",evidence_found=True,evidence=w[:500])
    except Exception as e:
        x.update(status="SOURCE_ERROR",reason="The official source could not be checked.",error=str(e))
    return x

previous={}
try:
    with open("data.json","r",encoding="utf-8") as f: previous=json.load(f)
except Exception: pass
old={m.get("city"):m.get("status") for m in previous.get("meetings",[])}
checked=[check(m) for m in MEETINGS]
now=datetime.now(timezone.utc)
new=[]
for m in checked:
    if m["status"]=="CONFIRMED" and old.get(m["city"])!="CONFIRMED":
        new.append({"city":m["city"],"country":m["country"],"date":m["date"],"event":m["event"],"source_url":m["source_url"],"detected_at":now.isoformat()})
# Keep confirmation notices for 7 days.
for item in previous.get("new_confirmations",[]):
    try:
        detected=datetime.fromisoformat(item.get("detected_at",""))
        if now-detected < timedelta(days=7) and not any(n["city"]==item.get("city") for n in new): new.append(item)
    except Exception: pass
summary={"confirmed":sum(m["status"]=="CONFIRMED" for m in checked),"review":sum(m["status"]=="REVIEW" for m in checked),"possible":sum(m["status"]=="POSSIBLE" for m in checked),"source_errors":sum(m["status"]=="SOURCE_ERROR" for m in checked),"sources_reachable":sum(m["source_reachable"] for m in checked),"sources_total":len(checked)}
data={"athlete":"Noah Lyles","athlete_id":"14536762","last_checked":now.isoformat(),"tracker_version":"3.0","summary":summary,"meetings":checked,"new_confirmations":new,"safety_note":"Public competition information only; no live location, hotel, travel, or private training tracking."}
with open("data.json","w",encoding="utf-8") as f: json.dump(data,f,indent=2,ensure_ascii=False)
print("Tracker 3.0 completed",data["last_checked"],summary)

import json, re, sys, datetime, requests
from bs4 import BeautifulSoup

URL = "https://xn--i0yt6h0rn.tw/channel/%E7%B7%AF%E4%BE%86%E6%97%A5%E6%9C%AC%E5%8F%B0/"

def parse(text):
    days, cur = {}, None
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    for k, l in enumerate(lines):
        if "近 14 天節目表" in l:
            break
        m = re.match(r"(\d{4})/(\d{2})/(\d{2})(上午|下午)$", l)
        if m:
            cur = days.setdefault("-".join(m.groups()[:3]), [])
        elif cur is not None and re.fullmatch(r"\d{2}:\d{2}", l) and k + 1 < len(lines):
            name = lines[k + 1]
            if name != "贊助商內容" and not re.fullmatch(r"\d{2}:\d{2}", name):
                cur.append([l, name])
    return days

def main():
    r = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    days = parse(BeautifulSoup(r.text, "html.parser").get_text("\n"))
    out = [{"date": d, "items": it} for d, it in sorted(days.items()) if it]
    if len(out) < 3:
        sys.exit("parse failed: only %d days found, schedule.json kept" % len(out))
    tw = datetime.timezone(datetime.timedelta(hours=8))
    json.dump({"updated": datetime.datetime.now(tw).strftime("%Y-%m-%d"), "days": out},
              open("schedule.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok:", len(out), "days")

if __name__ == "__main__":
    main()

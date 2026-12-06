import json, re, sys, datetime, requests
from bs4 import BeautifulSoup

URL = "https://xn--i0yt6h0rn.tw/channel/%E7%B7%AF%E4%BE%86%E6%97%A5%E6%9C%AC%E5%8F%B0/"

def clean_lines(text):
    out = []
    for l in text.replace("\u200b", "").split("\n"):
        l = l.strip()
        if l:
            out.append(l)
    return out

def clean_name(s):
    s = re.sub(r"/tv-show/\S*", "", s).strip()
    return s

def parse(text):
    days, cur = {}, None
    lines = clean_lines(text)
    k = 0
    while k < len(lines):
        l = lines[k]
        if "近 14 天節目表" in l:
            break
        d = re.fullmatch(r"(\d{4})/(\d{2})/(\d{2})\s*(上午|下午)?", l)
        if d:
            cur = days.setdefault("-".join(d.groups()[:3]), [])
        elif cur is not None:
            t = re.match(r"(\d{2}:\d{2})\s*(.*)$", l)
            if t:
                name = clean_name(t.group(2))
                if not name and k + 1 < len(lines):
                    if not re.match(r"\d{2}:\d{2}", lines[k + 1]):
                        name = clean_name(lines[k + 1])
                        k += 1
                if name and name != "贊助商內容":
                    cur.append([t.group(1), name])
        k += 1
    return days

def main():
    r = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    print("status:", r.status_code, "length:", len(r.text))
    r.raise_for_status()
    text = BeautifulSoup(r.text, "html.parser").get_text("\n")
    days = parse(text)
    out = [{"date": d.replace("/", "-"), "items": it} for d, it in sorted(days.items()) if it]
    if len(out) < 3:
        print("---- first 60 lines the script saw ----")
        for l in clean_lines(text)[:60]:
            print(repr(l[:80]))
        sys.exit("parse failed: only %d days found, schedule.json kept" % len(out))
    tw = datetime.timezone(datetime.timedelta(hours=8))
    json.dump({"updated": datetime.datetime.now(tw).strftime("%Y-%m-%d"), "days": out},
              open("schedule.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok:", len(out), "days,", sum(len(d["items"]) for d in out), "items")

if __name__ == "__main__":
    main()

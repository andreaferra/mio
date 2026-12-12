import json, re, urllib.request, os
URLS = [
 "https://www.crociere.com/d-35-mediterraneo",
 "https://www.crocierissime.it/",
 "https://www.ticketcrociere.it/it/co/msc-crociere",
 "https://www.ticketcrociere.it/it/co/costa-crociere",
 "https://www.msccrociere.it/",
 "https://www.costacrociere.it/",
]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
os.makedirs("probe", exist_ok=True)
report = []
for i, u in enumerate(URLS):
    r = {"url": u}
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            html = resp.read().decode("utf-8", "replace")
            r["status"] = resp.status
        r["len"] = len(html)
        blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S)
        r["jsonld_blocks"] = len(blocks)
        r["price_mentions"] = len(re.findall(r'"price"', html))
        r["links_sample"] = sorted(set(re.findall(r'href="(/[^"#?]{5,120})"', html)))[:80]
        open(f"probe/{i}.jsonld.txt", "w").write("\n=====\n".join(b[:6000] for b in blocks[:5]))
        open(f"probe/{i}.head.html", "w").write(html[:4000])
    except Exception as e:
        r["error"] = repr(e)[:300]
    report.append(r)
json.dump(report, open("probe/report.json", "w"), indent=1)

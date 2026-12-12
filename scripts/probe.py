import json, re, urllib.request, os
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
B = "https://www.crociere.com"
URLS = [
 "/d-35-mediterraneo", "/d-35-mediterraneo?page=2", "/d-35-mediterraneo?p=2",
 "/d-35-mediterraneo/m-05-maggio", "/c-5-msc", "/c-2-costa-crociere",
 "/c-5-msc/d-35-mediterraneo", "/d-35-mediterraneo/c-5-msc",
 "/d-71-isole-greche", "/f-9775075-msc-msc-world-asia-mediterraneo",
]
def get(u):
    req = urllib.request.Request(B+u, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.geturl(), r.read().decode("utf-8", "replace")
os.makedirs("probe", exist_ok=True)
out = []
for u in URLS:
    r = {"url": u}
    try:
        st, final, html = get(u)
        r.update(status=st, final=final, len=len(html))
        items = []
        for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
            try: d = json.loads(b)
            except Exception: continue
            for g in d.get("@graph", [d]) if isinstance(d, dict) else d:
                if isinstance(g, dict) and g.get("@type") in ("ItemList", "Product", "Trip", "Event"):
                    items.append(g)
        r["ld"] = items[:3]
        r["links"] = sorted(set(l for l in re.findall(r'href="(/[^"#]{3,150})"', html) if ("d-35" in l or "msc" in l.lower() or "costa" in l.lower() or "page" in l)))[:60]
        r["dates"] = sorted(set(re.findall(r'\b\d{2}/\d{2}/20\d{2}\b', html)))[:40]
        r["nextdata"] = "__NEXT_DATA__" in html
        m = re.search(r'self\.__next_f\.push', html); r["rsc"] = bool(m)
    except Exception as e:
        r["error"] = repr(e)[:300]
    out.append(r)
json.dump(out, open("probe/report2.json", "w"), indent=1, ensure_ascii=False)

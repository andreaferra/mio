import json, re, urllib.request, os
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
URLS = {
 "crociere_prodotto2": "https://www.crociere.com/f-12219692-costa-crociere-costa-smeralda-mediterraneo",
 "crociere_prodotto": "https://www.crociere.com/f-12359759-msc-msc-divina-mediterraneo",
 "costa_cerca": "https://www.costacrociere.it/ricerca-crociere.html",
 "costa_home": "https://www.costacrociere.it/",
 "msc_cerca": "https://www.msccrociere.it/cerca-crociera",
}
os.makedirs("probe", exist_ok=True)
rep = {}
for k, u in URLS.items():
    r = {}
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9", "Accept": "text/html"})
        with urllib.request.urlopen(req, timeout=40) as resp:
            html = resp.read().decode("utf-8", "replace"); r["status"] = resp.status
        r["len"] = len(html)
        r["api"] = sorted(set(re.findall(r'["\'](https?://[^"\']*(?:api|graphql|availability|pricing|quote|booking)[^"\']{0,120})["\']', html, re.I)))[:40]
        r["api_rel"] = sorted(set(re.findall(r'["\'](/[^"\'\s]*(?:api|graphql|availability|pricing|quote|booking|cabin|cabine|tariff)[^"\'\s]{0,100})["\']', html, re.I)))[:40]
        r["keywords"] = {w: len(re.findall(w, html, re.I)) for w in ["cabina interna", "balcone", "vista mare", "bevande", "drink", "bambin", "tasse portuali", "quote di servizio", "adulti"]}
        open(f"probe/{k}.html", "w").write(html)
    except Exception as e:
        r["error"] = repr(e)[:300]
    rep[k] = r
json.dump(rep, open("probe/report3.json", "w"), indent=1, ensure_ascii=False)

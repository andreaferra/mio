"""Raccoglie ogni giorno i prezzi delle crociere MSC e Costa nel Mediterraneo da crociere.com."""
import csv, datetime as dt, json, os, re, sys, time, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
BASE = "https://www.crociere.com"
COMPANIES = {"MSC": "c-5-msc", "Costa": "c-2-costa-crociere"}
MONTHS = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
          "agosto", "settembre", "ottobre", "novembre", "dicembre"]
EAST = ["grecia", "turchia", "croazia", "montenegro", "albania", "cipro", "egitto",
        "israele", "slovenia", "santorini", "mykonos", "atene", "pireo", "corf", "kotor",
        "dubrovnik", "spalato", "split", "katakolon", "olimpia", "rodi", "creta",
        "heraklion", "istanbul", "kusadasi", "efeso", "bodrum", "marmaris", "venezia",
        "trieste", "bari", "brindisi", "ancona", "zara"]
FIELDS = ["data_rilevazione", "id", "compagnia", "nave", "porto_partenza", "giorni",
          "data_partenza", "prezzo_eur", "area", "paesi", "itinerario", "url"]
CSV_PATH = "data/prezzi.csv"


def fetch(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def items_from_html(html):
    out = []
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        graph = data.get("@graph", [data]) if isinstance(data, dict) else data
        for g in graph:
            if isinstance(g, dict) and g.get("@type") == "ItemList":
                out += [e.get("item", {}) for e in g.get("itemListElement", [])]
    return out


def parse_item(it, company):
    name = it.get("name", "")
    offer = it.get("offers") or {}
    url = it.get("url") or offer.get("url", "")
    m_id = re.search(r"/f-(\d+)-", url)
    if not m_id or offer.get("price") in (None, ""):
        return None
    parts = [p.strip() for p in re.split(r"\s[–-]\s(?=MSC|Costa|Partenza)", name)]
    title = parts[0] if parts else name
    ship = next((p for p in parts if p.startswith(("MSC", "Costa"))), "")
    port = next((p.replace("Partenza da", "").strip() for p in parts if p.startswith("Partenza")), "")
    m_days = re.search(r"(\d+)\s+giorni", title)
    countries = re.sub(r"^Crociera\s+", "", re.sub(r"\s*\d+\s+giorni.*$", "", title)).strip()
    desc = it.get("description", "")
    m_it = re.search(r"Itinerario\s*:\s*(.*?)(?:\.\s|$)", desc)
    itinerary = m_it.group(1).strip() if m_it else ""
    text = (countries + " " + itinerary).lower()
    area = "Orientale" if any(k in text for k in EAST) else "Occidentale"
    return {
        "id": m_id.group(1), "compagnia": company, "nave": ship.strip(),
        "porto_partenza": port, "giorni": m_days.group(1) if m_days else "",
        "data_partenza": offer.get("priceValidUntil", ""), "prezzo_eur": offer.get("price"),
        "area": area, "paesi": countries, "itinerario": itinerary, "url": url,
    }


def main():
    today = dt.date.today().isoformat()
    rows, errors = {}, []
    for company, slug in COMPANIES.items():
        paths = [f"/{slug}/d-35-mediterraneo"] + [
            f"/{slug}/d-35-mediterraneo/m-{i:02d}-{m}" for i, m in enumerate(MONTHS, 1)]
        for p in paths:
            try:
                for it in items_from_html(fetch(p)):
                    row = parse_item(it, company)
                    if row and row["id"] not in rows:
                        rows[row["id"]] = row
            except Exception as e:  # una pagina che fallisce non ferma le altre
                errors.append(f"{p}: {e!r}"[:200])
            time.sleep(3)
    os.makedirs("data", exist_ok=True)
    new_file = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        for r in sorted(rows.values(), key=lambda r: (r["data_partenza"], r["prezzo_eur"])):
            w.writerow({"data_rilevazione": today, **r})
    print(f"{today}: {len(rows)} partenze salvate, {len(errors)} errori")
    for e in errors:
        print("  ", e)
    if not rows:
        sys.exit(1)


if __name__ == "__main__":
    main()

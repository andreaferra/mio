"""Genera README.md con l'analisi dei prezzi raccolti in data/prezzi.csv."""
import csv, datetime as dt
from collections import defaultdict

CSV_PATH = "data/prezzi.csv"
MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
FASCE = [(181, 10_000, "oltre 6 mesi"), (121, 180, "4-6 mesi"), (91, 120, "3-4 mesi"),
         (61, 90, "2-3 mesi"), (31, 60, "1-2 mesi"), (0, 30, "ultimo mese")]


def load():
    rows = []
    with open(CSV_PATH, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                r["prezzo"] = float(r["prezzo_eur"])
                r["giorni_n"] = int(r["giorni"] or 0)
                r["dep"] = dt.date.fromisoformat(r["data_partenza"][:10])
                r["snap"] = dt.date.fromisoformat(r["data_rilevazione"])
            except (ValueError, KeyError):
                continue
            rows.append(r)
    return rows


def eur(x):
    return f"{x:,.0f} €".replace(",", ".")


def notte(r):
    n = max(r["giorni_n"] - 1, 1)
    return r["prezzo"] / n


def section_cheapest(latest):
    out = ["## Le più economiche adesso", "",
           'Prezzo "a partire da" a persona (cabina più economica) come indicato dal sito.', ""]
    for area in ("Occidentale", "Orientale"):
        rs = sorted((r for r in latest if r["area"] == area), key=notte)[:8]
        out += [f"### Mediterraneo {area.lower()}", "",
                "| Partenza | Compagnia | Nave | Da | Giorni | Prezzo | €/notte |",
                "|---|---|---|---|---|---|---|"]
        for r in rs:
            out.append(f"| {r['dep']:%d/%m/%Y} | {r['compagnia']} | [{r['nave']}]({r['url']}) | "
                       f"{r['porto_partenza']} | {r['giorni']} | {eur(r['prezzo'])} | {eur(notte(r))} |")
        out.append("")
    return out


def section_months(latest):
    best = defaultdict(lambda: None)
    for r in latest:
        k = (r["dep"].year, r["dep"].month, r["area"], r["compagnia"])
        if best[k] is None or notte(r) < notte(best[k]):
            best[k] = r
    months = sorted({(y, m) for (y, m, _, _) in best})
    out = ["## Quali periodi costano meno", "",
           "Prezzo minimo **per notte** per mese di partenza. In grassetto la compagnia più conveniente.", "",
           "| Mese | MSC ovest | Costa ovest | MSC est | Costa est |", "|---|---|---|---|---|"]
    chart_x, chart_y = [], []
    for y, m in months:
        cells = []
        for area in ("Occidentale", "Orientale"):
            pair = [best[(y, m, area, c)] for c in ("MSC", "Costa")]
            vals = [notte(p) if p else None for p in pair]
            low = min((v for v in vals if v is not None), default=None)
            for v in vals:
                cells.append("—" if v is None else (f"**{eur(v)}**" if v == low and None not in vals else eur(v)))
        out.append(f"| {MESI[m-1]} {y} | " + " | ".join(cells) + " |")
        all_vals = [notte(best[(y, m, a, c)]) for a in ("Occidentale", "Orientale")
                    for c in ("MSC", "Costa") if best[(y, m, a, c)]]
        if all_vals:
            chart_x.append(f'"{MESI[m-1]} {str(y)[2:]}"')
            chart_y.append(f"{min(all_vals):.0f}")
    if chart_x:
        out += ["", "```mermaid", "xychart-beta", '  title "Prezzo minimo per notte per mese di partenza (€)"',
                f"  x-axis [{', '.join(chart_x)}]", '  y-axis "€ a notte"',
                f"  bar [{', '.join(chart_y)}]", "```"]
    return out + [""]


def section_routes(latest):
    groups = defaultdict(list)
    for r in latest:
        groups[(r["area"], r["porto_partenza"], r["giorni"], r["compagnia"], r["itinerario"])].append(r)
    best = sorted(groups.items(), key=lambda kv: min(notte(r) for r in kv[1]))[:12]
    out = ["## Giri più convenienti", "",
           "Ogni giro (stesso itinerario e porto) con la sua data più economica e quante date ci sono.", "",
           "| Area | Compagnia | Da | Giorni | Itinerario | Miglior prezzo | Date |", "|---|---|---|---|---|---|---|"]
    for (area, port, days, comp, itin), rs in best:
        b = min(rs, key=lambda r: r["prezzo"])
        out.append(f"| {area[:5]}. | {comp} | {port} | {days} | {itin} | "
                   f"[{eur(b['prezzo'])} il {b['dep']:%d/%m/%y}]({b['url']}) | {len(rs)} |")
    return out + [""]


def section_timing(rows, days_of_history):
    out = ["## Quando conviene prenotare", ""]
    by_id = defaultdict(list)
    for r in rows:
        by_id[r["id"]].append(r)
    ratios = defaultdict(lambda: defaultdict(list))
    for snaps in by_id.values():
        snaps.sort(key=lambda r: r["snap"])
        if len(snaps) < 2:
            continue
        ref = snaps[0]["prezzo"]
        for s in snaps:
            ahead = (s["dep"] - s["snap"]).days
            for lo, hi, label in FASCE:
                if lo <= ahead <= hi:
                    ratios[s["compagnia"]][label].append(s["prezzo"] / ref * 100 - 100)
    if days_of_history < 14 or not ratios:
        out += [f"Storico in costruzione: **{days_of_history} giorni** di dati finora. "
                "Questa sezione diventa affidabile dopo qualche mese di rilevazioni giornaliere: "
                "mostrerà come cambia il prezzo di una stessa partenza man mano che si avvicina.", ""]
        return out
    out += ["Variazione media del prezzo rispetto alla prima rilevazione della stessa partenza, "
            "per quanto manca alla partenza. Più è negativo, più conviene prenotare in quella fascia.", "",
            "| Mancano | MSC | Costa |", "|---|---|---|"]
    for _, _, label in FASCE:
        cells = []
        for c in ("MSC", "Costa"):
            v = ratios[c].get(label)
            cells.append(f"{sum(v)/len(v):+.1f}% ({len(v)})" if v else "—")
        out.append(f"| {label} | " + " | ".join(cells) + " |")
    return out + ["", "Tra parentesi il numero di rilevazioni usate.", ""]


def section_drops(rows, last, prev):
    if not prev:
        return []
    old = {r["id"]: r["prezzo"] for r in rows if r["snap"] == prev}
    drops = sorted(((r, old[r["id"]] - r["prezzo"]) for r in rows
                    if r["snap"] == last and r["id"] in old and r["prezzo"] < old[r["id"]]),
                   key=lambda x: -x[1])[:10]
    out = [f"## Ribassi rispetto al {prev:%d/%m}", ""]
    if not drops:
        return out + ["Nessun ribasso.", ""]
    out += ["| Partenza | Compagnia | Nave | Prima | Ora |", "|---|---|---|---|---|"]
    for r, d in drops:
        out.append(f"| {r['dep']:%d/%m/%Y} | {r['compagnia']} | [{r['nave']}]({r['url']}) | "
                   f"{eur(r['prezzo'] + d)} | **{eur(r['prezzo'])}** |")
    return out + [""]


def main():
    rows = load()
    dates = sorted({r["snap"] for r in rows})
    last = dates[-1]
    prev = dates[-2] if len(dates) > 1 else None
    latest = [r for r in rows if r["snap"] == last and r["dep"] >= last]
    days = (last - dates[0]).days + 1
    md = ["# Prezzi crociere MSC e Costa nel Mediterraneo", "",
          f"Aggiornato il **{last:%d/%m/%Y}** · {len(latest)} partenze monitorate · "
          f"{days} giorni di storico · fonte: crociere.com", "",
          "Prezzi minimi a persona come mostrati dal sito: verifica sempre il prezzo finale prima di prenotare.", ""]
    md += section_cheapest(latest) + section_months(latest) + section_routes(latest)
    md += section_drops(rows, last, prev) + section_timing(rows, days)
    md += ["---", "Dati grezzi: [`data/prezzi.csv`](data/prezzi.csv). Raccolta automatica ogni mattina."]
    open("README.md", "w", encoding="utf-8").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()

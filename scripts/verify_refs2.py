#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第二轮核实：
1) 直接按 DOI 查询 Crossref（修正第一轮误配）；
2) 按 arXiv ID 批量查询 arXiv API（无 Crossref DOI 的预印本）。
输出 second_pass.json。"""
import json, time, sys, urllib.parse
import requests

MAILTO = "survey-local@localhost"

DOI_DIRECT = [
    ("unet", "10.1007/978-3-319-24574-4_28"),
    ("densenet", "10.1109/CVPR.2017.243"),
    ("fcn", "10.1109/CVPR.2015.7298965"),
    ("medsam", "10.1038/s41467-024-44824-z"),
    ("who_cns5", "10.1093/neuonc/noab106"),
    ("cbtrus", "10.1093/neuonc/noad149"),
    ("sam", "10.1109/ICCV51070.2023.00971"),
    ("brats_menze", "10.1109/TMI.2014.2377694"),
    ("fets", "10.1038/s41467-022-33407-5"),
    ("isles2015", "10.1016/j.media.2016.07.009"),
    ("metrics_reloaded", "10.1038/s41592-023-02151-z"),
    ("smunet", "10.1007/978-3-030-87196-3_48"),
]

ARXIV_IDS = [
    ("vgg", "1409.1556"),
    ("attention_unet", "1804.03999"),
    ("vit", "2010.11929"),
    ("nnformer", "2109.03201"),
    ("mamba", "2312.00752"),
    ("umamba", "2401.04722"),
    ("mambaunet", "2402.05079"),
    ("sammed3d", "2310.15161"),
    ("medicalnet", "1904.00625"),
    ("mmcformer", "2308.13561"),
    ("transformer_attn", "1706.03762"),
    ("brats_bakas", "1811.02629"),
    ("brats2021_baid", "2107.02314"),
    ("msd", "1902.09063"),
    ("monai", "2211.02701"),
]

results = {}

# ---- Part 1: direct DOI via Crossref ----
for i, (key, doi) in enumerate(DOI_DIRECT):
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}?" + urllib.parse.urlencode({"mailto": MAILTO})
    try:
        r = requests.get(url, timeout=30, headers={"User-Agent": f"local-survey-verify (mailto:{MAILTO})"})
        if r.status_code != 200:
            results[key] = {"doi_queried": doi, "status": f"http_{r.status_code}"}
            print(f"DOI [{i+1}/{len(DOI_DIRECT)}] {key}: HTTP {r.status_code}", flush=True)
        else:
            it = r.json()["message"]
            authors = [f"{a.get('family','')} {a.get('given','')}".strip() for a in it.get("author", [])][:8]
            yr = None
            for f in ("published", "issued", "published-print", "published-online"):
                if f in it and it[f].get("date-parts", [[None]])[0][0]:
                    yr = it[f]["date-parts"][0][0]
                    break
            results[key] = {
                "status": "ok", "doi": it.get("DOI"),
                "title": (it.get("title") or [""])[0],
                "year": yr,
                "container": (it.get("container-title") or [""])[0],
                "type": it.get("type"), "authors": authors,
                "cited_by": it.get("is-referenced-by-count"),
            }
            print(f"DOI [{i+1}/{len(DOI_DIRECT)}] {key}: OK -> {results[key]['title'][:60]}", flush=True)
    except Exception as e:
        results[key] = {"doi_queried": doi, "status": f"error: {e}"}
        print(f"DOI [{i+1}/{len(DOI_DIRECT)}] {key}: ERROR {e}", flush=True)
    time.sleep(1.1)

# ---- Part 2: arXiv batch (one request) ----
ids = ",".join(a for _, a in ARXIV_IDS)
url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": ids, "max_results": len(ARXIV_IDS)})
try:
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    import xml.etree.ElementTree as ET
    ns = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    root = ET.fromstring(r.text)
    found = {}
    for entry in root.findall("a:entry", ns):
        eid = entry.find("a:id", ns).text.split("/abs/")[-1]
        base = eid.split("v")[0] if "v" in eid.split("/")[-1] else eid
        title = " ".join(entry.find("a:title", ns).text.split())
        authors = [n.text for n in entry.findall("a:author/a:name", ns)][:8]
        published = entry.find("a:published", ns).text[:4]
        found[base] = {"title": title, "authors": authors, "year": int(published)}
    for key, aid in ARXIV_IDS:
        if aid in found:
            d = found[aid]
            results[key] = {"status": "ok", "arxiv_id": aid,
                            "doi": f"10.48550/arXiv.{aid}",
                            "title": d["title"], "year": d["year"],
                            "container": "arXiv preprint", "type": "posted-content",
                            "authors": d["authors"]}
            print(f"arXiv {key}: OK -> {d['title'][:60]}", flush=True)
        else:
            results[key] = {"arxiv_queried": aid, "status": "not_found_in_arxiv"}
            print(f"arXiv {key}: NOT FOUND", flush=True)
except Exception as e:
    print(f"arXiv batch ERROR: {e}", flush=True)

out = sys.argv[1] if len(sys.argv) > 1 else "second_pass.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
ok = sum(1 for v in results.values() if v["status"] == "ok")
print(f"\nDone: {ok}/{len(results)} verified -> {out}")

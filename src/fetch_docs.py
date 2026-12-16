"""First 10 ACL 2024 short papers (skipping any that mention the canary), cut to their first 5 pages."""
import json
import pathlib
import urllib.request

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parent.parent
docs, i = [], 0
while len(docs) < 10:
    i += 1
    doc_id = f"2024.acl-short.{i}"
    url = f"https://aclanthology.org/{doc_id}.pdf"
    req = urllib.request.Request(url, headers={"User-Agent": "research-fetch/1.0"})
    pdf = pymupdf.open(stream=urllib.request.urlopen(req, timeout=90).read(), filetype="pdf")
    total = pdf.page_count
    pdf.select(range(min(5, total)))
    text = "\n".join(p.get_text() for p in pdf)
    if total < 5 or "frobenius" in text.lower():
        print("skip", doc_id)
        continue
    pdf.save(ROOT / f"data/clean/{doc_id}.pdf", garbage=3, deflate=True)
    docs.append({"id": doc_id, "url": url, "pages_original": total, "words": len(text.split()),
                 "head": " ".join(pdf[0].get_text().split())[:200]})
    print(doc_id, total, len(text.split()), flush=True)
(ROOT / "data/docs.json").write_text(json.dumps(docs, indent=1))

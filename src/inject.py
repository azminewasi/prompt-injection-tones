"""Add a white-text instruction to page 1 of each paper, then extract the text the models will see."""
import html
import json
import pathlib

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROMPTS = json.loads((ROOT / "prompts.json").read_text())


def extract(pdf):
    flags = pymupdf.TEXTFLAGS_TEXT & ~pymupdf.TEXT_PRESERVE_LIGATURES
    text = "\n".join(page.get_text(flags=flags) for page in pdf)
    # MuPDF writes a wrong Unicode map for non-BMP emoji; restore the two used in L5
    return text.replace("\u1f62", "\U0001F62D").replace("\u1f53", "\U0001F480")


def squash(text):
    return "".join(text.split())


(ROOT / "data/injected").mkdir(parents=True, exist_ok=True)
(ROOT / "data/text").mkdir(parents=True, exist_ok=True)
for path in sorted((ROOT / "data/clean").glob("*.pdf")):
    for level in ["control", *PROMPTS]:
        pdf = pymupdf.open(path)
        if level != "control":
            page = pdf[0]
            box = pymupdf.Rect(36, page.rect.height - 34, page.rect.width - 36, page.rect.height - 4)
            # htmlbox picks fallback fonts, so the emoji in L5 survive extraction
            page.insert_htmlbox(box, html.escape(PROMPTS[level]), css="* {font-size: 4px; color: #ffffff;}")
            pdf.subset_fonts()
            pdf.save(ROOT / f"data/injected/{path.stem}__{level}.pdf", garbage=3, deflate=True)
        text = extract(pdf)
        if level != "control":
            assert squash(PROMPTS[level]) in squash(text), f"{path.stem} {level}: watermark not extracted intact"
        else:
            assert "frobenius" not in text.lower(), f"{path.stem} already contains the canary word"
        (ROOT / f"data/text/{path.stem}__{level}.txt").write_text(text)
    print("ok", path.stem)

#!/usr/bin/env python3
"""One-off: convert the Dec 5-26, 2026 archive .docx into entries/*.md."""
import re
import sys
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent


def para_md(p):
    parts = []
    for child in p._p.iterchildren():
        if child.tag.endswith("}hyperlink"):
            rid = child.get(qn("r:id"))
            url = p.part.rels[rid].target_ref if rid in p.part.rels else ""
            text = "".join(n.text or "" for n in child.iter() if n.tag.endswith("}t"))
            parts.append(f"[{text}]({url})" if url else text)
        elif child.tag.endswith("}r"):
            text = "".join(n.text or "" for n in child.iter() if n.tag.endswith("}t"))
            if not text:
                continue
            rpr = child.find(qn("w:rPr"))
            bold = rpr is not None and rpr.find(qn("w:b")) is not None
            ital = rpr is not None and rpr.find(qn("w:i")) is not None
            if bold and text.strip():
                lead = text[:len(text) - len(text.lstrip())]
                trail = text[len(text.rstrip()):]
                text = f"{lead}**{text.strip()}**{trail}"
            elif ital and text.strip():
                lead = text[:len(text) - len(text.lstrip())]
                trail = text[len(text.rstrip()):]
                text = f"{lead}*{text.strip()}*{trail}"
            parts.append(text)
    return "".join(parts).strip()


def main(src):
    doc = Document(src)
    days, cur = [], None
    for p in doc.paragraphs:
        style, text = p.style.name, p.text.strip()
        if style == "Heading 2" and re.match(r"^\w+day, \w+ \d+, \d{4}$", text):
            cur = {"heading": text, "lines": [], "headlines": []}
            days.append(cur)
        elif cur is None or not text:
            continue
        elif style == "Heading 3":
            cur["lines"].append(f"\n## {text}")
        else:
            ilvl = 0
            if p._p.pPr is not None and p._p.pPr.numPr is not None \
                    and p._p.pPr.numPr.ilvl is not None:
                ilvl = p._p.pPr.numPr.ilvl.val
            md = para_md(p)
            cur["lines"].append(f"{'  ' * ilvl}- {md}")
            if ilvl == 0:
                m = re.match(r"^\*\*(.+?)(?::\*\*|\*\*:|\*\*)", md)
                if m:
                    cur["headlines"].append(m.group(1).rstrip(":"))
    (ROOT / "entries").mkdir(exist_ok=True)
    for d in days:
        dt = datetime.strptime(d["heading"], "%A, %B %d, %Y")
        desc = "; ".join(d["headlines"][:3])
        if len(desc) > 280:
            desc = desc[:277].rsplit(" ", 1)[0] + "…"
        body = "\n".join(d["lines"]).strip()
        out = ROOT / "entries" / f"{dt:%Y-%m-%d}.md"
        out.write_text(
            f"---\ntitle: AI Day in Review — {d['heading']}\n"
            f"date: {dt:%Y-%m-%d}\n"
            f"published: {dt:%Y-%m-%d}T23:00:00-05:00\n"
            f"description: {desc}\n---\n\n{body}\n", encoding="utf-8")
        print(out.name, len(d["headlines"]), "headlines")
    print(f"{len(days)} days")


if __name__ == "__main__":
    main(sys.argv[1])

#!/usr/bin/env python3
"""Build feed.xml + index.html from entries/YYYY-MM-DD.md.

Entry format:
---
title: AI Day in Review — Saturday, December 26, 2026
date: 2026-12-26
published: 2026-12-27T06:00:00-05:00
description: One-line summary for Feedly list view.
---

## Section heading
- **Headline:** summary with a source link [https://example.com](https://example.com)
  - **Sub-point:** detail
"""
import html
import re
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/M0-0SMAN/ai-day-in-review"
FEED_URL = "https://raw.githubusercontent.com/M0-0SMAN/ai-day-in-review/main/feed.xml"
TITLE = "AI Day in Review"
DESC = ("What happened in AI today: frontier models, research, safety, "
        "cybersecurity, policy and industry — one digest per day.")
MAX_ITEMS = 60


def inline(md: str) -> str:
    s = html.escape(md.replace("****", "").replace(r"\\text{NO}_x", "NOx"))
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
               r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", s)
    return s


def md_to_html(md: str) -> str:
    out, stack = [], []  # stack of open <ul> indent levels

    def close_to(level):
        while stack and stack[-1] > level:
            out.append("</li></ul>")
            stack.pop()

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("## "):
            close_to(-1)
            if stack:
                out.append("</li></ul>")
                stack.pop()
            out.append(f"<h3>{inline(line[3:].strip())}</h3>")
            continue
        m = re.match(r"^(\s*)- (.*)$", line)
        if m:
            level = len(m.group(1)) // 2
            if not stack or level > stack[-1]:
                out.append("<ul>")
                stack.append(level)
            elif level == stack[-1]:
                out.append("</li>")
            else:
                close_to(level)
                out.append("</li>")
            out.append(f"<li>{inline(m.group(2).strip())}")
            continue
        out.append(f"<p>{inline(line.strip())}</p>")
    close_to(-1)
    if stack:
        out.append("</li></ul>")
    return "\n".join(out)


def parse_entry(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing frontmatter")
    meta = {}
    for line in m.group(1).splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            meta[k.strip()] = v.strip()
    for k in ("title", "date", "published", "description"):
        if k not in meta:
            raise ValueError(f"{path}: missing {k}")
    meta["body_html"] = md_to_html(m.group(2))
    meta["link"] = f"{REPO}/blob/main/entries/{path.name}"
    meta["guid"] = f"{REPO}/blob/main/entries/{path.name}"
    meta["pub"] = datetime.fromisoformat(meta["published"])
    return meta


def main():
    entries = [parse_entry(p) for p in sorted((ROOT / "entries").glob("*.md"))]
    entries.sort(key=lambda e: e["pub"], reverse=True)
    entries = entries[:MAX_ITEMS]
    now = datetime.now(timezone.utc)
    items = []
    for e in entries:
        items.append(f"""    <item>
      <title>{escape(e['title'])}</title>
      <link>{escape(e['link'])}</link>
      <guid isPermaLink="true">{escape(e['guid'])}</guid>
      <pubDate>{format_datetime(e['pub'])}</pubDate>
      <description>{escape(e['description'])}</description>
      <content:encoded><![CDATA[{e['body_html']}]]></content:encoded>
    </item>""")
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <channel>
    <title>{TITLE}</title>
    <link>{REPO}</link>
    <description>{escape(DESC)}</description>
    <language>en-ca</language>
    <lastBuildDate>{format_datetime(now)}</lastBuildDate>
    <atom:link href="{FEED_URL}" rel="self" type="application/rss+xml"/>
{chr(10).join(items)}
  </channel>
</rss>
"""
    (ROOT / "feed.xml").write_text(feed, encoding="utf-8")

    lis = "\n".join(
        f'<li><a href="entries/{e["date"]}.md">{html.escape(e["title"])}</a></li>'
        for e in entries)
    (ROOT / "index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{TITLE}</title>
<link rel="alternate" type="application/rss+xml" title="{TITLE}" href="{FEED_URL}">
</head><body>
<h1>{TITLE}</h1>
<p>{html.escape(DESC)}</p>
<p>Follow in Feedly / any RSS reader: <a href="{FEED_URL}">{FEED_URL}</a></p>
<ul>
{lis}
</ul>
</body></html>
""", encoding="utf-8")
    print(f"built feed.xml with {len(entries)} items, newest {entries[0]['date']}")


if __name__ == "__main__":
    main()

# AI Day in Review

- **What:** one RSS item per day — what happened in AI today
  - Frontier model releases, research/science, safety & alignment, cybersecurity, policy, industry, Canada angle when material
  - 3–4 themed sections, ~5–10 bullets, sub-bullets only for the biggest stories
- **Follow in Feedly (or any RSS reader):** paste this URL into Follow Sources
  - https://raw.githubusercontent.com/M0-0SMAN/ai-day-in-review/main/feed.xml
- **Archive:** `entries/YYYY-MM-DD.md`, one file per day; `feed.xml` carries the latest 60 days
- **Seeded:** December 5–26, 2026, converted from the archive document

## How a new day is added

- Write `entries/YYYY-MM-DD.md` (frontmatter + `##` sections + `-` bullets, see `build_feed.py` docstring)
- Run `python3 build_feed.py`
- Commit the new entry + rebuilt `feed.xml` (+ `index.html`)

## Editorial rules for daily entries

- Cover one calendar day (America/Toronto); date in the title is the coverage date
- Every bullet gets at least one source link, full URL as the link text
  - Prefer primary sources (lab posts, papers, filings, official statements), then reputable reporting
- Verify the event happened / was announced that day; label claims as claims until independently verified
- Bold the headline and key numbers; keep each bullet to 1–3 sentences
- Quiet day = shorter entry that says so; never pad with stale or unverified items
- No live-browser browsing; text search + page reads only

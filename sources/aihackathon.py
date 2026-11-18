"""aihackathon.app — hand-curated index of AI hackathons with verified
cash prizes and registration/submission deadlines. Covers platforms our
scrapers can't reach (Kaggle, Apart Research, Devpost deadlines).

The full dataset is embedded in the homepage as
<script id="data" type="application/json"> — one fetch, no pagination.
"""

import json
import re

from sources.common import fetch_text, iso_date

INDEX = "https://aihackathon.app/"
DATA_RE = re.compile(
    r'<script id="data" type="application/json">(.*?)</script>', re.S)


def _prize(h: dict) -> str | None:
    cash = h.get("cash_usd")
    note = h.get("cash_note")
    if cash:
        amt = f"${cash:,.0f}"
        return note if note and note.startswith(amt) else \
            (f"{amt} — {note}" if note else amt)
    return note or None


def fetch() -> list[dict]:
    html = fetch_text(INDEX)
    m = DATA_RE.search(html)
    if not m:
        return []
    data = json.loads(m.group(1))
    out = []
    for h in data.get("hackathons", []):
        name = h.get("name")
        if not name:
            continue
        platform = (h.get("platform") or "").lower().split()[0].split(".")[0]
        tags = list(dict.fromkeys(
            (h.get("categories") or []) + ([platform] if platform else ["ai"])))
        sub = iso_date(h.get("submit_by"))
        out.append({
            "slug": f"aih-{h.get('id') or name}".lower().replace(" ", "-")[:80],
            "title": name,
            "url": h.get("url", INDEX),
            "start": iso_date(h.get("start")),
            # submission deadline doubles as the end of the build window
            "end": sub,
            "reg_deadline": iso_date(h.get("apply_by")),
            "sub_deadline": sub,
            "location": "Online",
            "prize": _prize(h),
            "tags": tags,
            "source": "aihackathon",
        })
    return out

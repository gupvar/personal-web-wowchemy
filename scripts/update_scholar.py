#!/usr/bin/env python3
"""Update data/scholar.json using the official OpenAlex API.

Google Scholar does not provide a public API, so this workflow tracks live
citation counts via OpenAlex (author A5034903136) and updates the displayed
count whenever OpenAlex surpasses or updates the stored baseline.
"""

from datetime import date
import json
from pathlib import Path
import sys
import urllib.request

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "scholar.json"
OPENALEX_ID = "A5034903136"
OPENALEX_URL = f"https://api.openalex.org/authors/{OPENALEX_ID}"


def main() -> int:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    req = urllib.request.Request(
        OPENALEX_URL,
        headers={"User-Agent": "varungupta-us-site/1.0 (mailto:varun.gupta@ung.edu)"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        author = json.loads(resp.read().decode("utf-8"))

    live_citations = int(author.get("cited_by_count", 0))
    live_h = int((author.get("summary_stats") or {}).get("h_index", 0))
    live_i10 = int((author.get("summary_stats") or {}).get("i10_index", 0))

    changed = False
    if live_citations != data.get("openalex_citations"):
        data["openalex_citations"] = live_citations
        changed = True
    # Keep Google Scholar baseline as a floor, and auto-advance as OpenAlex grows
    if live_citations > int(data.get("citations", 0)):
        data["citations"] = live_citations
        changed = True
    if live_h > int(data.get("h_index", 0)):
        data["h_index"] = live_h
        changed = True
    if live_i10 > int(data.get("i10_index", 0)):
        data["i10_index"] = live_i10
        changed = True

    if changed:
        data["updated_at"] = date.today().isoformat()
        DATA_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"Updated scholar.json: citations={data['citations']}, openalex={live_citations}")
    else:
        print(f"No change (citations={data['citations']}, openalex={live_citations})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Fold data/*.json into site/template.html and write site/index.html."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = {name: json.loads((ROOT / "data" / f"{name}.json").read_text()) for name in ("jobs", "funding", "companies", "meta")}
# Keep the page small: drop fields the page does not read.
for j in data["jobs"]:
    for k in ("dept", "first_seen", "posted", "source"):
        j.pop(k, None)
for f in data["funding"]:
    for k in ("adsh", "first", "raw_name"):
        f.pop(k, None)
blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
tpl = (ROOT / "site" / "template.html").read_text()
assert tpl.count("/*__DATA__*/") == 1, "template needs exactly one data slot"
out = tpl.replace("/*__DATA__*/", blob)
(ROOT / "site" / "index.html").write_text(out)
print(f"site/index.html written: {len(out) // 1024} KB, {len(data['jobs'])} jobs, {len(data['funding'])} funded companies")

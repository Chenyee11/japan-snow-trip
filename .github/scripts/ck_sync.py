"""Mark prep-checklist items as done in index.html from a ck-sync issue body.

Reads the issue body from the BODY environment variable (never from the shell),
accepts only ids that already exist in the CK array, and only ever adds the
done flag. Writes the ids it changed to ck_sync_result.txt.
"""
import os
import re
import sys

body = os.environ.get("BODY", "")
m = re.search(r"<!--\s*ck-sync\s*-->\s*done:\s*([a-z0-9,\s]*)", body)
if not m:
    print("No ck-sync block found")
    open("ck_sync_result.txt", "w").write("")
    sys.exit(0)
ids = [x.strip() for x in m.group(1).split(",") if re.fullmatch(r"[a-z]\d{1,3}", x.strip())]

path = "index.html"
s = open(path, encoding="utf-8").read()
start = s.index("const CK=[")
end = s.index("\n];", start) + 3
block = s[start:end]

changed = []
for i in ids:
    pat = re.compile(r"\['" + re.escape(i) + r"','([^'\n]*)'\]")
    block, n = pat.subn(lambda mm: "['" + i + "','" + mm.group(1) + "',1]", block, count=1)
    if n:
        changed.append(i)

if changed:
    open(path, "w", encoding="utf-8").write(s[:start] + block + s[end:])
open("ck_sync_result.txt", "w").write(",".join(changed))
print("Marked done:", changed or "nothing new")

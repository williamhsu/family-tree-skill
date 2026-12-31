#!/usr/bin/env python3
"""Makes dist/family-tree.zip, the file people upload to the Claude or ChatGPT app.

  python3 tools/build_zip.py

The zip holds one folder, family-tree, with the skill inside. It is the same every time it is built
from the same files, so two people can compare copies."""
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "family-tree")
OUT = os.path.join(ROOT, "dist", "family-tree.zip")
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def problems():
    with open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return ["SKILL.md has no header between --- lines."]
    head = dict(re.findall(r"^([\w-]+):[ ]?(.*)$", m.group(1), re.M))
    out = []
    if head.get("name") != os.path.basename(SKILL):
        out.append("The skill's name must match its folder, %s." % os.path.basename(SKILL))
    if not 0 < len(head.get("description", "")) <= 1024:
        out.append("The description is %d characters; the limit is 1024." % len(head.get("description", "")))
    if set(head) - ALLOWED:
        out.append("The header has parts the Claude app refuses: %s." % ", ".join(sorted(set(head) - ALLOWED)))
    if len(text.splitlines()) > 500:
        out.append("SKILL.md is over 500 lines.")
    for ref in set(re.findall(r"`((?:references|scripts|assets)/[\w./-]+)`", text)):
        if not os.path.exists(os.path.join(SKILL, ref)):
            out.append("SKILL.md points to %s, which is not there." % ref)
    return out


def main():
    bad = problems()
    if bad:
        print("Not built:\n  - " + "\n  - ".join(bad))
        return 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    files = []
    for folder, dirs, names in os.walk(SKILL):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        files += [os.path.join(folder, n) for n in sorted(names) if not n.startswith(".") and not n.endswith(".pyc")]
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files + [os.path.join(ROOT, "LICENSE")]:
            inside = "family-tree/LICENSE" if path.startswith(ROOT + os.sep + "LICENSE") else \
                "family-tree/" + os.path.relpath(path, SKILL).replace(os.sep, "/")
            info = zipfile.ZipInfo(inside, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(path, "rb") as f:
                z.writestr(info, f.read())
    print("Made %s (%d files, %d KB)" % (OUT, len(files) + 1, os.path.getsize(OUT) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())

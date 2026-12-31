#!/usr/bin/env python3
"""Makes one zip for each skill in skills/, the files people upload to the Claude or ChatGPT app.

  python3 tools/build_zip.py                      all of them
  python3 tools/build_zip.py chinese-family-tree  just one

Each zip holds one folder, named after the skill, with SKILL.md at its top.

A skill may use another skill's files by pointing to them as ../family-tree/scripts/... and so on.
That works when the skills sit side by side, as they do in the plugin. A zip has room for only one
skill, so the files it points to are copied into the zip at the same place inside the folder, and
the ../family-tree/ part is taken out of the skill's own .md files. Only scripts/, assets/ and
references/ can be shared this way, and a shared file may not have the same name as one of the
skill's own.

The zips are the same every time they are built from the same files, so two people can compare
copies."""
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
DIST = os.path.join(ROOT, "dist")
SKILL = os.path.join(SKILLS, "family-tree")
OUT = os.path.join(DIST, "family-tree.zip")
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
SHARED = ("scripts", "assets", "references")
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
OWN_LINK = re.compile(r"`((?:references|scripts|assets)/[\w./-]+)`")
BORROWED_LINK = re.compile(r"\.\./([a-z0-9-]+)/((?:%s)/[\w./-]*[\w/])" % "|".join(SHARED))


def skill_folders():
    return [os.path.join(SKILLS, d) for d in sorted(os.listdir(SKILLS))
            if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md"))]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def header(text):
    """The name: value lines between the --- lines at the top, or None."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return dict(re.findall(r"^([\w-]+):[ ]?(.*)$", m.group(1), re.M)) if m else None


def own_files(folder):
    out = []
    for here, dirs, names in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        out += [os.path.join(here, n) for n in sorted(names) if not n.startswith(".") and not n.endswith(".pyc")]
    return out


def borrowed_links(folder):
    """(other skill, path inside it) for every ../other/... link in the skill's .md files."""
    links = set()
    for path in own_files(folder):
        if path.endswith(".md"):
            links |= set(BORROWED_LINK.findall(read(path)))
    return links


def contents(folder):
    """[(file on disk, path inside the zip, rewrite links?)] and a list of problems."""
    name = os.path.basename(folder)
    out, bad, taken = [], [], {}
    for path in own_files(folder):
        inside = os.path.relpath(path, folder).replace(os.sep, "/")
        taken[inside] = path
        out.append((path, inside, path.endswith(".md")))
    for other in sorted({o for o, _ in borrowed_links(folder)}):
        source = os.path.join(SKILLS, other)
        if other == name or not os.path.isfile(os.path.join(source, "SKILL.md")):
            bad.append("%s points to ../%s/, which is not another skill." % (name, other))
            continue
        for part in SHARED:
            for path in own_files(os.path.join(source, part)):
                inside = os.path.relpath(path, source).replace(os.sep, "/")
                if inside in taken and taken[inside] != path:
                    bad.append("%s has its own %s, so %s's cannot go in its zip." % (name, inside, other))
                    continue
                if inside not in taken:
                    taken[inside] = path
                    out.append((path, inside, False))
    return out, bad


def problems(folder=None):
    """What stops a skill, or every skill, from being built. Empty means all is well."""
    if folder is None:
        return [p for f in skill_folders() for p in problems(f)]
    name = os.path.basename(folder)
    text = read(os.path.join(folder, "SKILL.md"))
    head = header(text)
    if head is None:
        return ["%s: SKILL.md has no header between --- lines." % name]
    out = []
    if head.get("name") != name:
        out.append("%s: the skill's name must match its folder." % name)
    if not (NAME.match(head.get("name", "")) and len(head.get("name", "")) <= 64):
        out.append("%s: the name must be up to 64 lowercase letters, digits and single hyphens." % name)
    description = head.get("description", "")
    if not 0 < len(description) <= 1024:
        out.append("%s: the description is %d characters; the limit is 1024." % (name, len(description)))
    if "<" in description or ">" in description:
        out.append("%s: the description may not contain < or >." % name)
    if set(head) - ALLOWED:
        out.append("%s: the header has parts the Claude app refuses: %s." % (name, ", ".join(sorted(set(head) - ALLOWED))))
    if len(text.splitlines()) > 500:
        out.append("%s: SKILL.md is over 500 lines." % name)
    for ref in sorted(set(OWN_LINK.findall(text))):
        if not os.path.exists(os.path.join(folder, ref)):
            out.append("%s: SKILL.md points to %s, which is not there." % (name, ref))
    for other, ref in sorted(borrowed_links(folder)):
        if not os.path.exists(os.path.join(SKILLS, other, ref)):
            out.append("%s points to ../%s/%s, which is not there." % (name, other, ref))
    out += contents(folder)[1]
    return out


def zip_path(folder):
    return os.path.join(DIST, os.path.basename(folder) + ".zip")


def build(folder):
    name = os.path.basename(folder)
    files, _ = contents(folder)
    files.append((os.path.join(ROOT, "LICENSE"), "LICENSE", False))
    os.makedirs(DIST, exist_ok=True)
    out = zip_path(folder)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path, inside, rewrite in sorted(files, key=lambda f: f[1]):
            with open(path, "rb") as f:
                data = f.read()
            if rewrite:
                data = BORROWED_LINK.sub(lambda m: m.group(2), data.decode("utf-8")).encode("utf-8")
            info = zipfile.ZipInfo(name + "/" + inside, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    print("Made %s (%d files, %d KB)" % (out, len(files), os.path.getsize(out) // 1024))
    return out


def main(names=()):
    folders = [f for f in skill_folders() if not names or os.path.basename(f) in names]
    if names and len(folders) != len(set(names)):
        print("No such skill: %s" % ", ".join(sorted(set(names) - {os.path.basename(f) for f in folders})))
        return 1
    bad = [p for f in folders for p in problems(f)]
    if bad:
        print("Not built:\n  - " + "\n  - ".join(bad))
        return 1
    for folder in folders:
        build(folder)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

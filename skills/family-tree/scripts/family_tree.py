#!/usr/bin/env python3
"""Family Tree Skill: turn one family file into a private page and a GEDCOM file.

  python3 family_tree.py check  family.json          say what is wrong or odd
  python3 family_tree.py build  family.json          check, then write family-tree.html and family-tree.ged
  python3 family_tree.py build  family.json --share [--title TITLE]
                                                     also write copies without living people's details
  python3 family_tree.py open   FILE                 turn a .ged file or an earlier page back into family.json
  python3 family_tree.py check  FILE.ged             check a GEDCOM file
  python3 family_tree.py words                       list the page's words, to translate them

Needs Python 3.8 or later and nothing else. It never uses the internet."""
import argparse
import datetime
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ft_gedcom  # noqa: E402
import ft_model  # noqa: E402
import ft_page  # noqa: E402

VERSION = "1.1.0"


def _save(path, data):
    """Writes the whole file or nothing, so a failure never leaves half a tree."""
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    os.replace(tmp, path)


def _tell(title, items):
    if items:
        print("\n%s" % title)
        for i in items:
            print("  - %s" % i)


def _is_gedcom(path):
    return path.lower().endswith((".ged", ".gedcom"))


def _read_bytes(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError as e:
        raise ft_model.FamilyError("I can't open %s: %s." % (path, e.strerror))


def cmd_check(args):
    if _is_gedcom(args.file):
        errors, warnings, n = ft_gedcom.check(_read_bytes(args.file))
        print("%s: %d people, %d families, %d sources." % (args.file, n["INDI"], n["FAM"], n["SOUR"]))
    else:
        d = ft_model.load(args.file)
        errors, warnings = ft_model.check(d)
        print("%s: %d people, %d families, %d sources." % (args.file, len(d["people"]), len(d["families"]), len(d["sources"])))
    _tell("Must fix:", errors)
    _tell("Worth a look:", warnings)
    if not errors and not warnings:
        print("Nothing to fix.")
    return 1 if errors else 0


def cmd_build(args):
    d = ft_model.load(args.file)
    errors, warnings = ft_model.check(d)
    if errors:
        _tell("Nothing was written. Must fix first:", errors)
        _tell("Worth a look:", warnings)
        return 1
    if not d.get("updated"):
        d["updated"] = datetime.date.today().isoformat()
    folder = os.path.dirname(os.path.abspath(args.file))
    out = os.path.abspath(args.out or folder)
    os.makedirs(out, exist_ok=True)
    jobs = [("family-tree", d)]
    look = []
    if args.share:
        shared, look = ft_model.to_share(dict(d, title=args.title) if args.title else d)
        jobs.append(("family-tree-to-share", shared))
    notes = []
    for name, data in jobs:
        page, more = ft_page.build(data, folder)
        ged = ft_gedcom.write(data, VERSION)
        broken, odd, _ = ft_gedcom.check(ged.encode("utf-8"))
        if broken:  # A fault in this script, not in the family file.
            raise ft_model.FamilyError("The GEDCOM file came out wrong, so nothing was written: %s" % broken[0])
        for path, content in ((name + ".html", page), (name + ".ged", ged)):
            _save(os.path.join(out, path), content)
            print("Wrote %s" % os.path.join(out, path))
        notes += more + odd
    _tell("Worth a look:", warnings + list(dict.fromkeys(notes)))
    _tell("Read these before sharing; they may still point to someone living:", look)
    living = sum(1 for p in d["people"] if p["living"])
    if living:
        print("\n%s in this tree may be living. Keep family-tree.html and family-tree.ged private%s."
              % ("1 person" if living == 1 else "%d people" % living, "" if args.share else "; add --share for copies to pass on"))
    return 0


def cmd_open(args):
    raw = _read_bytes(args.file)
    out = os.path.abspath(args.out or os.path.join(os.path.dirname(os.path.abspath(args.file)), "family.json"))
    if os.path.exists(out) and not args.replace:
        raise ft_model.FamilyError("%s is already there. Use --out for another name, or --replace to write over it." % out)
    photos, notes = {}, []
    if _is_gedcom(args.file) or raw.lstrip(b"\xef\xbb\xbf\xff\xfe").startswith((b"0 HEAD", b"0\x00 \x00H")):
        data, notes = ft_gedcom.read(raw)
    else:
        data, photos = ft_page.read(raw.decode("utf-8-sig", "replace"))
        if data.get("shared"):
            notes.append("This is a copy made for sharing, without living people. Use the private copy if you have it.")
    for path, content in photos.items():
        full = os.path.join(os.path.dirname(out), path)
        if not os.path.exists(full):
            os.makedirs(os.path.dirname(full), exist_ok=True)
            _save(full, content)
    _save(out, json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    d = ft_model.tidy(data)
    print("Wrote %s: %d people, %d families, %d sources%s." % (out, len(d["people"]), len(d["families"]), len(d["sources"]),
                                                             ", %d photos" % len(photos) if photos else ""))
    errors, warnings = ft_model.check(d)
    _tell("About this file:", notes)
    _tell("Must fix before building:", errors)
    _tell("Worth a look:", warnings[:40] + (["and %d more" % (len(warnings) - 40)] if len(warnings) > 40 else []))
    return 0


def cmd_words(args):
    print(json.dumps({w: "" for w in ft_page.words()}, ensure_ascii=False, indent=1))
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):  # Windows consoles are not always UTF-8.
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="command", metavar="COMMAND")
    for name, func in (("check", cmd_check), ("build", cmd_build), ("open", cmd_open), ("words", cmd_words)):
        p = sub.add_parser(name)
        p.set_defaults(func=func)
        if name != "words":
            p.add_argument("file")
        if name in ("build", "open"):
            p.add_argument("--out")
        if name == "build":
            p.add_argument("--share", action="store_true")
            p.add_argument("--title", help="another title for the copy to share")
        if name == "open":
            p.add_argument("--replace", action="store_true")
    args = ap.parse_args(argv)
    if not args.command:
        ap.print_help()
        return 2
    try:
        return args.func(args)
    except ft_model.FamilyError as e:
        print("Problem: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

"""GEDCOM 5.5.1: the file format nearly every family tree program can open."""
import datetime
import re

import ft_dates
from ft_model import FORMAT, FamilyError, split_name, tidy

MAX_LINE = 240  # The standard allows 255 characters; counting bytes keeps older programs safe too.
EVENT_TAG = {"baptism": "BAPM", "burial": "BURI", "census": "CENS", "home": "RESI", "school": "EDUC", "work": "OCCU",
             "emigration": "EMIG", "immigration": "IMMI", "citizenship": "NATU", "will": "WILL", "religion": "RELI"}
VALUE_TAGS = {"EDUC", "OCCU", "RELI"}  # Tags whose title is the value: 1 OCCU Farmer
TAG_EVENT = {v: k for k, v in EVENT_TAG.items()}
TAG_EVENT.update(CHR="baptism", CREM="burial", PROB="will")
SURE = {"record": "3", "published": "2", "index": "2", "family": "1", "tree": "0"}
OUR_NAME = "FAMILY_TREE_SKILL"


class Writer:
    def __init__(self):
        self.lines = []

    def add(self, level, tag, value="", xref=""):
        head = "%d %s%s" % (level, xref + " " if xref else "", tag)
        if value == "" or value is None:
            self.lines.append(head)
            return
        value = str(value)
        if re.fullmatch(r"@[A-Z]+\d+@", value):
            self.lines.append("%s %s" % (head, value))
            return
        value = value.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ").replace("@", "@@")
        for i, line in enumerate(value.split("\n")):
            first = head if i == 0 else "%d CONT" % (level + 1)
            pieces = _split(line, MAX_LINE - len(first.encode()) - 12)
            self.lines.append((first + " " + pieces[0]).rstrip(" ") if pieces[0] else first)
            for piece in pieces[1:]:
                self.lines.append("%d CONC %s" % (level + 1, piece))


def _split(text, size):
    """Cuts a long line so no piece starts or ends with a space (programs trim those) and no '@@' is halved."""
    pieces = []
    while len(text.encode("utf-8")) > size:
        cut, used = 0, 0
        for ch in text:
            used += len(ch.encode("utf-8"))
            if used > size:
                break
            cut += 1
        best = cut
        while cut > 1 and (text[cut - 1] == " " or text[cut] == " " or text[cut - 1] == "@" or text[cut] == "@"):
            cut -= 1
        cut = cut if cut > 1 else best
        pieces.append(text[:cut])
        text = text[cut:]
    return pieces + [text]


def write(d, version="1"):
    w = Writer()
    today = datetime.date.today()
    who = {p["id"]: "@I%d@" % (i + 1) for i, p in enumerate(d["people"])}
    fam = {f["id"]: "@F%d@" % (i + 1) for i, f in enumerate(d["families"])}
    src = {s["id"]: "@S%d@" % (i + 1) for i, s in enumerate(d["sources"])}
    kinds = {s["id"]: s["kind"] for s in d["sources"]}
    w.add(0, "HEAD")
    w.add(1, "SOUR", OUR_NAME)
    w.add(2, "VERS", version)
    w.add(2, "NAME", "Family Tree Skill")
    w.add(1, "DATE", "%d %s %d" % (today.day, ft_dates.MONTHS[today.month - 1], today.year))
    w.add(1, "SUBM", "@U1@")
    w.add(1, "GEDC")
    w.add(2, "VERS", "5.5.1")
    w.add(2, "FORM", "LINEAGE-LINKED")
    w.add(1, "CHAR", "UTF-8")
    w.add(1, "NOTE", d["title"])
    w.add(0, "SUBM", xref="@U1@")
    w.add(1, "NAME", "The family")

    def cite(level, ids):
        for s in ids:
            if s in src:
                w.add(level, "SOUR", src[s])
                w.add(level + 1, "QUAY", SURE.get(kinds[s], "1"))

    def fact(level, tag, f, value=""):
        date = ft_dates.parse(f["date"])
        empty = not (date.gedcom or f["place"] or value)
        w.add(level, tag, "Y" if empty and tag in ("BIRT", "DEAT", "MARR", "DIV") else value)
        if f.get("_type"):
            w.add(level + 1, "TYPE", f["_type"])
        if date.gedcom:
            w.add(level + 1, "DATE", date.gedcom)
        if f["place"]:
            w.add(level + 1, "PLAC", f["place"])
        notes = ["How sure: %s." % f["label"]]
        if f["date"] and not date.gedcom:
            notes.append("Date: %s." % f["date"])
        if f.get("as_written"):
            notes.append("Date as written: %s." % f["as_written"])
        if f.get("note"):
            notes.append(str(f["note"]))
        w.add(level + 1, "NOTE", " ".join(notes))
        cite(level + 1, f["sources"])

    def name(level, given, surname, **more):
        full = " ".join(x for x in (given.replace("/", " "), "/%s/" % surname.replace("/", " ") if surname else "") if x)
        w.add(level, "NAME", full or "Unknown")
        if given:
            w.add(level + 1, "GIVN", given)
        if surname:
            w.add(level + 1, "SURN", surname)
        for tag, value in more.items():
            if value:
                w.add(level + 1, tag, value)

    child_in, parent_in = {}, {}
    for f in d["families"]:
        for x in f["parents"]:
            parent_in.setdefault(x, []).append(f)
        for c in f["children"]:
            child_in.setdefault(c["id"], []).append((f, c))

    for p in d["people"]:
        w.add(0, "INDI", xref=who[p["id"]])
        given, surname = split_name(p)
        nick = next((n["name"] for n in p["other_names"] if n.get("kind") == "nickname"), "")
        name(1, given, surname, NICK=nick)
        for n in p["other_names"]:
            if n.get("kind") == "nickname" or not n.get("name"):
                continue
            g, s = split_name(n)
            kind = {"married": "married", "maiden": "maiden"}.get(n.get("kind"), "aka")
            if kind != "aka" and len(str(n["name"]).split()) == 1 and "given" not in n and "surname" not in n and not s:
                g, s = given, g  # "married": "Hale" is a surname on its own.
            name(1, g, s, TYPE=kind)
        w.add(1, "SEX", p["sex"])
        if p["born"]:
            fact(1, "BIRT", p["born"])
        if p["died"]:
            fact(1, "DEAT", p["died"])
        elif not p["living"] and not any(e.get("type") == "burial" for e in p["events"]):
            w.add(1, "DEAT", "Y")
        for e in p["events"]:
            tag, title = EVENT_TAG.get(e.get("type"), "EVEN"), str(e.get("title") or "")
            if tag in VALUE_TAGS:
                fact(1, tag, e, title or e.get("type"))
            elif tag == "EVEN":
                fact(1, tag, dict(e, _type=title or str(e.get("type") or "Event").capitalize()))
            else:
                if title and title.lower() != e.get("type"):
                    e = dict(e, note=". ".join(x for x in (title.rstrip("."), str(e.get("note") or "")) if x))
                fact(1, tag, e)
        for f, c in child_in.get(p["id"], []):
            if c["kind"] == "adopted":
                w.add(1, "ADOP")
                w.add(2, "FAMC", fam[f["id"]])
                w.add(3, "ADOP", "BOTH")
        for f, c in child_in.get(p["id"], []):
            w.add(1, "FAMC", fam[f["id"]])
            if c["kind"] in ("birth", "adopted", "foster"):
                w.add(2, "PEDI", c["kind"])
            else:  # GEDCOM has no word for a stepchild; many programs read these two instead.
                w.add(2, "_FREL", "Step")
                w.add(2, "_MREL", "Step")
            if c["label"] == "proven":
                w.add(2, "STAT", "proven")
            why = ["How sure: %s." % c["label"], str(c.get("why") or "")]
            titles = [s["title"] for s in d["sources"] if s["id"] in c["sources"]]
            if titles:
                why.append("Shown by: %s." % "; ".join(titles))
            w.add(2, "NOTE", " ".join(x for x in why if x))
        for f in parent_in.get(p["id"], []):
            w.add(1, "FAMS", fam[f["id"]])
        for key in ("story", "notes"):
            if p.get(key):
                w.add(1, "NOTE", p[key])
        for item in d["next"] + d["leads"]:
            if item.get("about") == p["id"]:
                text = item.get("do") or item.get("claim")
                if text:
                    w.add(1, "NOTE", "Still to find: %s" % text if item.get("do") else
                          "Not proven, so not in the tree: %s %s" % (text, item.get("why_not_yet") or ""))

    sex = {p["id"]: p["sex"] for p in d["people"]}
    for f in d["families"]:
        w.add(0, "FAM", xref=fam[f["id"]])
        pair = list(f["parents"])
        if len(pair) == 2 and (sex.get(pair[0]) == "F" and sex.get(pair[1]) != "F" or
                               sex.get(pair[1]) == "M" and sex.get(pair[0]) != "M"):
            pair.reverse()
        if len(pair) == 1:
            w.add(1, "WIFE" if sex.get(pair[0]) == "F" else "HUSB", who[pair[0]])
        else:
            for tag, x in zip(("HUSB", "WIFE"), pair):
                w.add(1, tag, who[x])
        for c in f["children"]:
            w.add(1, "CHIL", who[c["id"]])
        if f["married"]:
            fact(1, "MARR", f["married"])
        elif f["together"] == "married":
            w.add(1, "MARR", "Y")
        if f["ended"]:
            how = str(f["ended"].get("how") or "divorced").lower()
            if how.startswith("divorc"):
                fact(1, "DIV", f["ended"])
            else:
                fact(1, "EVEN", dict(f["ended"], _type=how.capitalize()))
        if f.get("why"):
            w.add(1, "NOTE", f["why"])
        if not f["married"]:
            cite(1, f["sources"])

    for s in d["sources"]:
        w.add(0, "SOUR", xref=src[s["id"]])
        w.add(1, "TITL", s["title"] or s["id"])
        if s.get("where") or s.get("link"):
            w.add(1, "PUBL", " ".join(str(x) for x in (s.get("where"), s.get("link")) if x))
        if s.get("says"):
            w.add(1, "TEXT", s["says"])
        read = "Kind: %s." % s["kind"]
        if s.get("read_on"):
            read += " Read on %s." % s["read_on"]
        w.add(1, "NOTE", read)
    w.add(0, "TRLR")
    return "\r\n".join(w.lines) + "\r\n"


# Reading -----------------------------------------------------------------------------------------

class Node:
    __slots__ = ("level", "xref", "tag", "value", "kids", "line")

    def __init__(self, level, xref, tag, value, line):
        self.level, self.xref, self.tag, self.value, self.line, self.kids = level, xref, tag, value, line, []

    def all(self, tag):
        return [k for k in self.kids if k.tag == tag]

    def get(self, tag):
        return next((k for k in self.kids if k.tag == tag), None)

    def text(self, tag=None):
        n = self.get(tag) if tag else self
        if n is None:
            return ""
        out = n.value
        for k in n.kids:
            if k.tag == "CONC":
                out += k.value
            elif k.tag == "CONT":
                out += "\n" + k.value
        return out.replace("@@", "@")


LINE = re.compile(r"^\s*(\d{1,2})\s+(?:(@[^@\s][^@]*@)\s+)?([A-Za-z0-9_]+)(?: (.*))?$")


def decode(raw):
    """(text, note). Files from old programs are not always UTF-8."""
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16"), ""
    try:
        return raw.decode("utf-8-sig"), ""
    except UnicodeDecodeError:
        pass
    m = re.search(rb"1 CHAR (\S+)", raw[:4000])
    named = m.group(1).decode("ascii", "replace") if m else "no named encoding"
    return raw.decode("cp1252", "replace"), ("The file is not UTF-8 (it says %s). Accented letters may be wrong: "
                                             "export it again as UTF-8 if you can." % named)


def parse(text):
    """Returns (records, problems)."""
    records, stack, problems = [], [], []
    for i, line in enumerate(re.split(r"\r\n|\n|\r", text), 1):
        if not line.strip():
            continue
        m = LINE.match(line)
        if not m:
            if stack:  # Some programs break long notes over lines without a tag.
                last = stack[-1]
                last.kids.append(Node(last.level + 1, None, "CONT", line, i))
            problems.append("Line %d is not a GEDCOM line: %s" % (i, line[:60]))
            continue
        level = int(m.group(1))
        node = Node(level, m.group(2), m.group(3).upper(), m.group(4) or "", i)
        while stack and stack[-1].level >= level:
            stack.pop()
        if level == 0:
            records.append(node)
        elif not stack or stack[-1].level != level - 1:
            problems.append("Line %d jumps from level %s to %d." % (i, stack[-1].level if stack else "none", level))
            if stack:
                stack[-1].kids.append(node)
        else:
            stack[-1].kids.append(node)
        stack.append(node)
    return records, problems


def check(raw):
    """Checks the build of a GEDCOM file, not its history. Returns (errors, warnings, counts)."""
    text, note = decode(raw)
    records, errors = parse(text)
    warnings = [note] if note else []
    if not records or records[0].tag != "HEAD":
        errors.append("The file does not start with 0 HEAD.")
    if not records or records[-1].tag != "TRLR":
        errors.append("The file does not end with 0 TRLR, so it may have been cut short.")
    if records and records[0].tag == "HEAD":
        ver = records[0].get("GEDC")
        if not ver or not ver.text("VERS"):
            warnings.append("The header does not say which GEDCOM version this is.")
    by_id = {}
    for r in records:
        if r.xref:
            if r.xref in by_id:
                errors.append("%s is used twice (lines %d and %d)." % (r.xref, by_id[r.xref].line, r.line))
            by_id[r.xref] = r
        elif r.tag in ("INDI", "FAM"):
            errors.append("Line %d: this %s record has no id." % (r.line, r.tag))
    want = {"HUSB": "INDI", "WIFE": "INDI", "CHIL": "INDI", "FAMC": "FAM", "FAMS": "FAM", "SOUR": "SOUR", "SUBM": "SUBM"}

    def walk(n):
        if n.tag in want and n.level > 0 and re.fullmatch(r"@[^@]+@", n.value.strip()):
            t = by_id.get(n.value.strip())
            if t is None:
                errors.append("Line %d points to %s, which is not in the file." % (n.line, n.value.strip()))
            elif t.tag != want[n.tag]:
                errors.append("Line %d: %s should point to a %s record." % (n.line, n.tag, want[n.tag]))
        if n.tag == "DATE" and n.level > 1 and n.value:
            d = ft_dates.parse(re.sub(r"@#D[A-Z ]+@\s*", "", n.value))
            if d.problem and not n.value.startswith("(") and not n.value.upper().startswith("INT "):
                warnings.append('Line %d: the date "%s" is not in GEDCOM form.' % (n.line, n.value))
        for k in n.kids:
            walk(k)

    for r in records:
        walk(r)
    for f in (r for r in records if r.tag == "FAM"):
        for c in f.all("CHIL"):
            t = by_id.get(c.value.strip())
            if t and not any(x.value.strip() == f.xref for x in t.all("FAMC")):
                warnings.append("%s lists %s as a child, but that person does not name the family." % (f.xref, t.xref))
    long = sum(1 for line in re.split(r"\r\n|\n|\r", text) if len(line) > 255)
    if long:
        warnings.append("%d line%s longer than 255 characters; older programs may cut them." % (long, " is" if long == 1 else "s are"))
    counts = {t: sum(1 for r in records if r.tag == t) for t in ("INDI", "FAM", "SOUR")}
    if not counts["INDI"]:
        errors.append("There is nobody in this file.")
    return errors, warnings, counts


def read(raw, title="Our family tree"):
    """Turns a GEDCOM file into a family file. Returns (data, notes)."""
    text, note = decode(raw)
    records, problems = parse(text)
    if not any(r.tag == "INDI" for r in records):
        raise FamilyError("There is nobody in this file, or it is not a GEDCOM file.")
    notes = [note] if note else []
    if problems:
        notes.append("%d line%s could not be read as written; the first: %s"
                     % (len(problems), "" if len(problems) == 1 else "s", problems[0]))
    head = records[0]
    ours = head.tag == "HEAD" and head.text("SOUR") == OUR_NAME
    if ours and head.text("NOTE"):
        title = head.text("NOTE")
    shared = {r.xref: r.text() for r in records if r.tag in ("NOTE", "SNOTE") and r.xref}
    skipped = {}

    def note_of(n):
        out = []
        for k in n.all("NOTE") + n.all("SNOTE"):
            t = shared.get(k.value.strip(), "") if re.fullmatch(r"@[^@]+@", k.value.strip()) else k.text()
            if t:
                out.append(t)
        return out

    sources, src_id = [], {}
    for r in records:
        if r.tag != "SOUR" or not r.xref:
            continue
        sid = "s%d" % (len(sources) + 1)
        src_id[r.xref] = sid
        publ = " ".join(x for x in (r.text("AUTH"), r.text("PUBL")) if x)
        link = re.search(r"https?://\S+", publ + " " + " ".join(note_of(r)))
        s = {"id": sid, "title": r.text("TITL") or r.text("ABBR") or r.xref, "kind": "tree",
             "where": re.sub(r"\s*https?://\S+", "", publ).strip()}
        if link:
            s["link"] = link.group(0).rstrip(".,;)")
        if r.text("TEXT"):
            s["says"] = r.text("TEXT")
        for n in note_of(r):
            m = re.match(r"Kind: (\w+)\.(?: Read on ([\d-]+)\.)?", n)
            if ours and m:
                s["kind"] = m.group(1)
                if m.group(2):
                    s["read_on"] = m.group(2)
        sources.append(s)

    def cites(n):
        out = []
        for k in n.all("SOUR"):
            v = k.value.strip()
            if v in src_id:
                out.append(src_id[v])
            elif k.text() and not v.startswith("@"):
                sid = "s%d" % (len(sources) + 1)
                sources.append({"id": sid, "title": k.text(), "kind": "tree", "where": "Named in the imported file"})
                out.append(sid)
        return list(dict.fromkeys(out))

    def date_of(n):
        raw_date = n.text("DATE")
        value = re.sub(r"@#D(?:GREGORIAN|JULIAN)@\s*", "", raw_date).strip()
        m = re.match(r"INT (.+?) \((.*)\)$", value, re.I)
        return (m.group(1), m.group(2)) if m else (value.strip("()") if value.startswith("(") else value, "")

    def fact(n):
        when, words = date_of(n)
        f = {"date": _plain(when), "place": n.text("PLAC")}
        if words:
            f["as_written"] = words
        said = " ".join(note_of(n))
        m = re.match(r"How sure: ([a-z ]+)\.\s*(?:Date: (.+?)\.\s*)?(?:Date as written: (.+?)\.\s*)?(.*)$", said, re.S) if ours else None
        if m:
            f["label"] = m.group(1)
            f["date"] = f["date"] or m.group(2) or ""
            if m.group(3):
                f["as_written"] = m.group(3)
            said = m.group(4)
        if said:
            f["note"] = said
        c = cites(n)
        if c:
            f["sources"] = c
        return {k: v for k, v in f.items() if v}

    people, pid, used = [], {}, set()
    for r in records:
        if r.tag != "INDI" or not r.xref:
            continue
        names = r.all("NAME")
        given, surname = _name(names[0]) if names else ("Unknown", "")
        p = {"id": "", "name": _join(given, surname), "given": given, "surname": surname}
        year = ""
        others = [{"name": names[0].text("NICK"), "kind": "nickname"}] if names and names[0].text("NICK") else []
        extra = names[1:] + [k for k in (names[0].kids if names else []) if k.tag in ("FONE", "ROMN")]
        for n in extra:
            g, s = _name(n)
            t = n.text("TYPE").lower()
            kind = "married" if "married" in t else "maiden" if "maiden" in t or t == "birth" else \
                "romanised" if n.tag == "ROMN" else "also"
            if g or s:
                others.append({"name": _join(g, s), "given": g, "surname": s, "kind": kind})
        if others:
            p["other_names"] = others
        if r.text("SEX")[:1].upper() in ("M", "F"):
            p["sex"] = r.text("SEX")[:1].upper()
        events, told = [], []
        for k in r.kids:
            if k.tag in ("BIRT", "DEAT"):
                key = "born" if k.tag == "BIRT" else "died"
                f = fact(k)
                if key not in p:
                    p[key] = f or (True if key == "died" else "")
                    if key == "born" and f.get("date"):
                        year = str(ft_dates.year_of(f["date"]) or "")
                elif f:  # A second version of the date: keep it, don't choose silently.
                    events.append(dict(f, type="other", title="Another %s date" % ("birth" if key == "born" else "death")))
            elif k.tag in TAG_EVENT:
                e = dict(fact(k), type=TAG_EVENT[k.tag])
                if k.text() and k.text() != "Y":
                    e["title"] = k.text()
                events.append(e)
            elif k.tag in ("EVEN", "FACT"):
                what = ": ".join(x for x in (k.text("TYPE"), k.text()) if x and x != "Y")
                kind = "military" if what.lower().startswith("military") else "other"
                events.append(dict(fact(k), type=kind, title=what or "Event"))
            elif k.tag not in ("NAME", "SEX", "FAMC", "FAMS", "NOTE", "SNOTE", "SOUR", "CHAN", "REFN", "RIN", "ADOP",
                               "RESN", "CONT", "CONC", "UID", "_UID", "BAPL", "CONL", "ENDL", "SLGC"):
                skipped[k.tag] = skipped.get(k.tag, 0) + 1
        told = [t for t in note_of(r) if not (ours and t.startswith(("Still to find: ", "Not proven, so not in")))]
        if events:
            p["events"] = events
        if told:
            p["notes"] = "\n\n".join(told)
        if p.get("born") == "":
            del p["born"]
        p["id"] = _slug(p["name"], year, used)
        pid[r.xref] = p["id"]
        people.append(p)

    families, link = [], {}
    for r in records:
        if r.tag == "INDI":
            adopted = {k.text("FAMC").strip() for k in r.all("ADOP") if k.get("FAMC")}
            for k in r.all("FAMC"):
                rel = (k.text("PEDI") or k.text("_FREL") or k.text("_MREL")).lower()
                kind = "adopted" if rel.startswith("adop") or k.value.strip() in adopted else \
                    "foster" if rel.startswith("foster") else "step" if rel.startswith("step") else "birth"
                info = {"kind": kind}
                m = re.match(r"How sure: ([a-z ]+)\.\s*(.*?)\s*(?:Shown by: (.*)\.)?$", " ".join(note_of(k)), re.S) if ours else None
                if m:
                    info["label"] = m.group(1)
                    if m.group(2):
                        info["why"] = m.group(2)
                    named = (m.group(3) or "").split("; ")
                    ids = [s["id"] for s in sources if s["title"] in named]
                    if ids:
                        info["sources"] = ids
                link[(r.xref, k.value.strip())] = info
    for r in records:
        if r.tag != "FAM":
            continue
        kids = [c.value.strip() for c in r.all("CHIL")]
        kids += [x for (x, fam) in link if fam == r.xref and x not in kids]
        f = {"id": "f%d" % (len(families) + 1),
             "parents": [pid[k.value.strip()] for k in r.kids if k.tag in ("HUSB", "WIFE") and k.value.strip() in pid],
             "children": []}
        for x in kids:
            if x not in pid:
                notes.append("%s lists a child who is not in the file." % r.xref)
                continue
            info = dict(link.get((x, r.xref), {"kind": "birth"}))
            c = r.all("CHIL")
            mine = next((k for k in c if k.value.strip() == x), None)
            if mine is not None and info["kind"] == "birth":  # Ancestry and others put the relation here.
                rel = (mine.text("_FREL") + " " + mine.text("_MREL")).lower()
                info["kind"] = "adopted" if "adopt" in rel else "step" if "step" in rel else "foster" if "foster" in rel else "birth"
            f["children"].append(dict({"id": pid[x]}, **info))
        if r.get("MARR"):
            f["married"] = fact(r.get("MARR")) or True
        if r.get("DIV"):
            f["ended"] = dict(fact(r.get("DIV")), how="divorced")
        for k in r.all("EVEN"):
            if k.text("TYPE").lower().startswith("separat"):
                f["ended"] = dict(fact(k), how="separated")
        c = cites(r)
        if c:
            f["sources"] = c
        if note_of(r):
            f["why"] = " ".join(note_of(r))
        if f["parents"] or len(f["children"]) > 1:
            families.append(f)
    if skipped:
        notes.append("Left out, because this skill has no place for them: %s."
                     % ", ".join("%s (%d)" % x for x in sorted(skipped.items())))
    data = {"format": FORMAT, "title": title, "start": _start(people, families), "people": people, "families": families, "sources": sources}
    if not ours:
        notes.append("Everything from this file is labelled \"family story\" until someone checks it against a record. "
                     "Its sources are kept, but they have not been opened.")
    full = tidy(data)
    for p, q in zip(people, full["people"]):
        p["living"] = q["living"]
    return data, notes


def _start(people, families):
    """Whom to open the tree on: the first person in the file, unless they are not in its largest family group."""
    near = {}
    for f in families:
        ids = f["parents"] + [c["id"] for c in f["children"]]
        for x in ids:
            near.setdefault(x, set()).update(ids)
    seen, best = set(), []
    for p in people:
        if p["id"] in seen:
            continue
        group, todo = {p["id"]}, [p["id"]]
        while todo:
            for y in near.get(todo.pop(), ()):
                if y not in group:
                    group.add(y)
                    todo.append(y)
        seen |= group
        if len(group) > len(best):
            best = [q["id"] for q in people if q["id"] in group]
    return best[0]


def _name(n):
    raw = n.text().strip()
    m = re.match(r"^(.*?)/(.*?)(?:/(.*))?$", raw, re.S)
    given, surname = (" ".join((m.group(1) + " " + (m.group(3) or "")).split()), m.group(2).strip()) if m else (raw, "")
    if n.text("GIVN"):
        given = n.text("GIVN").strip()
    if not surname:
        surname = " ".join(x for x in (n.text("SPFX"), n.text("SURN")) if x)
        if surname and not n.text("GIVN") and given.endswith(surname):
            given = given[:-len(surname)].strip()
    return given, surname


def _join(given, surname):
    east = re.compile(r"^[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff\uac00-\ud7af\U00020000-\U0003ffff]+$")
    if given and surname and east.match(given) and east.match(surname):
        return surname + given
    return " ".join(x for x in (given, surname) if x) or "Unknown"


def _plain(date):
    """2 APR 1890 -> 2 Apr 1890, ABT -> about."""
    out = date
    for a, b in (("ABT", "about"), ("EST", "about"), ("CAL", "about"), ("BEF", "before"), ("AFT", "after"),
                 ("BET", "between"), ("AND", "and"), ("FROM", "from"), ("TO", "to")):
        out = re.sub(r"\b%s\b\.?" % a, b, out, flags=re.I)
    return re.sub(r"\b(%s)\b" % "|".join(ft_dates.MONTHS), lambda m: m.group(1).capitalize(), out, flags=re.I)


def _slug(name, year, used):
    base = "-".join(re.findall(r"[^\W_]+", name.lower())) or "person"
    base = base[:40] + ("-" + year if year else "")
    out, n = base, 2
    while out in used:
        out, n = "%s-%d" % (base, n), n + 1
    used.add(out)
    return out

"""The family file: read it, tidy it, check it, and make a copy that is safe to share."""
import copy
import datetime
import json
import re

import ft_dates

LABELS = ("proven", "likely", "family story")
SOURCE_KINDS = ("record", "published", "index", "tree", "family")
CHILD_KINDS = ("birth", "adopted", "step", "foster")
NAME_KINDS = ("also", "married", "maiden", "nickname", "romanised", "courtesy", "religious")
EVENT_TYPES = ("baptism", "burial", "census", "home", "work", "school", "military", "emigration",
               "immigration", "citizenship", "will", "religion", "other")
PERSON_KEYS = {"id", "name", "given", "surname", "other_names", "sex", "living", "photo", "born", "died",
               "events", "story", "notes"}
FAMILY_KEYS = {"id", "parents", "together", "married", "ended", "children", "label", "sources", "why"}
FACT_KEYS = {"date", "place", "label", "sources", "note", "as_written", "type", "title", "how"}
SOURCE_KEYS = {"id", "title", "kind", "where", "link", "read_on", "read_by", "says", "language"}
TOP_KEYS = {"format", "title", "start", "language", "updated", "people", "families", "sources", "leads",
            "next", "searched", "words"}
FORMAT = "family-tree-skill/1"
LIVING_YEARS = 110  # Nobody younger than this is assumed to have died.
PARENT_AGE = 13  # The youngest a parent is taken to be when working out who must have died.

COMPOUND = ("歐陽", "欧阳", "司馬", "司马", "諸葛", "诸葛", "上官", "司徒", "東方", "东方", "皇甫", "尉遲", "尉迟",
            "公孫", "公孙", "慕容", "令狐", "夏侯", "端木", "張簡", "张简", "范姜", "남궁", "황보", "제갈", "선우", "독고", "사공")
EAST = re.compile(r"^[\u3400-\u9fff\uf900-\ufaff\uac00-\ud7af\U00020000-\U0003ffff]+$")


class FamilyError(Exception):
    """Something the person or the assistant can fix, said in plain words."""


def load(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise FamilyError("There is no file called %s." % path)
    except UnicodeDecodeError:
        raise FamilyError("%s is not saved as UTF-8 text. Save it again as UTF-8." % path)
    except json.JSONDecodeError as e:
        raise FamilyError("%s is not valid JSON: %s on line %d, column %d." % (path, e.msg, e.lineno, e.colno))
    return tidy(data)


def _list(value, where):
    if value is None:
        return []
    if not isinstance(value, list):
        raise FamilyError("%s should be a list, in [ ]." % where)
    return value


def _fact(value, where):
    """A fact may be written as just a date: "born": "1890"."""
    if value is None or value == "" or value == {}:
        return None
    if isinstance(value, (str, int)):
        value = {"date": str(value)}
    if not isinstance(value, dict):
        raise FamilyError("%s should be a date or an object in { }." % where)
    f = dict(value)
    f["date"] = str(f.get("date") or "").strip()
    f["place"] = str(f.get("place") or "").strip()
    f["sources"] = [str(s) for s in _list(f.get("sources"), where + " sources")]
    f["label"] = _label(f.get("label"))
    return f


def _label(value):
    v = str(value or "").strip().lower().replace("_", " ").replace("-", " ")
    return "family story" if v in ("", "story", "told", "family") else v


def split_name(p):
    """(given, surname). Uses what was given; otherwise takes the last word, or the first character
    of a Chinese or Korean name."""
    name = str(p.get("name") or "").strip()
    given, surname = p.get("given"), p.get("surname")
    if surname is None and given is None:
        if EAST.match(name) and len(name) > 1:
            n = 2 if len(name) > 2 and name.startswith(COMPOUND) else 1
            return name[n:], name[:n]
        words = name.split()
        return (" ".join(words[:-1]), words[-1]) if len(words) > 1 else (name, "")
    given, surname = str(given or "").strip(), str(surname or "").strip()
    if not given and p.get("given") is None:
        given = " ".join((name.replace(surname, " ", 1) if surname else name).split())
    elif given and not surname and p.get("surname") is None:
        surname = " ".join(name.replace(given, " ", 1).split()) if given in name else ""
    return given, surname


def tidy(data):
    """Fills in the parts that may be left out, so everything after this can rely on them."""
    if not isinstance(data, dict):
        raise FamilyError("The family file should be one JSON object, in { }.")
    d = copy.deepcopy(data)
    d["format"] = FORMAT
    d["title"] = str(d.get("title") or "Our family tree")
    for key in ("people", "families", "sources", "leads", "next", "searched"):
        d[key] = _list(d.get(key), '"%s"' % key)
        for i, item in enumerate(d[key]):
            if not isinstance(item, dict):
                raise FamilyError('Entry %d in "%s" should be an object in { }.' % (i + 1, key))
    for i, p in enumerate(d["people"]):
        who = str(p.get("id") or p.get("name") or "person %d" % (i + 1))
        p["id"] = str(p.get("id") or "")
        p["name"] = str(p.get("name") or "").strip()
        p["other_names"] = [{"name": n, "kind": "also"} if isinstance(n, str) else dict(n)
                            for n in _list(p.get("other_names"), "%s: other_names" % who)]
        p["sex"] = {"MALE": "M", "FEMALE": "F", "M": "M", "F": "F"}.get(str(p.get("sex") or "").upper(), "U")
        for key in ("born", "died"):
            p[key] = _fact(p.get(key), "%s: %s" % (who, key))
        # "died": true, or {} with only a label, still says that the person has died.
        if data["people"][i].get("died") is True:
            p["died"] = _fact({"date": ""}, who)
        p["events"] = [_fact(e, "%s: events" % who) for e in _list(p.get("events"), "%s: events" % who)]
        p["events"] = [e for e in p["events"] if e]
    for i, f in enumerate(d["families"]):
        where = "family %s" % (f.get("id") or i + 1)
        f["id"] = str(f.get("id") or "f%d" % (i + 1))
        f["parents"] = [str(x) for x in _list(f.get("parents"), where + ": parents") if x]
        kids = []
        for c in _list(f.get("children"), where + ": children"):
            c = {"id": c} if isinstance(c, str) else dict(c)
            c["id"] = str(c.get("id") or "")
            c["kind"] = str(c.get("kind") or "birth").lower()
            c["label"] = _label(c.get("label"))
            c["sources"] = [str(s) for s in _list(c.get("sources"), where + ": child sources")]
            kids.append(c)
        f["children"] = kids
        f["married"] = _fact(f.get("married"), where + ": married")
        if data["families"][i].get("married") is True:
            f["married"] = _fact({"date": ""}, where)
        f["ended"] = _fact(f.get("ended"), where + ": ended")
        f["together"] = str(f.get("together") or ("married" if f["married"] else "unknown"))
        f["sources"] = [str(s) for s in _list(f.get("sources"), where + ": sources")]
        f["label"] = _label(f.get("label") or (f["married"] or {}).get("label"))
    _living(d)
    for s in d["sources"]:
        s["id"] = str(s.get("id") or "")
        s["title"] = str(s.get("title") or "")
        s["kind"] = str(s.get("kind") or "family").lower()
    d["start"] = str(d.get("start") or (d["people"][0]["id"] if d["people"] else ""))
    return d


def _living(d):
    """Fills in who may be living. Somebody with no dates is old enough to have died if a child or
    grandchild was born long ago."""
    first = {}
    for p in d["people"]:
        years = [ft_dates.year_of(f["date"]) for f in [p["born"], p["died"]] + p["events"] if f and f["date"]]
        first[p["id"]] = min([y for y in years if y] or [9999])
    links = [(x, c["id"]) for f in d["families"] for c in f["children"] if c["kind"] == "birth" for x in f["parents"]]
    for _ in range(60):  # Up one generation at a time; the limit is for files with a loop in them.
        older = [(x, first[c] - PARENT_AGE) for x, c in links if x in first and first.get(c, 9999) < 9999 and first[c] - PARENT_AGE < first[x]]
        if not older:
            break
        for x, y in older:
            first[x] = min(first[x], y)
    for p in d["people"]:
        if not isinstance(p.get("living"), bool):
            gone = p["died"] or any(e.get("type") == "burial" for e in p["events"])
            p["living"] = not gone and datetime.date.today().year - first[p["id"]] < LIVING_YEARS


def facts_of(p):
    """Every dated thing about a person, with a name for messages."""
    out = [("birth", p["born"]), ("death", p["died"])]
    out += [(e.get("title") or e.get("type") or "event", e) for e in p["events"]]
    return [(n, f) for n, f in out if f]


def check(d):
    """Returns (errors, warnings). Errors stop the files from being made."""
    errors, warnings = [], []
    people, sources = {}, {}
    for i, p in enumerate(d["people"]):
        if not p["id"]:
            errors.append("Person %d (%s) needs an \"id\"." % (i + 1, p["name"] or "no name"))
        elif p["id"] in people:
            errors.append('Two people share the id "%s".' % p["id"])
        people[p["id"]] = p
        if not p["name"]:
            warnings.append('"%s" has no name. Write what is known, such as "Unknown" or "Mary, surname unknown".' % p["id"])
        _odd_keys(p, PERSON_KEYS, 'Person "%s"' % p["id"], warnings)
    if not d["people"]:
        errors.append("There is nobody in this tree yet.")
    _odd_keys(d, TOP_KEYS, "The file", warnings)
    for s in d["sources"]:
        if not s["id"]:
            errors.append('A source needs an "id": %s' % (s["title"] or s))
        elif s["id"] in sources:
            errors.append('Two sources share the id "%s".' % s["id"])
        sources[s["id"]] = s
        if s["kind"] not in SOURCE_KINDS:
            errors.append('Source "%s": kind is "%s"; use one of: %s.' % (s["id"], s["kind"], ", ".join(SOURCE_KINDS)))
        if not s["title"]:
            warnings.append('Source "%s" has no title.' % s["id"])
        if s.get("link") and not re.match(r"https?://", str(s["link"])):
            errors.append('Source "%s": the link must start with https:// or http://.' % s["id"])
        if s["kind"] != "family" and not s.get("link") and not s.get("where"):
            warnings.append('Source "%s" says neither where the record is kept nor a link, so nobody can check it.' % s["id"])
        _odd_keys(s, SOURCE_KEYS, 'Source "%s"' % s["id"], warnings)
    if d["people"] and d["start"] not in people:
        errors.append('"start" is "%s", but nobody has that id.' % d["start"])

    used = set()

    def judge(where, item):
        used.update(item["sources"])
        for s in item["sources"]:
            if s not in sources:
                errors.append('%s uses source "%s", which is not in the list of sources.' % (where, s))
        if item["label"] not in LABELS:
            errors.append('%s: "%s" is not a label; use one of: %s.' % (where, item["label"], ", ".join(LABELS)))
            return
        read = [sources[s] for s in item["sources"] if s in sources and sources[s].get("read_on")]
        if item["label"] == "proven":
            good = [s for s in read if s["kind"] == "record"]
            backed = [s for s in read if s["kind"] in ("published", "index")]
            if not good and len(backed) < 2:
                errors.append("%s is marked proven, but no record that someone has read backs it. Add the record "
                              "(with \"read_on\"), or mark it likely." % where)
        elif item["label"] == "likely" and not read and not item.get("why") and not item.get("note"):
            warnings.append("%s is marked likely, but nothing says why. Add a source that was read, or a short note." % where)

    for p in d["people"]:
        who = p["name"] or p["id"]
        for name, f in facts_of(p):
            judge("%s, %s" % (who, name), f)
            _odd_keys(f, FACT_KEYS, "%s, %s" % (who, name), warnings)
            _date(f, "%s, %s" % (who, name), warnings)
        for e in p["events"]:
            if e.get("type") not in EVENT_TYPES:
                warnings.append('%s: event type "%s" is not one I know, so it is kept as "other". Types: %s.'
                                % (who, e.get("type"), ", ".join(EVENT_TYPES)))
        for n in p["other_names"]:
            if n.get("kind", "also") not in NAME_KINDS:
                warnings.append('%s: the kind of name "%s" is not one I know. Kinds: %s.'
                                % (who, n.get("kind"), ", ".join(NAME_KINDS)))
        if p["living"] and p["died"]:
            errors.append("%s is marked as living but also has a death." % who)
        if p["living"] and any(f["sources"] and any(sources.get(s, {}).get("kind") != "family" and sources.get(s, {}).get("read_by") != "person" for s in f["sources"])
                               for _, f in facts_of(p)):
            warnings.append("%s may be living, but has facts from records. Keep only what the family told you." % who)
    _family_checks(d, people, judge, errors, warnings)
    for s in d["sources"]:
        if s["id"] not in used and s["kind"] != "family":
            warnings.append('Source "%s" is not used by any fact.' % s["id"])
    for key in ("leads", "next"):
        for item in d[key]:
            if item.get("about") and item["about"] not in people:
                warnings.append('An entry in "%s" is about "%s", but nobody has that id.' % (key, item["about"]))
    _twins(d, warnings)
    return _once(errors), _once(warnings)


def _once(items):
    return list(dict.fromkeys(items))


def _odd_keys(item, known, where, warnings):
    odd = sorted(k for k in item if k not in known and not k.startswith("_"))
    if odd:
        warnings.append("%s has parts I don't use: %s. They won't show anywhere." % (where, ", ".join(odd)))


def _date(f, where, warnings):
    if f["date"]:
        d = ft_dates.parse(f["date"])
        if d.problem:
            warnings.append('%s: the date "%s" %s.' % (where, f["date"], d.problem))


def _span(fact):
    """(earliest year, latest year) of a fact, with None for an open end."""
    if not fact or not fact["date"]:
        return None, None
    d = ft_dates.parse(fact["date"])
    return (d.first[0] if d.first else None), (d.last[0] if d.last else None)


def _family_checks(d, people, judge, errors, warnings):
    parents_of, birth_families, seen = {}, {}, set()
    for f in d["families"]:
        names = " and ".join(people[x]["name"] for x in f["parents"] if x in people) or "no parents named"
        where = "The family of %s" % names
        _odd_keys(f, FAMILY_KEYS, where, warnings)
        if f["id"] in seen:
            errors.append('Two families share the id "%s".' % f["id"])
        seen.add(f["id"])
        if len(f["parents"]) > 2:
            errors.append("%s lists more than two parents. Make one family for each couple." % where)
        if len(set(f["parents"])) != len(f["parents"]):
            errors.append("%s lists the same person twice." % where)
        if not f["parents"] and len(f["children"]) < 2:
            warnings.append('Family "%s" joins nobody together.' % f["id"])
        for x in f["parents"] + [c["id"] for c in f["children"]]:
            if x not in people:
                errors.append('%s mentions "%s", but nobody has that id.' % (where, x))
        if f["married"]:
            judge("%s, marriage" % where, f["married"])
            _date(f["married"], "%s, marriage" % where, warnings)
        elif len(f["parents"]) == 2:
            judge("%s, being a couple" % where, dict(f, label=f["label"]))
        for c in f["children"]:
            if c["kind"] not in CHILD_KINDS:
                errors.append('%s: "%s" is not a kind of child; use one of: %s.' % (where, c["kind"], ", ".join(CHILD_KINDS)))
            if c["id"] in f["parents"]:
                errors.append("%s is listed as their own parent." % c["id"])
                continue
            if c["id"] not in people:
                continue
            child = people[c["id"]]
            judge("%s as a child of %s" % (child["name"], names), c)
            parents_of.setdefault(c["id"], set()).update(x for x in f["parents"] if x in people)
            if c["kind"] == "birth":
                if c["id"] in birth_families and f["parents"]:
                    warnings.append("%s has two sets of birth parents. Mark one as adopted, step or foster, "
                                    "or move the weaker one to leads." % child["name"])
                birth_families[c["id"]] = f
                for x in f["parents"]:
                    if x in people:
                        _parent_age(people[x], child, warnings)
        m_first, m_last = _span(f["married"])
        for x in f["parents"]:
            if x not in people:
                continue
            p = people[x]
            b_first, _ = _span(p["born"])
            _, d_last = _span(p["died"])
            if m_last and b_first and m_last - b_first < 12:
                warnings.append("%s would have married at %d or younger. Check the dates." % (p["name"], max(0, m_last - b_first)))
            if m_first and d_last and m_first > d_last:
                warnings.append("%s married after dying, by these dates." % p["name"])
    for p in d["people"]:
        b_first, b_last = _span(p["born"])
        d_first, d_last = _span(p["died"])
        if b_first and d_last and d_last < b_first:
            warnings.append("%s died before being born, by these dates." % p["name"])
        if b_last and d_first and d_first - b_last > LIVING_YEARS:
            warnings.append("%s would have lived to %d. Two people may be mixed up." % (p["name"], d_first - b_last))
        if p["living"] and b_last and datetime.date.today().year - b_last > LIVING_YEARS:
            warnings.append("%s is marked as living but was born over %d years ago." % (p["name"], LIVING_YEARS))
    # Nobody can be their own ancestor.
    done = set()
    for start in people:
        path, stack = [], [(start, iter(sorted(parents_of.get(start, ()))))]
        if start in done:
            continue
        on_path = {start}
        path.append(start)
        while stack:
            node, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                stack.pop(); path.pop(); on_path.discard(node); done.add(node)
            elif nxt in on_path:
                errors.append("%s is their own ancestor. Check who is the parent of whom: %s."
                              % (people[nxt]["name"], " < ".join(people[x]["name"] for x in path[path.index(nxt):] + [nxt])))
                done.update(on_path)
                break
            elif nxt not in done:
                stack.append((nxt, iter(sorted(parents_of.get(nxt, ())))))
                path.append(nxt); on_path.add(nxt)


def _parent_age(parent, child, warnings):
    p_first, p_last = _span(parent["born"])
    c_first, c_last = _span(child["born"])
    if p_first and c_last and c_last - p_first < 12:
        warnings.append("%s would have been %d or younger when %s was born. Check the dates."
                        % (parent["name"], max(0, c_last - p_first), child["name"]))
    limit = 55 if parent["sex"] == "F" else 80
    if p_last and c_first and c_first - p_last > limit:
        warnings.append("%s would have been %d when %s was born. A generation may be missing."
                        % (parent["name"], c_first - p_last, child["name"]))
    _, d_last = _span(parent["died"])
    if d_last and c_first and c_first > d_last + (0 if parent["sex"] == "F" else 1):
        warnings.append("%s was born after %s died, by these dates." % (child["name"], parent["name"]))


def _twins(d, warnings):
    seen = {}
    for p in d["people"]:
        year = ft_dates.year_of(p["born"]["date"]) if p["born"] else None
        if p["name"] and year:
            seen.setdefault((p["name"].lower(), year), []).append(p["id"])
    for (name, year), ids in seen.items():
        if len(ids) > 1:
            warnings.append("%s and %s have the same name and birth year. Are they one person?" % (ids[0], ", ".join(ids[1:])))


def to_share(d):
    """A copy without living people's details. Returns (copy, notes to check by hand)."""
    s = copy.deepcopy(d)
    living = [p for p in s["people"] if p["living"]]
    names, firsts = [], {}
    for p in living:
        given = split_name(p)[0]
        for n in [p["name"]] + [x.get("name", "") for x in p["other_names"]]:
            if n and (len(n.split()) > 1 or EAST.match(n) and len(n) > 1):
                names.append(n)
        if given:
            firsts[given.split()[0]] = p["name"]
    names.sort(key=len, reverse=True)
    ids = {p["id"]: "living-%d" % (i + 1) for i, p in enumerate(living)}
    for p in living:
        keep = {"id": ids[p["id"]], "name": "Living person", "given": "Living person", "surname": "", "other_names": [],
                "sex": "U", "living": True, "born": None, "died": None, "events": []}
        p.clear()
        p.update(keep)
    for f in s["families"]:
        alive = any(x in ids for x in f["parents"])
        f["parents"] = [ids.get(x, x) for x in f["parents"]]
        if alive:
            f.update(married=None, ended=None, sources=[], label="family story")
            f.pop("why", None)
        for c in f["children"]:
            if c["id"] in ids:
                c.update(id=ids[c["id"]], label="family story", sources=[])
                c.pop("why", None)
    s["start"] = ids.get(s["start"], s["start"])
    # Research notes are private: they name people freely.
    s["leads"], s["next"], s["searched"] = [], [], []
    used = set()
    for p in s["people"]:
        for _, f in facts_of(p):
            used.update(f["sources"])
        p.pop("notes", None)
    for f in s["families"]:
        used.update(f["sources"] + (f["married"] or {}).get("sources", []))
        for c in f["children"]:
            used.update(c["sources"])
    s["sources"] = [x for x in s["sources"] if x["id"] in used and x["kind"] != "family"]
    kept = {x["id"] for x in s["sources"]}
    look = []

    def clean(value, where):
        if isinstance(value, dict):
            return {k: (value[k] if k in ("id", "start", "photo", "link") else clean(value[k], where)) for k in value}
        if isinstance(value, list):
            return [clean(v, where) for v in value]
        if isinstance(value, str):
            for n in names:
                value = value.replace(n, "a living relative")
            for first, full in firsts.items():
                if re.search(r"(?<!\w)%s(?!\w)" % re.escape(first), value):
                    look.append('%s: "%s" may be about %s, who is living.' % (where, _short(value, first), full))
        return value

    s["title"] = clean(s["title"], "The title")
    for p in s["people"]:
        if not p["living"]:
            for k in list(p):
                if k in ("born", "died", "events", "story") and p[k]:
                    p[k] = clean(p[k], p["name"])
            for _, f in facts_of(p):
                f["sources"] = [x for x in f["sources"] if x in kept]
    for f in s["families"]:
        for item in [f, f["married"]] + f["children"]:
            if item:
                item["sources"] = [x for x in item["sources"] if x in kept]
        for k in ("married", "ended", "why"):
            if f.get(k):
                f[k] = clean(f[k], "A family")
        f["children"] = [clean(c, "A family") for c in f["children"]]
    s["sources"] = [clean(x, "Source %s" % x["id"]) for x in s["sources"]]
    s["shared"] = True
    return s, _once(look)


def _short(text, word):
    i = text.find(word)
    return ("…" if i > 25 else "") + text[max(0, i - 25):i + 40].strip() + ("…" if len(text) > i + 40 else "")

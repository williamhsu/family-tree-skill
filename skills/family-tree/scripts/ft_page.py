"""The family page: one HTML file that works offline and holds the whole family file inside it."""
import base64
import html
import json
import os
import re

import ft_dates
from ft_model import FamilyError

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
TEMPLATE = os.path.join(ASSETS, "page.html")
PHOTO_TYPES = {b"\xff\xd8\xff": "jpeg", b"\x89PNG": "png", b"GIF8": "gif", b"RIFF": "webp"}
MAX_PHOTO = 1500000  # About one phone photo at medium size; bigger ones make the page too heavy to email.


def template():
    with open(TEMPLATE, encoding="utf-8") as f:
        return f.read()


def ready_words(lang):
    """The page's words in a language that comes with the skill, or {}."""
    lang = str(lang or "").lower()
    if lang.startswith("zh"):
        old = any(x in lang for x in ("hant", "tw", "hk", "mo"))
        name = "zh-Hant" if old else "zh-Hans"
    else:
        name = lang.split("-")[0]
    path = os.path.join(ASSETS, "words", name + ".json")
    if not re.match(r"^[A-Za-z-]+$", name) or not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _json(value):
    # "<" is written as an escape so no text in the family file can end the script tag.
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") \
        .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def _years(p):
    def show(fact):
        if not fact or not fact["date"]:
            return ""
        d = ft_dates.parse(fact["date"])
        if not d.gedcom or d.gedcom.startswith("("):
            return ""
        y = str(ft_dates.year_of(fact["date"]) or "")
        if d.gedcom.startswith("BET"):
            if d.last[0] - d.first[0] <= 2:  # An age at death or in a census gives a pair of years.
                return "c. %d" % d.first[0] if d.first[0] != d.last[0] else y
            return "%d/%d" % (d.first[0], d.last[0])
        return {"ABT": "c. ", "BEF": "before ", "AFT": "after "}.get(d.gedcom[:3], "") + y
    b, e = show(p["born"]), show(p["died"])
    if p["living"]:
        return b
    return "%s–%s" % (b or "?", e or "?") if b or e else ""


def build(d, folder):
    """Returns (html, notes). Photos are looked for next to the family file."""
    photos, notes = {}, []
    for p in d["people"]:
        path = p.get("photo")
        if not path or path in photos:
            continue
        full = os.path.normpath(os.path.join(folder, str(path)))
        if not os.path.isfile(full):
            notes.append("%s: the photo %s is not there, so the page shows initials." % (p["name"], path))
            continue
        if os.path.getsize(full) > MAX_PHOTO:
            notes.append("%s: the photo %s is over 1.5 MB. Save a smaller copy to show it." % (p["name"], path))
            continue
        with open(full, "rb") as f:
            raw = f.read()
        kind = next((v for k, v in PHOTO_TYPES.items() if raw.startswith(k)), None)
        if not kind:
            notes.append("%s: %s is not a JPEG, PNG, WebP or GIF picture." % (p["name"], path))
            continue
        photos[path] = "data:image/%s;base64,%s" % (kind, base64.b64encode(raw).decode("ascii"))
    years = {p["id"]: {"text": _years(p), "living": p["living"], "sort": ft_dates.year_of(p["born"]["date"]) if p["born"] else None} for p in d["people"]}
    lang = re.sub(r"[^A-Za-z0-9-]", "", str(d.get("language") or "en")) or "en"
    ready = ready_words(lang)
    if ready:
        d = dict(d, words=dict(ready, **{k: v for k, v in (d.get("words") or {}).items() if v}))
    elif not lang.lower().startswith("en") and not d.get("words"):
        notes.append('The page is in English. To put its buttons in "%s", see "Another language" in references/files.md.' % lang)
    parts = {"title": html.escape(d["title"]), "lang": lang, "data": _json(d), "photos": _json(photos), "years": _json(years)}
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: parts[m.group(1)], template())
    return page, notes


def read(text):
    """Gets the family file and its photos back out of a page. Returns (data, {path: bytes})."""
    def part(name):
        m = re.search(r'<script type="application/json" id="%s">(.*?)</script>' % name, text, re.S)
        return json.loads(m.group(1)) if m else None
    data = part("family-data")
    if not data:
        raise FamilyError("This page was not made by this skill, so there is no family file inside it.")
    ready = ready_words(data.get("language"))
    if ready:  # Keep only words the family changed.
        data["words"] = {k: v for k, v in (data.get("words") or {}).items() if ready.get(k) != v}
        if not data["words"]:
            del data["words"]
    photos = {}
    for path, uri in (part("family-photos") or {}).items():
        clean = os.path.normpath(path)
        if os.path.isabs(clean) or clean.startswith("..") or ":" in clean:
            continue  # Never write outside the family's own folder.
        photos[clean] = base64.b64decode(uri.split(",", 1)[1])
    return data, photos


def words():
    """Every piece of text on the page, so it can be put in the family's language."""
    src = template()
    found = re.findall(r'\bt\("([^"]+)"', src) + re.findall(r'part\("([^"]+)","([^"]+)"', src)
    out = []
    for f in found:
        out += [f] if isinstance(f, str) else list(f)
    for block in re.findall(r"(?:EV|NAME|K|KIND)=\{(.*?)\}", src):
        out += re.findall(r':"([^"]+)"', block)
    out += re.findall(r'\[\["tree","Tree"\],\["people","People"\],\["todo","Still to find"\],\["sources","Sources"\]\]', src) and \
        ["Tree", "People", "Still to find", "Sources"]
    out += ["Smaller", "Larger", "Start", "Back to the start", "a record someone has read says so",
            "the evidence points this way", "told or copied, not checked yet", "Husband or wife", "Partner",
            "Separated", "Divorced", "adopted", "step", "foster", "about", "before", "after"]
    return [w for w in dict.fromkeys(out)]

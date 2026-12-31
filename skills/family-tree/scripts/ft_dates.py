"""Dates as people write them: read, compare, and write as GEDCOM 5.5.1."""
import calendar
import re

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
FULL = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST",
        "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]
WORDS = {
    "ABT": ("ABT", "ABOUT", "AROUND", "CIRCA", "CA", "C", "APPROX", "APPROXIMATELY", "~", "EST", "ESTIMATED", "CAL"),
    "BEF": ("BEF", "BEFORE", "BY"),
    "AFT": ("AFT", "AFTER", "SINCE"),
}
UNKNOWN = {"", "?", "UNKNOWN", "NOT KNOWN", "N/A", "NONE"}


class Date:
    """One date. `first` and `last` are (year, month, day) bounds, or None when unreadable."""

    def __init__(self, text, gedcom="", first=None, last=None, problem=""):
        self.text, self.gedcom, self.first, self.last, self.problem = text, gedcom, first, last, problem

    @property
    def year(self):
        return self.first[0] if self.first else None


def _month(word):
    w = word.strip(".,").upper()
    if len(w) < 3 or not w.isalpha():
        return None
    for i, name in enumerate(FULL):
        if name.startswith(w) or w == "SEPT" and i == 8:
            return i + 1
    return None


def _simple(text):
    """'2 Apr 1890', 'April 2, 1890', 'Apr 1890', '1890', '1890-04-02', '1731/32', '1890年4月2日'.
    Returns (year, month, day, dual) or None."""
    t = text.strip().strip(",.")
    m = re.fullmatch(r"(\d{3,4})年(?:(\d{1,2})月(?:(\d{1,2})日)?)?", t)
    if not m:
        m = re.fullmatch(r"(\d{4})-(\d{1,2})(?:-(\d{1,2}))?", t)
    if m:
        y, mo, d = (int(x) if x else None for x in m.groups())
        return _valid(y, mo, d, "")
    parts = [p for p in re.split(r"[\s,]+", t) if p]
    month, numbers, dual = None, [], ""
    for i, p in enumerate(parts):
        found = _month(p) if month is None else None
        if found:
            month = (i, found)
            continue
        two = re.fullmatch(r"(\d{3,4})/(\d{2})", p)
        if two:
            numbers.append((i, int(two.group(1))))
            dual = "/" + two.group(2)
            continue
        n = re.fullmatch(r"(\d{1,4})(?:st|nd|rd|th)?\.?", p, re.I)
        if not n:
            return None
        numbers.append((i, int(n.group(1))))
    if month is None:
        return _valid(numbers[0][1], None, None, dual) if len(numbers) == 1 and numbers[0][1] >= 100 else None
    if len(numbers) == 1:
        return _valid(numbers[0][1], month[1], None, dual) if numbers[0][1] >= 100 else None
    if len(numbers) != 2:
        return None
    a, b = numbers[0][1], numbers[1][1]
    day, year = (b, a) if a > 31 else (a, b)
    return _valid(year, month[1], day, dual)


def _valid(y, m, d, dual):
    if not y or not 1 <= y <= 2999 or (m is not None and not 1 <= m <= 12):
        return None
    if d is not None and not 1 <= d <= calendar.monthrange(y, m)[1]:
        # 29 Feb 1700 was a real day in the old (Julian) calendar.
        if not (m == 2 and d == 29 and y % 4 == 0):
            return None
    return y, m, d, dual


def _ged(p):
    y, m, d, dual = p
    return " ".join(x for x in (str(d) if d else "", MONTHS[m - 1] if m else "", "%d%s" % (y, dual)) if x)


def _low(p):
    return p[0], p[1] or 1, p[2] or 1


def _high(p):
    # In a dual year (1731/32) the later year is the one we count by now.
    y = p[0] + (1 if p[3] else 0)
    return y, p[1] or 12, p[2] or 31


def parse(text):
    """Reads a date. Never raises; an unreadable date keeps its words and explains the problem."""
    raw = re.sub(r"\s+", " ", str(text or "")).strip()
    if raw.upper() in UNKNOWN:
        return Date(raw)
    s = raw.replace("–", "-").replace("—", "-")
    if s.startswith("(") and s.endswith(")"):
        return Date(raw, _phrase(s[1:-1]), problem="is kept as words, so it can't be compared or sorted")
    one = _simple(s)
    if one:
        return Date(raw, _ged(one), _low(one), _high(one))
    m = re.fullmatch(r"(\d{3})0'?s", s)
    if m:
        y = int(m.group(1) + "0")
        return Date(raw, "BET %d AND %d" % (y, y + 9), (y, 1, 1), (y + 9, 12, 31))
    m = (re.fullmatch(r"(?:between|bet\.?)\s+(.+?)\s+(?:and|-|&)\s+(.+)", s, re.I)
         or re.fullmatch(r"(\d{3,4})\s*-\s*(\d{3,4})", s) or re.fullmatch(r"(.+?)\s+or\s+(.+)", s, re.I))
    if m:
        a, b = _simple(m.group(1)), _simple(m.group(2))
        if a and b and _low(a) <= _high(b):
            return Date(raw, "BET %s AND %s" % (_ged(a), _ged(b)), _low(a), _high(b))
    m = re.fullmatch(r"from\s+(.+?)(?:\s+to\s+(.+))?", s, re.I)
    if m:
        a, b = _simple(m.group(1)), _simple(m.group(2)) if m.group(2) else None
        if a and (b or not m.group(2)):
            return Date(raw, "FROM " + _ged(a) + (" TO " + _ged(b) if b else ""), _low(a), _high(b or a))
    m = re.fullmatch(r"(~|[A-Za-z]+\.?)\s*(.+)", s)
    if m:
        word, rest = m.group(1).rstrip(".").upper(), _simple(m.group(2))
        if rest:
            for tag, words in WORDS.items():
                if word in words:
                    if tag == "BEF":
                        return Date(raw, "BEF " + _ged(rest), None, _high(rest))
                    if tag == "AFT":
                        return Date(raw, "AFT " + _ged(rest), _low(rest), None)
                    lo, hi = _low(rest), _high(rest)
                    return Date(raw, "ABT " + _ged(rest), (lo[0] - 3, 1, 1), (hi[0] + 3, 12, 31))
    hint = "is not a date I can read; write it like 2 Apr 1890, Apr 1890, about 1890 or 1885-1890"
    if re.fullmatch(r"\d{1,2}[/.]\d{1,2}[/.]\d{2,4}", s):
        hint = "could be read two ways; write the month as a word, like 2 Apr 1890"
    return Date(raw, _phrase(raw), problem=hint)


def _phrase(words):
    """GEDCOM allows a date in words, in brackets, up to 35 characters in all."""
    clean = words.replace("(", "").replace(")", "").strip()
    return "(%s)" % clean if clean and len(clean) <= 33 else ""


def year_of(text):
    """The year to show and sort by, or None."""
    d = parse(text)
    if d.gedcom.startswith("ABT"):
        return d.first[0] + 3
    if d.first:
        return d.first[0]
    return d.last[0] if d.last else None

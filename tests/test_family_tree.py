"""Run from the repository folder:  python3 -m unittest discover -s tests"""
import contextlib
import datetime
import io
import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "skills", "family-tree", "scripts"))
import family_tree  # noqa: E402
import ft_dates  # noqa: E402
import ft_gedcom  # noqa: E402
import ft_model  # noqa: E402
import ft_page  # noqa: E402


def person(id, name, sex="U", born=None, died=None, **more):
    p = dict(id=id, name=name, sex=sex, **more)
    if born:
        p["born"] = born
    if died:
        p["died"] = died
    return p


def tree(people, families=(), **more):
    return ft_model.tidy(dict(title="Test family", people=list(people), families=list(families), **more))


RECORD = {"id": "s1", "title": "Parish register", "kind": "record", "where": "County archive", "read_on": "2026-12-30"}


def big_tree(n=300):
    """Couples having three children each, until there are n people."""
    people, families = [person("p0", "Ann Root", "F", "1700", "1760"), person("p1", "Bob Root", "M", "1698", "1755")], []
    couples = [("p1", "p0", 1700)]
    while len(people) < n:
        dad, mum, year = couples.pop(0)
        kids = []
        for i in range(3):
            if len(people) >= n:
                break
            kid = "p%d" % len(people)
            boy = i % 2 == 0
            people.append(person(kid, "Child%d Root" % len(people), "M" if boy else "F", str(year + 25 + i), str(year + 80)))
            kids.append(kid)
            if len(people) < n:
                mate = "p%d" % len(people)
                people.append(person(mate, "Mate%d Other" % len(people), "F" if boy else "M", str(year + 26 + i), str(year + 81)))
                couples.append((kid, mate, year + 25) if boy else (mate, kid, year + 25))
        families.append({"id": "f%d" % len(families), "parents": [dad, mum], "married": str(year + 23), "children": kids})
    return tree(people, families)


class Dates(unittest.TestCase):
    def test_everyday_dates_become_gedcom(self):
        for said, wanted in {
            "2 Apr 1890": "2 APR 1890", "April 2, 1890": "2 APR 1890", "2nd April 1890": "2 APR 1890", "Apr 1890": "APR 1890",
            "1890": "1890", "1890-04-02": "2 APR 1890", "1890-04": "APR 1890", "about 1890": "ABT 1890", "c. 1890": "ABT 1890",
            "ca 1890": "ABT 1890", "~1890": "ABT 1890", "before 1890": "BEF 1890", "after Apr 1890": "AFT APR 1890",
            "1885-1890": "BET 1885 AND 1890", "1885–1890": "BET 1885 AND 1890", "between 1885 and 1890": "BET 1885 AND 1890",
            "1889 or 1890": "BET 1889 AND 1890", "1890s": "BET 1890 AND 1899", "from 1890 to 1895": "FROM 1890 TO 1895",
            "11 Feb 1731/32": "11 FEB 1731/32", "Sept 1890": "SEP 1890", "1890年4月2日": "2 APR 1890", "29 Feb 1700": "29 FEB 1700",
        }.items():
            d = ft_dates.parse(said)
            self.assertEqual((d.gedcom, d.problem), (wanted, ""), said)

    def test_unknown_dates_are_quiet(self):
        for said in ("", None, "unknown", "?", "Not known"):
            d = ft_dates.parse(said)
            self.assertEqual((d.gedcom, d.problem, d.year), ("", "", None))

    def test_unclear_dates_are_never_guessed(self):
        for said in ("04/02/1890", "31 Feb 1890", "the spring before the war", "光緒十六年"):
            d = ft_dates.parse(said)
            self.assertTrue(d.problem, said)
            self.assertIsNone(d.year, said)
        self.assertIn("month as a word", ft_dates.parse("04/02/1890").problem)
        self.assertEqual(ft_dates.parse("光緒十六年").gedcom, "(光緒十六年)")

    def test_never_raises(self):
        for said in ("-", "( )", "about", "between and", "1890-", "12", "Apr", "0", "99999", "from", "5 5 5", "\x00", "😀 1890"):
            ft_dates.parse(said)


class Names(unittest.TestCase):
    def test_splitting(self):
        for p, wanted in [
            ({"name": "William Bennett"}, ("William", "Bennett")), ({"name": "王大明"}, ("大明", "王")),
            ({"name": "歐陽修"}, ("修", "歐陽")), ({"name": "김철수"}, ("철수", "김")), ({"name": "Rose"}, ("Rose", "")),
            ({"name": "Ludwig van Beethoven", "surname": "van Beethoven"}, ("Ludwig", "van Beethoven")),
            ({"name": "Bridget, surname unknown", "given": "Bridget", "surname": ""}, ("Bridget", "")),
            ({"name": "Björk Guðmundsdóttir", "surname": ""}, ("Björk Guðmundsdóttir", "")),
        ]:
            self.assertEqual(ft_model.split_name(p), wanted, p)


class Checks(unittest.TestCase):
    def errors(self, d):
        return " ".join(ft_model.check(d)[0])

    def warnings(self, d):
        return " ".join(ft_model.check(d)[1])

    def test_proven_needs_a_record_someone_read(self):
        born = {"date": "1890", "label": "proven", "sources": ["s1"]}
        self.assertIn("no record that someone has read", self.errors(tree([person("a", "A B", born=born)])))
        unread = dict(RECORD, read_on="")
        self.assertIn("no record", self.errors(tree([person("a", "A B", born=born, died="1950")], sources=[unread])))
        copied = dict(RECORD, kind="tree")
        self.assertIn("no record", self.errors(tree([person("a", "A B", born=born, died="1950")], sources=[copied])))
        self.assertEqual("", self.errors(tree([person("a", "A B", born=born, died="1950")], sources=[RECORD])))

    def test_unlabelled_is_a_family_story(self):
        self.assertEqual(tree([person("a", "A B", born="1890")])["people"][0]["born"]["label"], "family story")

    def test_broken_links_are_named(self):
        said = self.errors(tree([person("a", "Ann B")], [{"parents": ["zed"], "children": ["a"]}]))
        self.assertIn('"zed"', said)

    def test_own_ancestor(self):
        d = tree([person(x, x.upper()) for x in "abc"], [{"parents": ["a"], "children": ["b"]}, {"parents": ["b"], "children": ["c"]},
                                                        {"parents": ["c"], "children": ["a"]}])
        self.assertIn("their own ancestor", self.errors(d))

    def test_cousins_who_married_are_fine(self):
        d = tree([person(x, x.upper(), died="1900") for x in "gabcde"], [
            {"parents": ["g"], "children": ["a", "b"]}, {"parents": ["a"], "children": ["c"]},
            {"parents": ["b"], "children": ["d"]}, {"parents": ["c", "d"], "children": ["e"]}])
        self.assertEqual("", self.errors(d))

    def test_impossible_ages(self):
        mum, dad = person("m", "Mum X", "F", "1880", "1930"), person("d", "Dad X", "M", "1885", "1900")
        kid = person("k", "Kid X", "M", "1940", "2000")
        said = self.warnings(tree([mum, dad, kid], [{"parents": ["m", "d"], "children": ["k"]}]))
        self.assertIn("born after Mum X died", said)
        self.assertIn("born after Dad X died", said)
        self.assertIn("would have been 60", said)

    def test_two_sets_of_birth_parents(self):
        d = tree([person(x, x.upper(), died="1950") for x in "abcd"], [{"parents": ["a"], "children": ["d"]}, {"parents": ["b"], "children": ["d"]}])
        self.assertIn("two sets of birth parents", self.warnings(d))

    def test_living_is_assumed_until_shown(self):
        now = datetime.date.today().year
        d = tree([person("a", "A", born=str(now - 80)), person("b", "B"), person("c", "C", born=str(now - 130)), person("e", "E", died=True)])
        self.assertEqual([p["living"] for p in d["people"]], [True, True, False, False])

    def test_parents_of_people_born_long_ago_are_not_living(self):
        old = datetime.date.today().year - 100
        d = tree([person("kid", "Kid", born=str(old)), person("ma", "Ma"), person("gran", "Gran"), person("step", "Step")],
                 [{"parents": ["ma"], "children": ["kid"]}, {"parents": ["gran"], "children": ["ma"]},
                  {"parents": ["step"], "children": [{"id": "kid", "kind": "step"}]}])
        self.assertEqual([p["living"] for p in d["people"]], [True, False, False, True])

    def test_loops_do_not_hang(self):
        d = tree([person("a", "A", born="1980"), person("b", "B")], [{"parents": ["a"], "children": ["b"]}, {"parents": ["b"], "children": ["a"]}])
        self.assertTrue(ft_model.check(d)[0])

    def test_a_paper_the_family_read_out_is_not_a_search(self):
        for reader, warned in (("person", False), ("ai", True)):
            d = tree([person("a", "Ann", born={"date": "1970", "sources": ["s"]}, living=True)],
                     sources=[{"id": "s", "title": "Household register", "kind": "record", "where": "At home", "read_on": "2026-12-30", "read_by": reader}])
            self.assertEqual("Keep only what the family told you" in self.warnings(d), warned)

    def test_plain_messages_for_broken_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "family.json")
            for text, wanted in (('{"people": [}', "line 1"), ("[]", "one JSON object"), ('{"people": {}}', "should be a list")):
                with open(path, "w") as f:
                    f.write(text)
                with self.assertRaises(ft_model.FamilyError) as e:
                    ft_model.load(path)
                self.assertIn(wanted, str(e.exception))
        with self.assertRaises(ft_model.FamilyError):
            ft_model.load("/nowhere/family.json")


class Gedcom(unittest.TestCase):
    def ok(self, d):
        text = ft_gedcom.write(d)
        errors, warnings, counts = ft_gedcom.check(text.encode("utf-8"))
        self.assertEqual(errors, [])
        self.assertEqual(counts["INDI"], len(d["people"]))
        self.assertLessEqual(max(len(line.encode()) for line in text.split("\r\n")), 255)
        return text

    def test_other_scripts(self):
        text = self.ok(tree([
            person("w", "王大明", "M", "1890年4月2日", "1950", other_names=[{"name": "Wang Ta-ming", "kind": "romanised"}, {"name": "子明", "kind": "courtesy"}]),
            person("k", "김철수", "M", died="1980"), person("r", "Иван Петров", "M", died="1920"), person("h", "דוד כהן", "M", died="1930"),
            person("a", "محمد الحداد", "M", died="1940")]))
        for part in ("1 NAME 大明 /王/", "1 NAME 철수 /김/", "1 NAME Иван /Петров/", "1 NAME דוד /כהן/", "2 DATE 2 APR 1890"):
            self.assertIn(part, text)

    def test_long_text_comes_back_whole(self):
        story = ("Word " * 90 + "end.\nSecond line with an @ sign and 漢字" + "字" * 300 + "\n\nLast.").strip()
        d = tree([person("a", "Ann Lee", died="1900", story=story)])
        text = self.ok(d)
        data, _ = ft_gedcom.read(text.encode("utf-8"))
        self.assertEqual(data["people"][0]["notes"], story)

    def test_second_marriage_and_half_siblings(self):
        d = tree([person("h", "Tom Hill", "M", "1850", "1920"), person("w1", "Ada Fox", "F", "1852", "1880"), person("w2", "Eva Dunn", "F", "1860", "1930"),
                  person("a", "Al Hill", "M", "1875", "1940"), person("b", "Bo Hill", "M", "1885", "1950")],
                 [{"parents": ["h", "w1"], "married": "1873", "children": ["a"]},
                  {"parents": ["w2", "h"], "married": "1882", "ended": {"how": "divorced", "date": "1890"}, "children": ["b"]}])
        text = self.ok(d)
        self.assertEqual(text.count("1 FAMS @F"), 4)
        fam2 = text.split("0 @F2@ FAM")[1]
        self.assertIn("1 HUSB @I1@\r\n1 WIFE @I3@", fam2)
        self.assertIn("1 DIV\r\n2 DATE 1890", fam2)

    def test_the_title_comes_back(self):
        d = tree([person("a", "Al Hill", events=[{"type": "military", "title": "Army", "date": "1898"}])])
        self.assertEqual(ft_gedcom.read(ft_gedcom.write(d).encode())[0]["title"], "Test family")

    def test_adoption_step_and_foster(self):
        people = [person(x, x.upper() + " Roe", died="1950") for x in ("bm", "am", "af", "kid", "s", "t")]
        d = tree(people, [{"parents": ["bm"], "children": ["kid"]},
                          {"parents": ["am", "af"], "children": [{"id": "kid", "kind": "adopted"}, {"id": "s", "kind": "step"}, {"id": "t", "kind": "foster"}]}])
        text = self.ok(d)
        self.assertIn("1 ADOP\r\n2 FAMC @F2@\r\n3 ADOP BOTH", text)
        self.assertIn("2 PEDI adopted", text)
        self.assertIn("2 PEDI foster", text)
        self.assertIn("2 _FREL Step", text)
        back = ft_model.tidy(ft_gedcom.read(text.encode())[0])
        kinds = sorted((c["id"].split("-")[0], c["kind"]) for f in back["families"] for c in f["children"])
        self.assertEqual(kinds, [("kid", "adopted"), ("kid", "birth"), ("s", "step"), ("t", "foster")])

    def test_unknown_things_stay_unknown(self):
        text = self.ok(tree([person("a", "", died=True), person("b", "Mary", born="unknown", living=True)]))
        self.assertIn("1 NAME Unknown", text)
        self.assertIn("1 DEAT Y", text)
        self.assertNotIn("DATE unknown", text)
        self.assertNotIn("1 DEAT", text.split("0 @I2@ INDI")[1])

    def test_labels_and_sources_survive_the_trip(self):
        fact = {"date": "about 1890", "place": "Cork", "label": "proven", "sources": ["s1"], "note": "Age 40 in 1930."}
        d = tree([person("a", "Ann Lee", "F", fact, "1950"), person("b", "Bo Lee", "M", "1912", "1970")],
                 [{"parents": ["a"], "children": [{"id": "b", "label": "likely", "why": "Same street.", "sources": ["s1"]}]}], sources=[RECORD])
        back = ft_model.tidy(ft_gedcom.read(ft_gedcom.write(d).encode())[0])
        born = back["people"][0]["born"]
        self.assertEqual((born["date"], born["label"], born["note"]), ("about 1890", "proven", "Age 40 in 1930."))
        kid = back["families"][0]["children"][0]
        self.assertEqual((kid["label"], kid["why"], len(kid["sources"])), ("likely", "Same street.", 1))
        self.assertEqual((back["sources"][0]["kind"], back["sources"][0]["read_on"]), ("record", "2026-12-30"))

    def test_other_programs_files_are_not_trusted(self):
        raw = ("0 HEAD\n1 SOUR Other\n1 GEDC\n2 VERS 5.5.1\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Ann /Lee/\n1 BIRT\n2 DATE ABT 1890\n2 SOUR @S1@\n"
               "1 _FOO x\n0 @S1@ SOUR\n1 TITL Some tree\n0 TRLR\n").encode()
        data, notes = ft_gedcom.read(raw)
        self.assertEqual(ft_model.tidy(data)["people"][0]["born"]["label"], "family story")
        self.assertIn("_FOO", " ".join(notes))
        self.assertIn("until someone checks it", " ".join(notes))

    def test_checker_finds_damage(self):
        good = ft_gedcom.write(tree([person("a", "Ann Lee"), person("b", "Bo Lee")], [{"parents": ["a"], "children": ["b"]}]))
        for broken, wanted in ((good.replace("0 TRLR\r\n", ""), "cut short"), (good.replace("0 @I2@ INDI", "0 @I9@ INDI"), "not in the file"),
                               (good.replace("2 GIVN Ann", "4 GIVN Ann"), "jumps"), (good.replace("0 @I2@ INDI", "0 @I1@ INDI"), "used twice")):
            self.assertIn(wanted, " ".join(ft_gedcom.check(broken.encode())[0]))

    def test_old_encodings(self):
        text = "0 HEAD\r\n1 CHAR ANSI\r\n0 @I1@ INDI\r\n1 NAME José /Peña/\r\n0 TRLR\r\n"
        data, notes = ft_gedcom.read(text.encode("cp1252"))
        self.assertEqual(data["people"][0]["name"], "José Peña")
        self.assertIn("not UTF-8", notes[0])
        self.assertEqual(ft_gedcom.read(text.encode("utf-16"))[0]["people"][0]["name"], "José Peña")

    def test_three_hundred_people(self):
        d = big_tree()
        self.assertEqual(len(d["people"]), 300)
        self.assertEqual(ft_model.check(d)[0], [])
        text = self.ok(d)
        back = ft_model.tidy(ft_gedcom.read(text.encode())[0])
        self.assertEqual((len(back["people"]), len(back["families"])), (300, len(d["families"])))


class Page(unittest.TestCase):
    def test_nothing_in_the_family_file_can_run(self):
        nasty = "</script><script>alert(1)</script><!--"
        page, _ = ft_page.build(tree([person("a", nasty, died="1900", story=nasty)], title_x=1), ".")
        self.assertNotIn("<script>alert", page)
        self.assertEqual(ft_page.read(page)[0]["people"][0]["name"], nasty)

    def test_no_outside_requests(self):
        page = ft_page.template()
        self.assertIn("default-src 'none'", page)
        self.assertEqual(re.findall(r'(?:src|href)="?https?:', page), [])

    def test_words_can_be_translated(self):
        words = ft_page.words()
        for w in ("Tree", "People", "Proven", "Family story", "Born", "Best next steps", "Find a person"):
            self.assertIn(w, words)

    def test_ready_translations(self):
        folder = os.path.join(ft_page.ASSETS, "words")
        for name in os.listdir(folder):
            ready = ft_page.ready_words(name[:-5])
            self.assertEqual(sorted(ready), sorted(ft_page.words()), name)
            for said, other in ready.items():
                self.assertTrue(other.strip(), "%s: %s" % (name, said))
                self.assertEqual(said.count("%"), other.count("%"), "%s: %s" % (name, said))
        self.assertEqual(ft_page.ready_words("zh-TW")["Family story"], "家人口述")
        self.assertEqual(ft_page.ready_words("../x"), {})

    def test_own_words_win_and_ready_ones_stay_out_of_the_file(self):
        page, _ = ft_page.build(tree([person("a", "王美玲")], language="zh-Hant", words={"Tree": "世系圖"}), ".")
        self.assertIn("已證實", page)
        self.assertEqual(ft_page.read(page)[0]["words"], {"Tree": "世系圖"})


class OtherPrograms(unittest.TestCase):
    def test_opens_on_the_largest_family_not_on_a_loner(self):
        ged = "0 HEAD\n1 CHAR UTF-8\n0 @I1@ INDI\n1 NAME Lone /One/\n0 @I2@ INDI\n1 NAME Ma /Hill/\n1 FAMS @F1@\n0 @I3@ INDI\n1 NAME Kid /Hill/\n1 FAMC @F1@\n0 @F1@ FAM\n1 WIFE @I2@\n1 CHIL @I3@\n0 TRLR\n"
        data, _ = ft_gedcom.read(ged.encode())
        self.assertEqual({p["id"]: p["name"] for p in data["people"]}[data["start"]], "Ma Hill")

    def test_two_possible_years_read_as_about(self):
        page, _ = ft_page.build(tree([person("a", "Ada", born="1890-1891", died="1961"), person("b", "Bo", born="1880-1890", died="1950")]), ".")
        self.assertIn("c. 1890–1961", page)
        self.assertIn("1880/1890–1950", page)


class CommandLine(unittest.TestCase):
    def run_it(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = family_tree.main(list(args))
        return code, out.getvalue()

    def family(self, folder, data):
        path = os.path.join(folder, "family.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        return path

    def test_example_round_trip_with_photos(self):
        source = os.path.join(ROOT, "examples", "bennett", "family.json")
        with tempfile.TemporaryDirectory() as folder:
            code, said = self.run_it("build", source, "--out", folder)
            self.assertEqual(code, 0, said)
            code, said = self.run_it("open", os.path.join(folder, "family-tree.html"))
            self.assertEqual(code, 0, said)
            before, after = ft_model.load(source), ft_model.load(os.path.join(folder, "family.json"))
            self.assertEqual(before, after)
            self.assertTrue(os.path.exists(os.path.join(folder, "photos", "arthur.jpg")))
            code, said = self.run_it("open", os.path.join(folder, "family-tree.ged"))
            self.assertEqual(code, 1)  # Never writes over an existing family file.
            self.assertIn("already there", said)

    def test_errors_write_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.family(folder, {"people": [{"id": "a", "name": "A", "born": {"date": "1890", "label": "proven"}}]})
            code, said = self.run_it("build", path)
            self.assertEqual(code, 1)
            self.assertIn("Nothing was written", said)
            self.assertEqual(os.listdir(folder), ["family.json"])

    def test_shared_copy_hides_the_living(self):
        year = str(datetime.date.today().year - 40)
        with tempfile.TemporaryDirectory() as folder:
            path = self.family(folder, {"title": "Family of Zelda Quimby", "start": "z", "people": [
                {"id": "zelda", "name": "Zelda Quimby", "born": {"date": year, "place": "Secretville"}, "notes": "phone 555", "photo": "z.jpg"},
                {"id": "gran", "name": "Ada Quimby", "died": "1980", "notes": "private note", "born": "1900",
                 "story": "Raised Zelda Quimby. Zelda still has the clock."}],
                "families": [{"parents": ["gran"], "children": [{"id": "zelda", "why": "Zelda said so"}]}],
                "next": [{"about": "zelda", "do": "Ask Zelda"}], "start": "zelda"})
            code, said = self.run_it("build", path, "--share")
            self.assertEqual(code, 0, said)
            self.assertIn("may be about Zelda Quimby", said)
            code, said = self.run_it("build", path, "--share", "--title", "The Quimbys")
            with open(os.path.join(folder, "family-tree-to-share.html"), encoding="utf-8") as f:
                self.assertIn("<title>The Quimbys</title>", f.read())
            for name in ("family-tree-to-share.html", "family-tree-to-share.ged"):
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    text = f.read()
                for secret in ("Zelda Quimby", "Secretville", year, "555", "private note", "Zelda said so", "Ask Zelda", "zelda"):
                    self.assertNotIn(secret, text, name)
                self.assertIn("Ada", text)
                self.assertIn("a living relative", text)

    def test_page_photos_cannot_escape_the_folder(self):
        page, _ = ft_page.build(tree([person("a", "A")]), ".")
        page = page.replace('id="family-photos">{}', 'id="family-photos">{"../../evil.jpg":"data:image/jpeg;base64,AAAA","/abs.jpg":"data:x;base64,AAAA"}')
        self.assertEqual(ft_page.read(page)[1], {})


if __name__ == "__main__":
    unittest.main()

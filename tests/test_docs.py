"""The examples in the documents must really work."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(ROOT, "skills", "family-tree", "scripts"), os.path.join(ROOT, "tools")]
import build_zip  # noqa: E402
import ft_dates  # noqa: E402
import ft_gedcom  # noqa: E402
import ft_model  # noqa: E402

SKILL = os.path.join(ROOT, "skills", "family-tree")
CHINESE = os.path.join(ROOT, "skills", "chinese-family-tree")


def text(*path):
    with open(os.path.join(*path), encoding="utf-8") as f:
        return f.read()


class Documents(unittest.TestCase):
    def setUp(self):
        self.files = text(SKILL, "references", "files.md")

    def test_example_family_file(self):
        d = ft_model.tidy(json.loads(re.search(r"```json\n(.*?)```", self.files, re.S).group(1)))
        self.assertEqual(ft_model.check(d), ([], []))

    def test_example_gedcom(self):
        raw = next(b for b in re.findall(r"^```\w*\n(.*?)^```", self.files, re.S | re.M) if b.startswith("0 HEAD"))
        self.assertEqual(ft_gedcom.check(raw.encode())[:2], ([], []))

    def test_dates_in_the_guide(self):
        line = next(x for x in self.files.splitlines() if x.startswith("Write dates in English"))
        for said in re.findall(r"`([^`{]+)`", line)[:8]:
            self.assertEqual(ft_dates.parse(said).problem, "", said)

    def test_guide_names_every_choice_the_script_knows(self):
        for word in ft_model.EVENT_TYPES + ft_model.NAME_KINDS + ft_model.CHILD_KINDS + ft_model.SOURCE_KINDS + ft_model.LABELS:
            self.assertIn(word, self.files)

    def test_links_between_files(self):
        for folder, _, names in os.walk(SKILL):
            for name in names:
                if name.endswith(".md"):
                    for ref in re.findall(r"`(references/[\w-]+\.md)`", text(folder, name)):
                        self.assertTrue(os.path.exists(os.path.join(SKILL, ref)), "%s points to %s" % (name, ref))

    def test_the_product_is_named_once_in_the_skill(self):
        words = "".join(text(folder, n) for folder, _, names in os.walk(SKILL) for n in names if n.endswith((".md", ".yaml", ".html")))
        self.assertEqual(len(re.findall(r"familytreesapp|Family Trees\b", words)), 2)  # The name and its address, in one line.

    def test_zip(self):
        self.assertEqual(build_zip.problems(), [])
        self.assertEqual(build_zip.main(), 0)
        names = zipfile.ZipFile(build_zip.OUT).namelist()
        self.assertIn("family-tree/SKILL.md", names)
        self.assertEqual({n.split("/")[0] for n in names}, {"family-tree"})

    def test_versions_agree(self):
        import family_tree
        plugin = json.loads(text(ROOT, ".claude-plugin", "plugin.json"))["version"]
        skills = {re.search(r'version: "([\d.]+)"', text(folder, "SKILL.md")).group(1) for folder in build_zip.skill_folders()}
        self.assertEqual(skills | {plugin, family_tree.VERSION}, {plugin})
        self.assertIn("## %s" % plugin, text(ROOT, "CHANGELOG.md"))


class ChineseSkill(unittest.TestCase):
    """The Chinese skill borrows the English skill's scripts and guides, and its zip must stand alone."""

    def test_every_skill_has_a_good_header(self):
        self.assertEqual(sorted(os.path.basename(f) for f in build_zip.skill_folders()), ["chinese-family-tree", "family-tree"])
        for folder in build_zip.skill_folders():
            head = build_zip.header(text(folder, "SKILL.md"))
            self.assertRegex(head["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertLessEqual(len(head["name"]), 64)
            self.assertTrue(0 < len(head["description"]) <= 1024, len(head["description"]))
            self.assertEqual(head["name"], os.path.basename(folder))

    def test_description_triggers_in_both_languages(self):
        description = build_zip.header(text(CHINESE, "SKILL.md"))["description"]
        for word in ("Chinese", "Taiwan", "族譜", "家譜", "宗譜", "尋根", "戶籍謄本", "籍貫", "外省"):
            self.assertIn(word, description)

    def test_links_in_the_source(self):
        for folder, _, names in os.walk(CHINESE):
            for name in names:
                if not name.endswith(".md"):
                    continue
                words = text(folder, name)
                for other, ref in build_zip.BORROWED_LINK.findall(words):
                    self.assertTrue(os.path.exists(os.path.join(ROOT, "skills", other, ref)), "%s points to ../%s/%s" % (name, other, ref))
                for ref in re.findall(r"`(?:references/)?([\w-]+\.md)`", re.sub(r"\.\./[\w-]+/[\w/-]+\.md", "", words)):
                    self.assertTrue(os.path.exists(os.path.join(CHINESE, "references", ref)), "%s points to %s" % (name, ref))

    def test_zip_stands_alone(self):
        self.assertEqual(build_zip.main(["chinese-family-tree"]), 0)
        z = zipfile.ZipFile(build_zip.zip_path(CHINESE))
        names = z.namelist()
        self.assertEqual({n.split("/")[0] for n in names}, {"chinese-family-tree"})
        self.assertEqual([n for n in names if n.endswith("SKILL.md")], ["chinese-family-tree/SKILL.md"])
        head = build_zip.header(z.read("chinese-family-tree/SKILL.md").decode("utf-8"))
        self.assertEqual(head["name"], "chinese-family-tree")
        for needed in ("scripts/family_tree.py", "assets/page.html", "references/files.md", "references/taiwan-1949.md", "LICENSE"):
            self.assertIn("chinese-family-tree/" + needed, names)
        with tempfile.TemporaryDirectory() as folder:
            z.extractall(folder)
            skill = os.path.join(folder, "chinese-family-tree")
            for here, _, files in os.walk(skill):
                for name in files:
                    if name.endswith(".md"):
                        words = text(here, name)
                        self.assertNotIn("../family-tree/", words, name)
                        for ref in re.findall(r"`((?:references|scripts|assets)/[\w./-]+)`", words):
                            self.assertTrue(os.path.exists(os.path.join(skill, ref)), "%s points to %s" % (name, ref))
            example = os.path.join(ROOT, "examples", "bennett", "family.json")
            done = subprocess.run([sys.executable, os.path.join(skill, "scripts", "family_tree.py"), "build", example, "--out", folder],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertTrue(os.path.exists(os.path.join(folder, "family-tree.html")))

    def test_a_clash_is_refused(self):
        clash = os.path.join(CHINESE, "scripts", "family_tree.py")
        os.makedirs(os.path.dirname(clash))
        try:
            with open(clash, "w") as f:
                f.write("")
            self.assertTrue(any("cannot go in its zip" in p for p in build_zip.problems(CHINESE)))
        finally:
            os.remove(clash)
            os.rmdir(os.path.dirname(clash))


if __name__ == "__main__":
    unittest.main()

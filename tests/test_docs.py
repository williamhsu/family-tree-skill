"""The examples in the documents must really work."""
import json
import os
import re
import sys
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
        self.assertEqual({plugin, family_tree.VERSION, re.search(r'version: "([\d.]+)"', text(SKILL, "SKILL.md")).group(1)}, {plugin})
        self.assertIn("## %s" % plugin, text(ROOT, "CHANGELOG.md"))


if __name__ == "__main__":
    unittest.main()

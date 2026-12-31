# The files

- `family.json`: the working file. You write it; the person rarely needs to see it.
- `family-tree.html`: the private page. One file, works offline, holds the whole of `family.json` and the photos.
- `family-tree.ged`: GEDCOM 5.5.1, the format family tree programs share.

Contents: [Commands](#commands) · [Shape of family.json](#shape-of-familyjson) · [Dates](#dates) · [Names](#names) · [Families](#families) · [Photos](#photos) · [Another language](#another-language) · [Without Python](#without-python)

## Commands

Run them from the folder that holds `family.json`. `SKILL` is this skill's folder.

```
python3 SKILL/scripts/family_tree.py check family.json
python3 SKILL/scripts/family_tree.py build family.json [--out FOLDER] [--share [--title "TITLE"]]
python3 SKILL/scripts/family_tree.py open  FILE.ged|family-tree.html [--out family.json]
python3 SKILL/scripts/family_tree.py check FILE.ged
```

`build` checks first and writes nothing if something must be fixed. It needs Python 3.8 or later, installs nothing and never goes online.

## Shape of family.json

```json
{
 "title": "The Hill family",
 "start": "ann",
 "updated": "2026-12-30",
 "people": [
  {"id": "ann", "name": "Ann Hill", "sex": "F", "living": true, "born": {"date": "1975", "place": "Leeds, England"}},
  {"id": "tom", "name": "Tom Hill", "sex": "M", "living": true},
  {"id": "ada", "name": "Ada Fox", "sex": "F",
   "other_names": [{"name": "Ada Hill", "kind": "married"}],
   "born": {"date": "about 1890", "place": "York, England", "label": "likely", "sources": ["s1"], "note": "Aged 21 in 1911."},
   "died": {"date": "1962"},
   "events": [{"type": "census", "date": "2 Apr 1911", "place": "York", "label": "proven", "sources": ["s1"]}],
   "story": "Kept the shop open through the war.",
   "notes": "Anything still to check about her."}
 ],
 "families": [
  {"id": "f1", "parents": ["ada"], "children": [{"id": "tom", "label": "family story", "why": "Told by Ann."}]},
  {"id": "f2", "parents": ["tom"], "children": ["ann"]}
 ],
 "sources": [
  {"id": "s1", "title": "1911 census of England, Ada Fox, York", "kind": "record", "where": "The National Archives, Kew",
   "link": "https://example.org/record", "read_on": "2026-12-30", "read_by": "person", "says": "Ada Fox, daughter, 21, dressmaker"}
 ],
 "leads": [{"about": "ada", "claim": "An Ada Fox was baptised in Selby in 1889.", "why_not_yet": "Her parents' names are not known."}],
 "next": [{"about": "ada", "do": "Order Ada's marriage certificate.", "where": "General Register Office, paid", "why": "It names her father."}],
 "searched": [{"on": "2026-12-30", "where": "FreeBMD", "for": "Ada Fox marriages 1910 to 1925, York", "result": "three possible, none certain"}]
}
```

- Everything but `id` and `name` can be left out. Leave out what you do not know; never write a guess to fill a space.
- A fact (`born`, `died`, `married`, an event) can be just a date, `"born": "1890"`, or an object with `date`, `place`, `label`, `sources`, `note`, `as_written`. No label means `family story`.
- `"died": true` means dead, date unknown. Use it only when somebody knows. For a person who must have died because of their age, leave it out: the script works that out from their own dates and their children's.
- `story` shows on the page and goes into a shared copy. `notes` never leaves the private copy, so put doubts, gossip and who said what there.
- Source `kind`: `record` (certificate, census, register, gravestone, letter from the time), `published` (book, newspaper), `index` (an index or transcript), `tree` (someone's tree, Wikipedia, a page that gives no sources), `family` (told by a relative). Fill in `read_on` only when someone really read it, and `read_by` with `ai` or `person`.
- A record printed word for word in a book is still a `record`; name the book in `where`. A national museum, park or archive page about someone is `published`.
- Event `type`: baptism, burial, census, home, work, school, military, emigration, immigration, citizenship, will, religion, other. Add a `title` to say more, such as "Tram driver".
- `start` is the person the tree opens on.

## Dates

Write dates in English in any of these ways: `2 Apr 1890`, `Apr 1890`, `1890`, `about 1890`, `before 1890`, `after 1890`, `1885-1890`, `1890s`. Write the month as a word: `04/02/1890` is refused because it means two different days. Put the original in `as_written` for other calendars: `{"date": "1890", "as_written": "光緒十六年"}`. Only convert a day when you are sure of the calendar.

## Names

- Write the name as the person used it, in its own script: `"name": "王大明"`. Common Chinese and Korean surnames are split correctly. If the surname is not first or last, or has two words, give it: `"given": "Ludwig", "surname": "van Beethoven"`.
- No surname known: `"name": "Bridget, surname unknown", "given": "Bridget", "surname": ""`.
- Women go under their birth surname, with the married name in `other_names`. If the birth surname is unknown, use the first married name you know and say so in `notes`; later married names go in `other_names`.
- Kinds of other name: also, married, maiden, nickname, romanised, courtesy, religious.

## Families

- One family for each couple. Second marriage: a second family with the same person in it. One known parent is fine. No known parent is fine too, to keep brothers and sisters together.
- A marriage goes on the family: `"together": "married", "married": {"date": "3 Jun 1912", "place": "York", "label": "likely", "sources": ["s2"]}`. `together` can be married, partners or unknown. `"ended": {"how": "divorced", "date": "1950"}`.
- Children: `kind` is birth, adopted, step or foster. An adopted child can be in two families, one of them `birth`.
- Somebody in between whose name is not known ("Tom's gran", but through which parent?): add the missing person, who must have existed, as `"name": "Tom's mother or father", "given": "Tom's mother or father", "surname": ""`, and ask. Never give them a name.
- `label`, `sources` and `why` on the child say how sure the parent link is. This is the most important label in the file.

## Photos

Put small pictures in a `photos` folder beside `family.json` and write `"photo": "photos/ada.jpg"`. JPEG, PNG, WebP or GIF, under 1.5 MB. Never identify someone from their face; ask who it is. Pictures of documents do not go in the page: keep them in a `records` folder and name the file in the source's `where`.

## Another language

For a family that does not read English, set `"language"`. The page is ready in `zh-Hant` (Taiwan, Hong Kong), `zh-Hans`, `ja`, `ko` and `es`; nothing else to do. For another language, run `python3 SKILL/scripts/family_tree.py words`, translate the list and put it in `family.json` as `"words": {"Tree": "Baum", ...}`, keeping `%` where it stands. The same works for changing a word you do not like. Write titles, places, stories and notes in their language too. Labels in the file stay in English.

## Without Python

**You can make files but not run Python:** write the GEDCOM below by hand. Do not hand-build the web page; give the tree as text in the chat.

**You can only write in the chat:** show the tree as an indented list with a label after each name. Then give the GEDCOM in one code block, and tell the person to paste it into a plain text file named `family-tree.ged`. Keep it to a few dozen people.

```
0 HEAD
1 SOUR FAMILY_TREE_SKILL
1 SUBM @U1@
1 GEDC
2 VERS 5.5.1
2 FORM LINEAGE-LINKED
1 CHAR UTF-8
0 @U1@ SUBM
1 NAME The family
0 @I1@ INDI
1 NAME Ada /Fox/
1 SEX F
1 BIRT
2 DATE ABT 1890
2 PLAC York, England
2 NOTE How sure: likely. Aged 21 in 1911.
1 DEAT
2 DATE 1962
1 FAMS @F1@
0 @I2@ INDI
1 NAME Tom /Hill/
1 SEX M
1 FAMC @F1@
0 @F1@ FAM
1 WIFE @I1@
1 CHIL @I2@
0 TRLR
```

Check by hand: every `FAMC` and `FAMS` points to a family that lists that person back, every id is used once, months are three English letters in capitals (JAN, FEB, MAR...), `ABT`, `BEF`, `AFT` and `BET 1885 AND 1890` are the only words before a date, someone who has died with no known date gets `1 DEAT Y`, and the last line is `0 TRLR`.

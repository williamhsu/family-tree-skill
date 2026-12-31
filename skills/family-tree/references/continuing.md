# Continuing in a new chat

You remember nothing from earlier chats. The files do. Trust them over anything you think you recall.

## Which file did they bring?

- **`family-tree.html`**: the best one. It holds everything, including photos. Do not read it as text, because the pictures fill the chat. Run:
  `python3 scripts/family_tree.py open family-tree.html`
  This writes `family.json` and the photos beside it.
- **`family.json`**: use it as it is, after `check`.
- **A `.ged` file**, from any program:
  `python3 scripts/family_tree.py open their-file.ged`
  Facts from another program come in as `family story`, even with sources attached, because nobody here has checked them. Say so. Tell them what it says was left behind.
- **A page made for sharing** (`family-tree-to-share.html`): living people are missing. Ask for the private one.
- **Nothing**: ask them to look for `family-tree.html` in their downloads or in the earlier chat. If it is gone, start again from what they remember. Do not pretend to know.

`build` writes `family-tree.html` and `family-tree.ged`. If a file of theirs has one of those names in the same folder, copy it to a new name first, such as `family-tree-before-2026-12-30.html`. Tell them the old one is there.

## First reply

For a `.ged` from another program, say instead who is in it, how far back it goes, whether it names any records, and what looks wrong. Build it, so they can see it. If the first person is a stranger to them, set `start` to someone they know.

For their own tree:

Four or five lines, then a question:

1. Who the tree starts from, how many people, how far back.
2. How many parent links are proven, likely and family story.
3. What was tried last, and what came of it (`searched`).
4. The best next step (`next`), and anything the checker thinks is wrong.
5. "Shall I go on with that, or is there something new from the family?"

Ask whether anyone has died, been born or married since, only if it matters to the work.

## Working on a big tree

- Change the few entries that need it. Do not write the whole file out again; that is how people get lost.
- Never drop somebody because they do not fit. If a link was wrong, move them to `leads` and say so.
- Keep ids the same from one session to the next.
- Check that the number of people after a rebuild is what you expect. If it fell and nobody was merged, stop and look.
- Over about 200 people, work with one branch at a time and look people up instead of reading everything.

## Joining two trees

1. Open the second file to another name: `open cousin.ged --out cousin.json`.
2. List the people who seem to be in both, with what agrees and what clashes. Ask before merging any.
3. Keep both versions of a fact that differs: the better one as the fact, the other in its note.
4. Cousins who married, or one person reached by two lines, are normal. One entry, two links.

## Before the chat gets too long

Long chats forget their beginning and cost more. After a good piece of work, rebuild, hand over the files, and suggest a new chat with `family-tree.html` attached.

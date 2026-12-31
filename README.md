# Family Tree Skill: build your family tree with Claude, Codex or ChatGPT

**Tell your AI assistant what you know about your family, and it helps you build a real family tree: it asks a few questions, finds records with you, and marks every link as proven, likely or family story.**

![The Bennetts, a made-up family, on the page the skill makes. Lines show which parent links are proven, likely or family story.](docs/tree.png)

*The Bennetts are invented, and so are their records. Their portraits were made with AI. This is the real page the skill made for them: [open the example files](examples/bennett).*

You end up with two files that are yours:

- **A private page** (`family-tree.html`) that opens in any browser, works without the internet, and holds everything needed to carry on later.
- **A GEDCOM file** (`family-tree.ged`) that opens in most family tree programs.

It is free and open source. No account, no key, nothing to pay us. Made by [Family Trees](https://familytreesapp.com).

## Try it now, with nothing installed

Paste this into Claude, ChatGPT or any other AI chat:

```text
Help me start my family tree, like a careful and friendly family historian.

First ask me, in one short message, up to five things: my name and roughly when and where I was born; my parents' and grandparents' names, with birth surnames; any dates and places; whether anyone moved country or changed their name; and who I most want to know about. "I don't know" is a fine answer.

As soon as I answer, show me my first tree, before any searching. Rules:
- Never invent a name, date, place or parent. Use only what I tell you or a record you or I have actually opened and read. Search results and your own memory only tell us where to look.
- Label every fact and every parent link: PROVEN (a record we read says so, and it is clearly the same person), LIKELY (say why in one sentence), or FAMILY STORY (told or copied, not checked). Everything starts as a family story.
- The same name is not enough. Two other details must agree and none may clash. If two people could fit, add neither and tell me.
- Do not search for living people. Put them in the tree with only what I tell you, marked as living.
- Never get round a login, a paywall or a block, and never ask for my password. If you can't open a site, give me the link and exactly what to type, and I'll send you what I find.
- Show me what you find and ask before adding it. If you find nothing, say so.

Go back one generation at a time, starting with the nearest person whose parents we don't know. Speak plainly.

When I stop, or after each good find, give me: the tree with its labels and sources, what we searched and did not find, the three best next steps, and the whole tree as a GEDCOM 5.5.1 file (if you can't make files, put it in a code block so I can save it as family-tree.ged). Tell me to bring these to our next chat, because you won't remember this one.
```

The full skill does more: it draws the page above, checks the tree for mistakes, and knows which record sites to use for each country and what their rules are.

## Install the skill

### Claude, on the web or the desktop app

Skills work on free and paid plans. Turn on **Settings → Capabilities → Code execution and file creation** first.

1. Open **Customize → Plugins**, then **Add → Add marketplace**.
2. Type `williamhsu/family-tree-skill` and add **Family Tree Skill**.

Or upload it as a file: download `family-tree.zip` from the [latest release](https://github.com/williamhsu/family-tree-skill/releases/latest), then **Customize → Skills → + → Create skill → Upload a skill**.

Menus move about. If yours look different, see [Claude's own instructions](https://support.claude.com/en/articles/12512180-using-skills-in-claude).

### Claude Code

```text
/plugin marketplace add williamhsu/family-tree-skill
/plugin install family-tree-skill@family-tree-skill
```

### Codex, and the ChatGPT desktop app

```text
codex plugin marketplace add williamhsu/family-tree-skill
codex plugin add family-tree-skill@family-tree-skill
```

Or add it from the Plugins page after the first line. Without plugins, copy the folder `skills/family-tree` into `~/.agents/skills/`.

### ChatGPT on the web

Uploading a skill works on Business, Enterprise, Healthcare and Edu plans: **Plugins → Skills → Add → Upload from your computer**, with `family-tree.zip`. On Free, Go, Plus or Pro, paste the text above, or use the desktop app.

### Other agents that read skills

```text
npx skills add williamhsu/family-tree-skill
```

## Three things to say

> Help me start my family tree. I know my parents and two of my grandparents.

> Here is a photo of my great-grandmother's marriage certificate, in German. What does it say, and what does it add to our tree?

> 這是我阿公的戶籍謄本，請幫我整理成家譜。
> *(This is my grandfather's household register. Please help me turn it into a family tree.)*

In a later chat, attach `family-tree.html` and say: **continue my family tree.**

## 中文版 / Chinese families

The plugin has a second skill, **chinese-family-tree** (中文族譜與尋根), written in Traditional Chinese. It answers in Simplified Chinese, Traditional Chinese or English, whichever you write in, and makes the same private page and GEDCOM file. It goes further than the main skill on:

- 籍貫, generation poems (字輩) and hall names (堂號), and how a home county leads to the right clan book.
- Families who came to Taiwan around 1949 (外省家庭): household records since 1946, Academia Historica, the National Archives, Academia Sinica's economic files, gazettes, obituaries, graves and home-town associations.
- Mainland records: clan-book catalogues, FamilySearch clan books, local gazetteers (地方志), archives and old newspapers.
- How far to trust a clan book, and letters (drafts only) to archives, libraries and clan associations.

**Install:** the plugin installs both skills. To upload to the Claude app, use `chinese-family-tree.zip` from the [latest release](https://github.com/williamhsu/family-tree-skill/releases/latest), the same way as above. It holds its own copy of the scripts, so it works on its own. If you copy skill folders by hand (Codex without plugins, other agents), copy `skills/family-tree` and `skills/chinese-family-tree` side by side: the Chinese skill uses the other one's scripts and guides.

**三句可以說的話：**

> 我爺爺 1949 年從浙江來台灣，訃聞上寫籍貫是寧波鄞縣。請幫我開始整理家譜。

> 这是我曾祖父那一支的族谱照片，请帮我看看这本族谱可信到第几代。

> 我想寫信給老家的縣檔案館，問一本族譜的影本。請幫我擬一封信。

## What makes it different

- **It cannot call something proven without a record.** The script that makes your files stops if a "proven" link has no record that somebody read.
- **It keeps what it is not sure of.** Possible matches go on a list of leads, outside the tree, with what would settle them. Searches that found nothing are written down too.
- **It respects record sites.** Many genealogy sites do not allow AI tools. The guides say which ones the assistant may open and which you should search yourself, and it tells you exactly what to type.
- **It looks after living relatives.** It does not search for them, and it can make a copy to share with their details left out.
- **It helps East Asian families too.** Chinese clan genealogies (族譜, 家譜), Taiwan and Japanese household registers, Korean jokbo (족보), old calendars and the many spellings of one surname. The page comes in English, Traditional and Simplified Chinese, Japanese, Korean and Spanish; for any other language, ask.

## What it can't do

- **It can still be wrong.** AI misreads old handwriting and mixes up people with the same name. Check the names and dates against the picture before you tell the family.
- **It won't reach 19 generations by dinner time.** Expect a few generations quickly, then slow, real work.
- **It can't open everything.** FamilySearch, Ancestry and many archives need you to search. Some records exist only on paper.
- **No DNA.** It works with papers and memories only. Some AI apps also stop when DNA tests come up.
- **It uses up your plan.** Long searches count towards your Claude or ChatGPT limits. The skill works on one question at a time to keep this down.
- **Record sites change.** The guides were checked on 30 December 2026. Some sites refused our check, and the guides say which.

## Privacy

- The skill has no server. We never see your family, and it sends us nothing.
- Its scripts never go online. The page it makes loads nothing from the internet.
- What you type or attach does go to the company behind your AI app, under its privacy settings. Leave out ID numbers, and ask before adding details about living relatives.
- `family-tree.html` and `family-tree.ged` name everyone, so keep them private. Ask for "a copy I can share" before you send one. It leaves out living people's names, dates and photos, and lists any stories you should read first.

## Opening the GEDCOM file elsewhere

Ancestry, MyHeritage, MacFamilyTree and most other family tree programs read `.ged` files. So does [Family Trees](https://familytreesapp.com), our own app for putting a tree together with relatives, which is free for up to 100 people. You don't need it to use this skill.

## Help make it better

Found a site that moved, or a guide that is wrong for your family's country? [Open an issue](https://github.com/williamhsu/family-tree-skill/issues). Please don't post real details about living people.

The scripts need only Python 3.8 or later:

```text
python3 -m unittest discover -s tests     run the tests
python3 tools/build_zip.py                make dist/family-tree.zip and dist/chinese-family-tree.zip
```

[Changes](CHANGELOG.md) · [MIT licence](LICENSE)

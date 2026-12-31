# How sure are we?

## The three labels

| Label | Needs | Example of the reason to write |
|---|---|---|
| `proven` | A record that was read (`read_on` filled in), clearly about this person. Or two separate published sources or indexes that were read and do not copy each other. | "Birth certificate names both parents." |
| `likely` | Evidence that points one way, with the gap said aloud. | "Same street and age in 1930; the marriage has not been found." |
| `family story` | Someone said so, or another tree says so. | "Told by Aunt Rose, 2026." |

Label the fact and the parent link separately. A man's birth can be proven while his parents are only likely. The build stops if something is marked proven with no record that was read; fix the label, never the source.

A certificate the person types out or reads to you counts as read, with `"read_by": "person"`. Say in your reply that you are going by their reading, and ask for a photo if much depends on one word. A birth year worked out from an age is `likely`, never `proven`.

An index line, a transcript or an AI reading of a page is a pointer. Try to see the page itself. If you cannot, use source kind `index`.

Someone wants an exact date for everybody? Many people never had one written down, or it is lost. "February 1818, day not recorded" is a full answer. Never fill the gap to please a form or a teacher.

If one parent is more certain than the other, give the link the weaker label and say in `why` which parent is which.

## Is it the same person?

Write two short lists before deciding: what agrees and what clashes. Look at name (all spellings), age, birthplace, parents, wife or husband, children in order, work, address, religion, neighbours and witnesses.

- Two agreements beyond the name, and no clash: good enough to propose.
- A common name in a big place: ask for three, and look for the other people of that name and rule them out one by one.
- A clash that cannot be explained (he died in 1902 but signed in 1910): it is another person. Say so.
- Nothing but a name and a rough year: it is a lead. Put it in `leads` with what would settle it.

Witnesses, neighbours and lodgers with the right surname are clues to look up, not relatives.

The same care goes for news from the family. "Uncle Len died in 1990" when the tree has a Len who may or may not be that uncle, or "cousin Barry" when the tree makes Barry a half-uncle: ask which it is, and keep it in `leads` until they say.

The most common ways AI goes wrong here:

1. Joining two people who share a name in one village.
2. Filling in the usual thing (a wife's surname, a father's name) because the page was hard to read.
3. Taking another tree as proof because three trees say the same. They usually copied each other.
4. Finding a record that fits a story and no longer looking for one that does not.
5. Giving a reference, page number or link from memory. If you did not open it, do not write it.

## "Just put it in"

People often ask for a claim from an online tree or a book to be added: "It says Walter's father was Lord So-and-so."

- Nothing but the claim: do not add the father. Put the claim in `leads`, with what would settle it, and in Walter's `story` in the family's words if they want to keep it on the page.
- Relatives told you the father's name: add him as `family story`. That is what the label is for.
- They insist after you have explained: it is their tree. Add him as `family story`, with a note saying where it came from and what is missing. Never raise the label.

A relative with no known link ("there was a Great-aunt Queenie, no idea whose sister") stays out of the tree. Write it in `leads` and ask who might know.

## When records disagree

Do not average, and do not quietly pick one. For each source ask:

- **Who said it, and were they there?** A mother at a birth registration knows. A neighbour giving a death certificate the parents' names may not.
- **How long after?** Something written that week beats something written fifty years later.
- **Any reason to bend it?** Ages for marriage, army, school, work and pensions often were.
- **Original or copy?** Prefer the image to the transcript, and the transcript to the index.

One paper can be strong on one thing and weak on another. A death certificate proves the day and place of death. The age, birthplace and parents on it come from whoever reported the death, so they are `likely`.

Then keep the best-supported one as the fact, and write the other in its note: "The 1911 census says 1888; the baptism in 1886 is closer to the event." If neither is better, use a range, label it `likely`, and add what would settle it under `next`.

Small differences are normal: ages a year or two out, spelling, a birthday that is really a baptism day. Do not make two people out of one because of them.

## Stories to test, not repeat

Descent from a king or a famous family, a surname changed by an official at the port, three brothers who sailed together, a lost fortune, an ancestor from a particular nation or tribe. Each may be true. Test it from the known end, one parent at a time, and stop where the evidence stops. Never bridge a gap to reach someone famous.

## Finding nothing

Record it in `searched`: the date, the site, the words tried and the result. Before saying "there is no record", check that the place and years are covered, that the site is not showing only part of the collection, and that you tried other spellings and neighbouring places. Then say "not found in this collection", not "does not exist".

## Writing down a source

Enough for a stranger to find it again: what it is, whose names are on it, the date, the place, who keeps it, the page or image number, the link and the day it was read. Put the exact words that matter in `says`, in the original language, with a translation beside them.

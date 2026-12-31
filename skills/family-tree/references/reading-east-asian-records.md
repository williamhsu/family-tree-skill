# Reading Chinese, Taiwanese, Korean and Japanese records

Contents: [First](#first) · [Chinese clan genealogy](#chinese-clan-genealogy) · [Dates and ages](#dates-and-ages) · [Paper names](#paper-names-united-states-1882-to-1943) · [Taiwan household register](#taiwan-household-register-japanese-period) · [Korean clan book](#korean-clan-book) · [One surname, many spellings](#one-surname-many-spellings) · [Characters](#characters)

## First

- Copy the characters exactly as written, column by column, right to left, before you explain anything. Mark doubtful ones 〔陳?〕. If you cannot read one, describe its parts and say so. Never put in the character that "should" be there.
- Keep the name in characters as the main name. Put spellings, childhood, courtesy and Japanese-period names in `other_names`. One man may look like four people.
- Keep the original date in `as_written`.
- Answer in the language the person writes in.

## Chinese clan genealogy

There is no fixed layout. Expect prefaces, clan rules, where the surname came from, charts of generations, short lives, graves, halls. An old preface is often reprinted in a new edition, so its date does not date the book.

**Is it their clan?** The same surname is not enough. Match the village, then the hall name or generation poem, then at least one known person with parents, wife or dates. Work backwards from that person, one generation at a time.

**Charts.** Many have five rows, one generation to a row, then go on overleaf (歐陽式). Others hang down in lines (蘇式) or are only text (牒記式).

| Word | Meaning | Word | Meaning |
|---|---|---|---|
| 世, 代 | generation | 生 | born |
| 始祖 | first ancestor | 卒, 歿 | died |
| 娶, 配 | married | 葬 | buried at |
| 氏 | after a wife's birth surname | 遷 | moved to |
| 子, 女 | son, daughter | 公 | respectful title, not a name |
| 長, 次, 三 | first, second, third | 諱 | formal name, used after death |
| 字 | courtesy name | 號 | literary name |

- **Generation poem** (字輩). A line of characters; each generation takes the next one in its names. With the poem 文章華國, a man called 林章明 is in the second generation of it, and his sons would be 林華-something. It suggests kinship and does not prove it. Many people used another name every day, and the poem name is only in the book.
- **Hall name** (堂號), such as 潁川 for 陳, 隴西 for 李, 西河 for 林, 太原 for 王, 江夏 for 黃. A clue only: whole surnames share one, and it names an ancient district, not where the ancestor lived.
- **Wives** usually appear as a surname with 氏: 娶陳氏 means he married a woman born Chen. Write "Chen, given name unknown". Do not make up a name.
- **Daughters** are often left out or only counted. Say that the book leaves them out, not that there were none.
- **Adoption inside the clan** was common. A man with no son took a nephew (過繼, 過房, 承嗣), and the boy may be listed twice. 螟蛉子 and 養子 are often from another surname. Enter both families: the birth parents as `birth`, the others as `adopted`.

**How far back to believe it.** Compilers often joined the clan to an emperor, a sage or a general.

| Part of the book | Label |
|---|---|
| People with a grave, register or paper from their own time | `proven`, by that record |
| The first settler of the village and those after him, if editions agree | `likely` |
| Everyone before the first settler | `family story`; say "the genealogy says" |

A clan book on its own is source kind `published`. Do not type in hundreds of legendary generations. Offer the line back to the first settler, and note the rest in one sentence.

## Dates and ages

Add the number to the reign year. 光緒十年 is 10 + 1874 = 1884.

| Reign | Add | Reign | Add | Reign | Add |
|---|---|---|---|---|---|
| 康熙 | 1661 | 道光 | 1820 | 宣統 | 1908 |
| 雍正 | 1722 | 咸豐 | 1850 | 民國 | 1911 |
| 乾隆 | 1735 | 同治 | 1861 | 明治 | 1867 |
| 嘉慶 | 1795 | 光緒 | 1874 | 大正 | 1911 |
| | | | | 昭和 | 1925 |

- 大正 and 民國 count the same. 1912 is both 明治45 and 大正元年; 1926 is both 大正15 and 昭和元年.
- Lunar dates run some weeks behind. The 11th or 12th month may already be the next Western year. Use a converter for a full date: https://sinocal.sinica.edu.tw/ (AD 1 to 2100) or https://www.hko.gov.hk/en/gts/time/conversion.htm (1901 on). Otherwise give only the year.
- Two-character years such as 甲子 come round every 60 years. Use the generation to choose, and say it is a choice.
- By the old count (虛歲) a baby is one at birth and a year older each New Year, so the age is one or two more than in the West. Do not work out a birth year from an age at death alone; if you must, write "about".

## Paper names, United States 1882 to 1943

US law shut out most Chinese workers but let in children of citizens. After the 1906 San Francisco fire destroyed birth records, some people came as the son or daughter of someone else, under that family's name.

- The surname, parents, brothers and village in the papers may belong to the paper family.
- Keep two lists, the paper family and the true one, and never join them. In the tree, use the true name, with the paper name under `other_names` and the reason in `notes`.
- The grave is often the best clue. If the papers say Wong and the stone says 陳, the family was probably Chan.
- Ask older relatives what name was used at home and at weddings.
- Do not suggest that someone was a paper son just because many were. Some families still find it painful or fear trouble. Ask before writing it down, keep it out of a shared copy unless they agree, and give no legal advice.

## Taiwan household register, Japanese period

Which book: 本籍 is the permanent register, by head of household. 寄留 is temporary residence. 除戶 is closed entries. A person may be in two. Relationships (續柄) are to the head of the house, so they change when the head changes. 長男 means the head's eldest son; it does not say who the mother is. Read the father and mother columns (父, 母) for that. Copies usually go back to 1906. For earlier people use the birth dates and parents named in the oldest register, then graves, ancestor tablets, deeds and clan books.

| Word | Meaning | Word | Meaning |
|---|---|---|---|
| 戶主 | head of household | 養子, 養女 | adopted son, daughter |
| 前戶主 | head before | 過房子 | adopted within the clan |
| 妻, 妾 | wife, second partner by custom | 螟蛉子 | adopted from another surname |
| 庶子 | child of a second partner | 媳婦仔 | girl taken in to marry a son later |
| 私生子 | child of unmarried parents | 招婿, 招夫 | husband who joined her household |
| 連子 | child from her earlier marriage | 同居人 | in the house, not close kin |
| 戶主相續 | new head takes over | 分家, 分戶 | branch sets up its own house |
| 養子緣組, 養子離緣 | adoption made, ended | 寄留 | living elsewhere for a time |
| 除戶 | removed from this register | 絕戶 | house ended with no heir |

- **Wives** are written surname, 氏, given name: 陳氏桂. It is normally her birth surname, sometimes with her husband's surname put in front. If husband and wife seem to share a surname, look at her parents before you decide.
- **A husband who joined his wife's family** (招贅, 入贅): look for 招婿 or 招夫 in the relationship column and for his own parents' surname in 父 and 母. The reason column (事由) gives the date. Their children may carry either surname, so ask which line the family book follows.
- **Follow the girls.** A 媳婦仔 may later be a wife in the same house, or become 養女 and marry out. The parents' column names her birth parents: look for that house next.
- 明治四十年 is 1907. 昭和十五年 is 1940. Birth dates before 1895 were given from memory and may be a year or two out.
- **Colonial codes.** Under 種族 the police wrote 福 for a family from Fujian, 廣 for Guangdong (often, not always, Hakka), and 熟 or 平, 生 or 高 for Indigenous people. It followed the father, so it can hide an Indigenous or Hakka mother. Explain the code; do not use the word for the person. It is a lead, not an identity and not a legal status.
- Notes on opium, bound feet and disability are private. Say they are there and ask before going on.
- Wartime Japanese-style names were mostly changed back from 1946.

## Korean clan book

- **Clan seat first** (본관). 김해 김씨 and 경주 김씨 are different clans. Then the branch (파). 대동보 covers the whole clan; 파보 one branch.
- Pages are cut into rows, one generation to a row.

| Word | Meaning | Word | Meaning |
|---|---|---|---|
| 시조 | founder | 계자 (系子, 繼子) | adopted heir |
| 세, 대 | generation; clans count differently | 출계 (出系) | left to be another branch's heir |
| 배 (配), 실 (室) | wife; in some clans 실 means living | 무후 (无后) | no descendants |
| 항렬자, 돌림자 | generation character | 서 (庶) | child of a second partner |

- Generation characters often hide metal, water, wood, fire and earth in turn (鎭, 泳, 植), and move between the first and second syllable. The list may be at the front.
- Wives have no given name but have their own clan seat, surname and father. That is enough to look in her clan's book.
- **Daughters are often under their husband's name.** Do not read a son-in-law as a son.
- Entries were sometimes bought or made up from the late Joseon period, and newer editions added people once left out. The weak spot is the place where the family's branch joins the main line. Test the last 100 to 150 years against household registers and graves. Say which generations have other proof. Never tell someone their book is fake.

## One surname, many spellings

The spelling hints at the region. It does not decide the character.

| | Mandarin | Cantonese | Hokkien, Teochew | Hakka | Vietnamese | Korean |
|---|---|---|---|---|---|---|
| 陳 | Chen, Ch'en | Chan, Chin | Tan | Chin | Trần | Jin |
| 林 | Lin | Lam | Lim | Lim | Lâm | Im, Lim |
| 黃 | Huang | Wong | Ng, Ooi, Oei, Wee, Uy | Wong, Vong, Bong | Hoàng, Huỳnh | Hwang |
| 張 | Zhang, Chang | Cheung, Cheong | Teo, Tiong | Chong, Cheong | Trương | Jang, Chang |
| 李 | Li | Lee, Lei | Lee, Dy | | Lý | Lee, Yi, Rhee |
| 王 | Wang | Wong | Ong | Wong | Vương | Wang |
| 吳 | Wu | Ng | Go, Goh, Gouw | Ng | Ngô | Oh |
| 劉 | Liu | Lau | Lau | Liew | Lưu | Yoo, Ryu |
| 蔡 | Cai, Ts'ai, Tsai | Choi, Tsoi, Toy | Chua, Chuah | Chai | Thái, Sái | Chae |
| 楊 | Yang | Yeung, Young | Yeo, Yeoh | Yong, Jong | Dương | Yang |
| 許 | Xu, Hsu | Hui, Hoi | Kho, Khaw, Ko | Koo | Hứa | Heo |
| 鄭 | Zheng, Cheng | Cheng | Tay, Teh, Ty | | Trịnh | Jeong, Chung |

**Traps:** Wong is 黃 or 王. Ng is 吳 or 黃. Chang is 張, sometimes 鄭, or Korean 장. Wu is 吳 or 胡 and others. "Ah" is not a name but a friendly prefix, and "Shee" is 氏.

## Characters

- Search every form: traditional and simplified (陳, 陈), variants (吳, 吴, 呉) and Japanese forms (澤, 沢).
- One simplified form can hide two surnames: 余 may be 余 or 餘; 钟 may be written for 鍾; 肖 is often 蕭.
- Some characters were changed on purpose, to avoid an emperor's or an elder's name.
- For odd ones on a stone: https://dict.variants.moe.edu.tw/ [person].

**Cantonese gravestones** often have three columns: the name in the middle above 公之墓, the home place at the side. The character before 邑 is short for the county: 寧 Taishan, 開 Kaiping, 恩 Enping, 會 Xinhui, 香 Zhongshan, 番 Panyu, 順 Shunde, 東 Dongguan. 村 is village.

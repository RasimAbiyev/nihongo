# nihongo

Free, offline Japanese course in your terminal. No account, no paywall, no ads.
Made for learners who cannot afford paid courses.

- Hiragana and katakana drills (104 cards per script, plus katakana loanword forms)
- 240 kanji (school grades 1-2) with meanings and readings
- ~3000 frequent words with spaced repetition
- Grammar lessons: です, particles, verbs, adjectives, numbers, time, て-form, comparisons and more (`nihongo lessons`)

## Quick start

Needs Python 3.9+ and git.

```
pip install git+https://github.com/RasimAbiyev/nihongo.git
nihongo lessons
nihongo lesson 01-writing-system
nihongo drill hiragana
```

Example session:

```
$ nihongo drill hiragana -n 3
Type :q to quit, :skip to skip.

か romaji?  > ka
correct
き romaji?  > k
wrong  answer: ki
```

Windows: if Japanese text looks broken, use Windows Terminal or run `chcp 65001` first.

## Commands
- `nihongo kana hiragana|katakana [--group basic|dakuten|combo]` show tables
- `nihongo drill hiragana|katakana|kanji|vocab [-n 10] [--group ...]` spaced-repetition practice (progress in `~/.nihongo/`)
- `nihongo drill verbs --form te|nai|ta|masu` conjugation practice (you type the form of a dictionary-form verb)
- `nihongo kanji [字]` list kanji or show one
- `nihongo lessons` / `nihongo lesson 01-writing-system` read lessons
- `nihongo progress`

## Status
Early version: all kana, 240 kanji, ~3000 frequent words, grammar lessons (see `nihongo lessons`). Much more is needed (see `nihongo roadmap`).

## Import more kanji
`python -m nihongo.kanjidic --max-grade 2` downloads KANJIDIC2 and writes `nihongo/data/kanji_extra.yaml` (school grades 1-2 = 240 kanji; use 6 for 1026). See `nihongo/data/NOTICE.md` for the license.

## Import more vocabulary
`python -m nihongo.jmdict --bands 6` downloads JMdict and writes `nihongo/data/vocab_extra.yaml` (frequency bands nf01-nf06, about 3000 words; each band is about 500 words).

## Contributing
Add kanji to `nihongo/data/kanji.yaml` or lessons to `nihongo/data/lessons/`. Native-speaker review of every Japanese sentence is very welcome. Run `python -m pytest`.

## Data for scaling up (free licenses)
KANJIDIC2, JMdict (CC BY-SA 4.0), KanjiVG for stroke order (CC BY-SA 3.0), Tatoeba sentences (CC BY 2.0 FR). Check each license and give attribution before importing. There is no official JLPT list since 2010, so levels are community approximations.

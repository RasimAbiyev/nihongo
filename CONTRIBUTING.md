# Contributing to nihongo

Anyone can help: write a lesson, fix a mistake, translate, or improve the tool.

## Golden rule
Wrong Japanese teaches wrong Japanese. Check every sentence, reading and translation twice.
Native-speaker or JLPT N2+ review is very welcome on every PR.

## Write a lesson (easiest way to help)
1. Copy an existing file in `nihongo/data/lessons/` and name it `NN-topic.md` (next free number).
2. First line is the title (`# Lesson N: ...`). Then short explanation, a table or pattern, 3+ examples.
3. Every Japanese example needs kana (and romaji for beginners) plus an English meaning.
4. Run `python -m pytest` and `python -m nihongo lesson NN-topic`.

## Data
- Curated kanji and words: `nihongo/data/kanji.yaml`.
- `kanji_extra.yaml` and `vocab_extra.yaml` are generated: do not edit by hand. Change the importers
  (`nihongo/kanjidic.py`, `nihongo/jmdict.py`) instead, then regenerate.
- Imported data is CC BY-SA 4.0 (see `nihongo/data/NOTICE.md`). Keep attribution.

## Code
Keep dependencies minimal (rich, pyyaml). Code, comments and printed output in English.
Add a test for every bug fix.

## Setup
```
pip install -e . pytest
python -m nihongo.kanjidic --max-grade 2
python -m nihongo.jmdict --bands 6
python -m pytest
```

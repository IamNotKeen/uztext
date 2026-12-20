# uztext

**Uzbek phone numbers and Latin/Cyrillic text, done right.** Zero dependencies, typed, with a command line tool.

[![CI](https://github.com/IamNotKeen/uztext/actions/workflows/ci.yml/badge.svg)](https://github.com/IamNotKeen/uztext/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/uztext?color=15171A)](https://pypi.org/project/uztext/)
![Python](https://img.shields.io/badge/python-3.10%2B-15171A)
![License](https://img.shields.io/badge/license-MIT-15171A)

<img src="docs/examples.svg" alt="uztext examples" width="100%">

Uzbek is written in two scripts, and people type phone numbers in a dozen ways. Every bot, CRM and shop in Uzbekistan ends up writing the same fragile regexes. This is the tested version.

## Install

```bash
pip install uztext
```

## Phone numbers

```python
from uztext import normalize, parse, format_phone, find_phones

normalize("8 (90) 123-45-67")        # '+998901234567'
normalize("+7 900 123 45 67")        # None: not an Uzbek number

p = parse("93 765 43 21")
p.operator, p.mobile                 # ('Ucell', True)
str(p)                               # '+998 93 765 43 21'
format_phone("901234567", local=True)  # '90 123 45 67'

find_phones("Call +998 90 123-45-67 or 93 765 43 21")
# ['+998901234567', '+998937654321']
```

Operators: Beeline, Ucell, Mobiuz, Uzmobile, Perfectum, Humans, plus city codes for landlines. Numbers can be ported between GSM operators since 2023, so `operator` is the operator that issued the number.

## Latin and Cyrillic

```python
from uztext import to_latin, to_cyrillic, fix_apostrophes, detect

to_latin("Ўзбекистон Республикаси")   # 'Oʻzbekiston Respublikasi'
to_cyrillic("O'zbekiston")             # 'Ўзбекистон'
fix_apostrophes("o'zbek ma`no")        # 'oʻzbek maʼno'
detect("Toshkent шаҳри")               # 'mixed'
```

The rules most converters get wrong:

| Rule | Example |
|---|---|
| `е` is `ye` at the start of a word and after a vowel | `Европа` → `Yevropa`, `поезд` → `poyezd` |
| `ц` is `s` at the start and after a consonant, `ts` after a vowel | `цирк` → `sirk`, `милиция` → `militsiya` |
| `сҳ` keeps a separator so it is not read as `sh` | `Исҳоқ` ↔ `Isʼhoq` |
| `yoʻ` is `йў`, not `ёʻ` | `yoʻl` → `йўл` |
| `e` at the start of a word is `э` | `ekran` → `экран` |
| every typed apostrophe becomes the correct letter | `o'`, `o‘`, `` o` `` → `oʻ`; `ma'no` → `maʼno` |
| case is kept for digraphs | `Шаҳар` → `Shahar`, `ШАҲАР` → `SHAHAR` |

## Command line

```bash
uztext latin "Тошкент шаҳри"           # Toshkent shahri
cat post.txt | uztext cyrillic > post-cyr.txt
uztext phone "93 765 43 21"            # +998 93 765 43 21  Ucell
```

## Development

```bash
pip install -e ".[dev]"
pytest -q && ruff check .
```

## License

MIT. Made by [kobzi](https://kobzi.dev/en/), Telegram bots and Mini Apps from Tashkent.

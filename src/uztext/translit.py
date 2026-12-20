"""Uzbek Latin <-> Cyrillic, following the rules of the official 1995 Latin alphabet.

The tricky parts handled here:

* ``е`` is ``ye`` at the start of a word and after a vowel (``Европа`` -> ``Yevropa``, ``поезд`` -> ``poyezd``);
* ``ц`` is ``s`` at the start of a word and after a consonant, ``ts`` after a vowel;
* ``сҳ`` is written ``sʼh`` so it does not read as ``sh`` (``Исҳоқ`` -> ``Isʼhoq``);
* ``yoʻ`` is ``йў``, not ``ёʻ`` (``yoʻl`` -> ``йўл``);
* ``e`` at the start of a word is ``э`` (``ekran`` -> ``экран``);
* every apostrophe people type (``'`` ``‘`` ``’`` `````) is normalized to ``ʻ`` after o and g and to ``ʼ`` elsewhere;
* case is kept: ``Sh``, ``SH``, ``sh``.
"""
from __future__ import annotations

import re

OKINA = "\u02bb"  # ʻ  in oʻ, gʻ
TUTUQ = "\u02bc"  # ʼ  the glottal stop (Cyrillic ъ)
_APOS = "'‘’`ʻʼ"

_C_VOWELS = set("аеёиоуўэюяыАЕЁИОУЎЭЮЯЫ")
_L_VOWELS = set("aeiouAEIOU")

_C2L = {
    "а": "a", "б": "b", "в": "v", "г": "g", "ғ": "g" + OKINA, "д": "d", "ё": "yo", "ж": "j", "з": "z",
    "и": "i", "й": "y", "к": "k", "қ": "q", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ў": "o" + OKINA, "ф": "f", "х": "x", "ҳ": "h", "ч": "ch", "ш": "sh",
    "щ": "sh", "ъ": TUTUQ, "ь": "", "ы": "i", "э": "e", "ю": "yu", "я": "ya",
}

# longest first
_L2C = [
    ("s" + TUTUQ + "h", "сҳ"), ("o" + OKINA, "ў"), ("g" + OKINA, "ғ"), ("sh", "ш"), ("ch", "ч"),
    ("yu", "ю"), ("ya", "я"), ("ye", "е"), ("yo", "ё"),
    ("a", "а"), ("b", "б"), ("d", "д"), ("e", "е"), ("f", "ф"), ("g", "г"), ("h", "ҳ"), ("i", "и"),
    ("j", "ж"), ("k", "к"), ("l", "л"), ("m", "м"), ("n", "н"), ("o", "о"), ("p", "п"), ("q", "қ"),
    ("r", "р"), ("s", "с"), ("t", "т"), ("u", "у"), ("v", "в"), ("x", "х"), ("y", "й"), ("z", "з"),
    ("c", "с"), ("w", "в"), (TUTUQ, "ъ"),
]

_CYR = re.compile(r"[А-Яа-яЁёҒғҚқЎўҲҳ]")
_LAT = re.compile(r"[A-Za-z]")


def fix_apostrophes(text: str) -> str:
    """``o'zbek`` -> ``oʻzbek``, ``ma'no`` -> ``maʼno``: one correct character for every apostrophe."""
    out = []
    for i, ch in enumerate(text):
        inside = 0 < i < len(text) - 1 and text[i - 1].isalpha() and text[i + 1].isalpha()
        if ch in _APOS and inside:
            out.append(OKINA if text[i - 1] in "oOgG" else TUTUQ)
        else:
            out.append(ch)
    return "".join(out)


def _case(src: str, dst: str, word_upper: bool) -> str:
    if not dst or not src[0].isupper():
        return dst
    if word_upper:
        return dst.upper()
    return dst[0].upper() + dst[1:]


def _word_upper(text: str, i: int) -> bool:
    """Is the word around position ``i`` written in capitals (and longer than one letter)?"""
    a = i
    while a > 0 and (text[a - 1].isalpha() or text[a - 1] in _APOS):
        a -= 1
    b = i
    while b < len(text) and (text[b].isalpha() or text[b] in _APOS):
        b += 1
    letters = [c for c in text[a:b] if c.isalpha()]
    return len(letters) > 1 and all(c.isupper() for c in letters)


def to_latin(text: str) -> str:
    """Uzbek Cyrillic -> Latin. Non-Uzbek characters pass through."""
    out = []
    n = len(text)
    for i, ch in enumerate(text):
        low = ch.lower()
        prev = text[i - 1] if i else ""
        start = not prev.isalpha() and prev not in _APOS
        if low == "е":
            lat = "ye" if start or prev in _C_VOWELS or prev.lower() in "ъь" else "e"
        elif low == "ц":
            lat = "ts" if prev in _C_VOWELS else "s"
        elif low == "с" and i + 1 < n and text[i + 1].lower() == "ҳ":
            lat = "s" + TUTUQ
        elif low in _C2L:
            lat = _C2L[low]
        else:
            out.append(ch)
            continue
        out.append(_case(ch, lat, _word_upper(text, i)) if ch.isupper() else lat)
    return "".join(out)


def to_cyrillic(text: str) -> str:
    """Uzbek Latin -> Cyrillic. Apostrophes are fixed first, so ``o'zbek`` works too."""
    text = fix_apostrophes(text)
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if not (ch.isascii() and ch.isalpha()) and ch != TUTUQ:
            out.append(ch)
            i += 1
            continue
        low = text[i:i + 3].lower()
        for lat, cyr in _L2C:
            if not low.startswith(lat):
                continue
            if lat == "yo" and low[2:3] == OKINA:  # yoʻl -> йўл
                continue
            chunk = text[i:i + len(lat)]
            prev = text[i - 1] if i else ""
            if lat == "e" and (not prev.isalpha() and prev != TUTUQ):
                cyr = "э"
            out.append(_case(chunk, cyr, _word_upper(text, i)) if chunk[0].isupper() else cyr)
            i += len(lat)
            break
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def detect(text: str) -> str:
    """``"latin"``, ``"cyrillic"``, ``"mixed"`` or ``"none"``."""
    c, lat = len(_CYR.findall(text)), len(_LAT.findall(text))
    if not c and not lat:
        return "none"
    if c and lat:
        major = max(c, lat) / (c + lat)
        if major < 0.9:
            return "mixed"
    return "cyrillic" if c > lat else "latin"


def transliterate(text: str, to: str) -> str:
    """``to`` is ``"latin"`` or ``"cyrillic"``."""
    if to == "latin":
        return to_latin(text)
    if to == "cyrillic":
        return to_cyrillic(text)
    raise ValueError("to must be 'latin' or 'cyrillic'")

"""Uzbek phone numbers: +998 XX XXX XX XX.

Prefixes from the operators' own pages and the national numbering plan.
Since 2023 numbers can be ported between GSM operators, so :func:`operator`
tells the operator the number was issued by, not necessarily the current one.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

COUNTRY = "998"

OPERATORS: dict[str, str] = {
    "90": "Beeline", "91": "Beeline", "92": "Beeline", "20": "Beeline (OQ)",
    "93": "Ucell", "94": "Ucell", "50": "Ucell",
    "97": "Mobiuz", "88": "Mobiuz", "87": "Mobiuz",
    "95": "Uzmobile", "99": "Uzmobile", "77": "Uzmobile", "70": "Uzmobile",
    "98": "Perfectum", "80": "Perfectum",
    "33": "Humans",
}

LANDLINE: dict[str, str] = {
    "71": "Tashkent", "78": "Fixed line, any operator", "55": "Uztelecom VoIP",
    "61": "Karakalpakstan", "62": "Khorezm", "65": "Bukhara", "66": "Samarkand", "67": "Syrdarya",
    "69": "Namangan", "72": "Jizzakh", "73": "Fergana", "74": "Andijan", "75": "Kashkadarya",
    "76": "Surkhandarya", "79": "Navoiy",
}

_DIGITS = re.compile(r"\D+")


@dataclass(frozen=True)
class Phone:
    e164: str  # +998901234567
    code: str  # 90
    operator: str | None  # Beeline, or None for a landline
    region: str | None  # Tashkent, for a landline

    @property
    def mobile(self) -> bool:
        return self.operator is not None

    def __str__(self) -> str:
        return format_phone(self.e164)


def normalize(raw: str | int | None) -> str | None:
    """Any way people type a number -> ``+998901234567``, or ``None`` if it is not an Uzbek number.

    >>> normalize("90 123-45-67")
    '+998901234567'
    >>> normalize("8 (90) 123 45 67")
    '+998901234567'
    """
    if raw is None:
        return None
    d = _DIGITS.sub("", str(raw))
    if d.startswith("00998"):
        d = d[2:]
    if len(d) == 10 and d.startswith("8"):  # old trunk prefix: 8 90 123 45 67
        d = d[1:]
    if len(d) == 9:
        d = COUNTRY + d
    if len(d) != 12 or not d.startswith(COUNTRY):
        return None
    code = d[3:5]
    if code not in OPERATORS and code not in LANDLINE:
        return None
    return "+" + d


def parse(raw: str | int | None) -> Phone | None:
    e164 = normalize(raw)
    if e164 is None:
        return None
    code = e164[4:6]
    return Phone(e164, code, OPERATORS.get(code), LANDLINE.get(code))


def operator(raw: str | int | None) -> str | None:
    p = parse(raw)
    return p.operator if p else None


def format_phone(raw: str | int | None, *, local: bool = False) -> str | None:
    """``+998 90 123 45 67`` (or ``90 123 45 67`` with ``local=True``)."""
    e = normalize(raw)
    if e is None:
        return None
    n = e[4:]
    body = f"{n[:2]} {n[2:5]} {n[5:7]} {n[7:]}"
    return body if local else f"+998 {body}"


def find_phones(text: str) -> list[str]:
    """Every Uzbek number in a message, normalized, in order, without duplicates."""
    out: list[str] = []
    for m in re.finditer(r"(?:\+|00)?(?:998)?[\s\-()]*\d{2}[\s\-()]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}", text or ""):
        n = normalize(m.group(0))
        if n and n not in out:
            out.append(n)
    return out

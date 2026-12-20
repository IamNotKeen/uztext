"""Command line: ``uztext latin "Тошкент"``, ``uztext cyrillic "Toshkent"``, ``uztext phone "90 123 45 67"``.

Reads standard input when no text is given, so it works in pipes:
``cat post.txt | uztext latin > post-latin.txt``
"""
from __future__ import annotations

import sys

from .phone import parse
from .translit import to_cyrillic, to_latin


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args or args[0] not in ("latin", "cyrillic", "phone"):
        print("usage: uztext {latin|cyrillic|phone} [text]", file=sys.stderr)
        return 2
    text = " ".join(args[1:]) if len(args) > 1 else sys.stdin.read()
    if args[0] == "latin":
        sys.stdout.write(to_latin(text) + ("\n" if len(args) > 1 else ""))
    elif args[0] == "cyrillic":
        sys.stdout.write(to_cyrillic(text) + ("\n" if len(args) > 1 else ""))
    else:
        p = parse(text)
        if p is None:
            print("not an Uzbek number", file=sys.stderr)
            return 1
        print(f"{p}  {p.operator or p.region}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

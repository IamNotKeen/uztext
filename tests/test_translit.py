import pytest

from uztext import detect, fix_apostrophes, to_cyrillic, to_latin

PAIRS = [
    ("Ўзбекистон", "Oʻzbekiston"),
    ("Тошкент", "Toshkent"),
    ("ғалаба", "gʻalaba"),
    ("Шаҳар", "Shahar"),
    ("ШАҲАР", "SHAHAR"),
    ("Чўл", "Choʻl"),
    ("йўл", "yoʻl"),
    ("Янги йил", "Yangi yil"),
    ("ер", "yer"),
    ("экран", "ekran"),
    ("телефон", "telefon"),
    ("маъно", "maʼno"),
    ("Исҳоқ", "Isʼhoq"),
    ("ёз", "yoz"),
    ("юлдуз", "yulduz"),
    ("қишлоқ", "qishloq"),
    ("Хоразм", "Xorazm"),
]


@pytest.mark.parametrize("cyr,lat", PAIRS)
def test_round_trip(cyr, lat):
    assert to_latin(cyr) == lat
    assert to_cyrillic(lat) == cyr


@pytest.mark.parametrize("cyr,lat", [
    ("Европа", "Yevropa"), ("поезд", "poyezd"), ("цирк", "sirk"), ("станция", "stansiya"),
    ("милиция", "militsiya"), ("ЮНЕСКО", "YUNESKO"), ("Ш", "Sh"), ("щётка", "shyotka"), ("компьютер", "kompyuter"),
])
def test_to_latin_rules(cyr, lat):
    assert to_latin(cyr) == lat


def test_apostrophes():
    assert fix_apostrophes("o'zbek g`alaba ma’no O‘ZBEK") == "oʻzbek gʻalaba maʼno OʻZBEK"
    assert to_cyrillic("O'zbekiston") == "Ўзбекистон"
    assert to_cyrillic("ma'no") == "маъно"
    assert fix_apostrophes("'quoted'") == "'quoted'"  # quotes are not letters' apostrophes


def test_passes_other_text_through():
    assert to_latin("Цена: 150 000 сум!") == "Sena: 150 000 sum!"
    assert to_cyrillic("Toshkent, 2026-yil.") == "Тошкент, 2026-йил."
    assert to_cyrillic("") == "" and to_latin("") == ""


def test_detect():
    assert detect("Тошкент шаҳри") == "cyrillic"
    assert detect("Toshkent shahri") == "latin"
    assert detect("Toshkent шаҳри") == "mixed"
    assert detect("123 !") == "none"

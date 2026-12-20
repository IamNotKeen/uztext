import pytest

from uztext import find_phones, format_phone, normalize, operator, parse


@pytest.mark.parametrize("raw", [
    "+998901234567", "998901234567", "901234567", "90 123 45 67", "+998 (90) 123-45-67",
    "8 90 123 45 67", "00998901234567", 901234567,
])
def test_normalize(raw):
    assert normalize(raw) == "+998901234567"


@pytest.mark.parametrize("raw", ["", None, "12345", "+7 900 123 45 67", "+998 12 345 67 89", "9012345678901"])
def test_rejects(raw):
    assert normalize(raw) is None


def test_operator_and_format():
    assert operator("93 123 45 67") == "Ucell"
    assert operator("+998 88 123 45 67") == "Mobiuz"
    assert operator("99 123 45 67") == "Uzmobile"
    assert operator("33 123 45 67") == "Humans"
    p = parse("71 200 00 00")
    assert p.operator is None and p.region == "Tashkent" and not p.mobile
    assert str(parse("901234567")) == "+998 90 123 45 67"
    assert format_phone("901234567", local=True) == "90 123 45 67"
    assert format_phone("hello") is None


def test_find_phones():
    text = "Звоните: +998 90 123-45-67 или 93 765 43 21, а также 90 123 45 67 ещё раз. Цена 150 000."
    assert find_phones(text) == ["+998901234567", "+998937654321"]

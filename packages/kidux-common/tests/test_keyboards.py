from pathlib import Path

import pytest

from kidux import keyboards

#: A few of xkeyboard-config's keyboards, as its list has them.
RULES = Path(__file__).parent / "evdev.xml"


def test_a_layout_and_a_layout_with_one_of_its_variants_are_known():
    assert keyboards.known("es", RULES)
    assert keyboards.known("ch:fr", RULES)


@pytest.mark.parametrize("keyboard", ["", "zz", "ch:zz", "es:", ":fr", "es; rm -rf /", None, 3])
def test_anything_else_is_not(keyboard):
    assert not keyboards.known(keyboard, RULES)


def test_without_the_list_no_keyboard_is_known(tmp_path):
    assert not keyboards.known("es", tmp_path / "missing.xml")
    assert keyboards.layouts(tmp_path / "missing.xml") == []


def test_the_layouts_come_in_the_list_s_order():
    assert keyboards.layouts(RULES) == ["be", "gb", "us", "fr", "ca", "de", "ch", "es", "latam"]


def test_a_layout_s_keyboards_are_the_plain_one_first_then_its_variants():
    assert keyboards.variants("ch", RULES) == ["ch", "ch:de_nodeadkeys", "ch:fr"]
    assert keyboards.variants("de", RULES) == ["de"]
    assert keyboards.variants("zz", RULES) == []


def test_a_keyboard_is_named_by_xkeyboard_config_s_own_words():
    assert keyboards.description("us", RULES) == "English (US)"
    assert keyboards.description("us:intl", RULES) == "English (US, intl., with dead keys)"
    assert keyboards.description("zz", RULES) == "zz"


def test_a_name_is_translated_by_the_catalogue_given():
    class French:
        def gettext(self, message):
            return {"Spanish": "Espagnol"}.get(message, message)

    assert keyboards.name("es", French(), RULES) == "Espagnol"
    assert keyboards.name("de", French(), RULES) == "German"


def test_names_sort_by_letter_whatever_their_accents_and_case():
    names = ["Ukrainien", "Espagnol", "Éthiopien", "allemand", "Anglais (US)"]
    assert sorted(names, key=keyboards.sort_key) == [
        "allemand", "Anglais (US)", "Espagnol", "Éthiopien", "Ukrainien"]


def test_a_compositor_gets_the_layout_and_the_variant_apart():
    assert keyboards.environment("es") == {"XKB_DEFAULT_LAYOUT": "es"}
    assert keyboards.environment("ch:fr") == {"XKB_DEFAULT_LAYOUT": "ch",
                                              "XKB_DEFAULT_VARIANT": "fr"}

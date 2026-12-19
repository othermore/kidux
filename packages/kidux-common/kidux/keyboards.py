"""The keyboards a computer and a child can be given (D133).

A keyboard is one xkeyboard-config lists: a layout, `us`, or a layout and
one of its variants, `ch:fr`. The list is xkeyboard-config's own,
rules/evdev.xml, and so are the keyboards' names, in its gettext domain:
Kidux's catalogue names none of them.

The computer's keyboard is every session's and the trusted screens', and a
child's own, when he was given one, is his session's. Either reaches the
compositor as XKB_DEFAULT_LAYOUT and XKB_DEFAULT_VARIANT.
"""

import functools
import gettext
import unicodedata
import xml.etree.ElementTree as ElementTree
from pathlib import Path

#: xkeyboard-config's list of layouts and variants.
RULES = Path("/usr/share/X11/xkb/rules/evdev.xml")
#: xkeyboard-config's gettext domain, which names the keyboards.
DOMAIN = "xkeyboard-config"


@functools.cache
def _registry(rules: Path) -> dict[str, tuple[str, tuple[tuple[str, str], ...]]]:
    """Each layout's English name and its variants', in the list's order;
    empty when the list cannot be read."""
    try:
        root = ElementTree.parse(rules).getroot()
    except (OSError, ElementTree.ParseError):
        return {}
    found = {}
    for layout in root.iterfind("./layoutList/layout"):
        name = layout.findtext("./configItem/name", "").strip()
        description = layout.findtext("./configItem/description", "").strip()
        if not name or not description:
            continue
        variants = tuple(
            (variant.findtext("./configItem/name", "").strip(),
             variant.findtext("./configItem/description", "").strip())
            for variant in layout.iterfind("./variantList/variant"))
        found[name] = (description, tuple((code, text) for code, text in variants
                                          if code and text))
    return found


def split(keyboard: str) -> tuple[str, str]:
    """A keyboard's layout and variant; the variant is empty for a layout."""
    layout, _, variant = keyboard.partition(":")
    return layout, variant


def known(keyboard: str, rules: Path = RULES) -> bool:
    """Whether xkeyboard-config lists `keyboard`."""
    if not isinstance(keyboard, str):
        return False
    layout, variant = split(keyboard)
    entry = _registry(rules).get(layout)
    if entry is None:
        return False
    if ":" not in keyboard:
        return True
    return variant in dict(entry[1])


def layouts(rules: Path = RULES) -> list[str]:
    """Every layout, in the list's order."""
    return list(_registry(rules))


def variants(layout: str, rules: Path = RULES) -> list[str]:
    """A layout's keyboards: the layout itself first, then its variants."""
    entry = _registry(rules).get(layout)
    if entry is None:
        return []
    return [layout, *(f"{layout}:{variant}" for variant, _ in entry[1])]


def description(keyboard: str, rules: Path = RULES) -> str:
    """A keyboard's English name, the catalogue's message for it; the
    keyboard itself when the list does not have it."""
    layout, variant = split(keyboard)
    entry = _registry(rules).get(layout)
    if entry is None:
        return keyboard
    if not variant:
        return entry[0]
    return dict(entry[1]).get(variant, keyboard)


def names(language: str) -> gettext.NullTranslations:
    """xkeyboard-config's catalogue for `language`, a locale such as
    fr_FR.UTF-8; English, its own, when it has none."""
    return gettext.translation(DOMAIN, languages=[language or "C"], fallback=True)


def name(keyboard: str, translations: gettext.NullTranslations, rules: Path = RULES) -> str:
    """A keyboard's name in the language of `translations` (names())."""
    return translations.gettext(description(keyboard, rules))


def sort_key(text: str) -> str:
    """The order a list of names takes in any of Kidux's languages: by
    letter, accents and case aside."""
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def environment(keyboard: str) -> dict[str, str]:
    """What a compositor reads a keyboard from."""
    layout, variant = split(keyboard)
    found = {"XKB_DEFAULT_LAYOUT": layout}
    if variant:
        found["XKB_DEFAULT_VARIANT"] = variant
    return found

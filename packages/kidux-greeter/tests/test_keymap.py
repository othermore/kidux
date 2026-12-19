"""Typing on a keyboard the screen does not have yet (keymap.py, D133)."""

from kidux_greeter.keymap import Keymap

#: Keys by their XKB keycodes, as GTK gives them: the evdev code and 8. Each
#: is named by what the US keyboard has in its place.
Q, A, Y, E, ONE = 24, 38, 29, 26, 10
SEMICOLON, APOSTROPHE = 47, 48
SHIFT, ALT_GR, BACKSPACE = 50, 108, 22


def typed(keymap: Keymap, *keys: int, held: tuple[int, ...] = ()) -> list:
    """What each of `keys` types, pressed and let go in turn, while `held`
    are kept down."""
    for key in held:
        keymap.press(key)
    said = []
    for key in keys:
        said.append(keymap.press(key))
        keymap.release(key)
    for key in held:
        keymap.release(key)
    return said


def test_each_key_types_what_the_chosen_keyboard_has_in_its_place():
    french = Keymap("fr", "fr_FR.UTF-8")
    assert french.ready
    assert typed(french, Q, A, ONE) == ["a", "q", "&"]
    assert typed(french, Q, ONE, held=(SHIFT,)) == ["A", "1"]
    assert typed(Keymap("ch:fr"), Y) == ["z"]
    assert typed(Keymap("us"), Q, SEMICOLON) == ["q", ";"]


def test_a_dead_key_waits_for_its_letter_and_alt_gr_gives_the_third_level():
    spanish = Keymap("es", "es_ES.UTF-8")
    assert typed(spanish, APOSTROPHE, A) == ["", "á"]
    assert typed(spanish, SEMICOLON) == ["ñ"]
    assert typed(spanish, E, held=(ALT_GR,)) == ["€"]


def test_the_line_handles_the_keys_that_type_nothing():
    assert typed(Keymap("fr"), BACKSPACE) == [None]
    assert Keymap("fr").press(SHIFT) is None


def test_a_keyboard_xkbcommon_does_not_have_cannot_be_typed_on():
    unknown = Keymap("zz")
    assert not unknown.ready
    assert unknown.press(Q) is None

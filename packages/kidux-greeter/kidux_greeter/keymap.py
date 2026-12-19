"""Typing as a keyboard the screen does not have yet would type (D133).

cage takes its keyboard when it starts, and at no other time, so a keyboard
chosen in the panel reaches the trusted screens only when they start again.
Before it is kept, the line to try it on and the adult password are typed
on it here: each key, by its place on the keyboard, gives what the chosen
keyboard gives there, through libxkbcommon, which the compositors use too,
dead keys and their accents included, as the locale's compose table says.
"""

import ctypes
import ctypes.util

from kidux import keyboards
from kidux.log import get_logger

_log = get_logger("keymap")

_DOWN, _UP = 1, 0
_COMPOSE_ACCEPTED = 1
_COMPOSING, _COMPOSED, _CANCELLED = 1, 2, 3


class _Names(ctypes.Structure):
    _fields_ = [("rules", ctypes.c_char_p), ("model", ctypes.c_char_p),
                ("layout", ctypes.c_char_p), ("variant", ctypes.c_char_p),
                ("options", ctypes.c_char_p)]


def _library():
    try:
        xkb = ctypes.CDLL(ctypes.util.find_library("xkbcommon") or "libxkbcommon.so.0")
    except OSError:
        return None
    pointer, number = ctypes.c_void_p, ctypes.c_uint32
    for name, result, arguments in (
            ("xkb_context_new", pointer, [ctypes.c_int]),
            ("xkb_context_unref", None, [pointer]),
            ("xkb_keymap_new_from_names", pointer, [pointer, ctypes.POINTER(_Names), ctypes.c_int]),
            ("xkb_keymap_unref", None, [pointer]),
            ("xkb_state_new", pointer, [pointer]),
            ("xkb_state_unref", None, [pointer]),
            ("xkb_state_update_key", ctypes.c_int, [pointer, number, ctypes.c_int]),
            ("xkb_state_key_get_one_sym", number, [pointer, number]),
            ("xkb_state_key_get_utf8", ctypes.c_int, [pointer, number, ctypes.c_char_p,
                                                      ctypes.c_size_t]),
            ("xkb_compose_table_new_from_locale", pointer, [pointer, ctypes.c_char_p,
                                                            ctypes.c_int]),
            ("xkb_compose_table_unref", None, [pointer]),
            ("xkb_compose_state_new", pointer, [pointer, ctypes.c_int]),
            ("xkb_compose_state_unref", None, [pointer]),
            ("xkb_compose_state_feed", ctypes.c_int, [pointer, number]),
            ("xkb_compose_state_reset", None, [pointer]),
            ("xkb_compose_state_get_status", ctypes.c_int, [pointer]),
            ("xkb_compose_state_get_utf8", ctypes.c_int, [pointer, ctypes.c_char_p,
                                                          ctypes.c_size_t])):
        function = getattr(xkb, name)
        function.restype = result
        function.argtypes = arguments
    return xkb


_xkb = _library()


def _text(read, *before) -> str:
    buffer = ctypes.create_string_buffer(64)
    read(*before, buffer, len(buffer))
    return buffer.value.decode("utf-8", "replace")


class Keymap:
    """One keyboard, typed on key by key.

    `press` and `release` take a key by its XKB keycode, which is what GTK
    gives a key handler on Wayland. `press` says what the key types: the
    text to put in the line, "" for a key that types nothing yet, a dead
    key waiting for its letter, or None for one the line handles itself,
    an arrow, Backspace, Enter, Tab or a shortcut.
    """

    def __init__(self, keyboard: str, locale: str = "C.UTF-8") -> None:
        self.keyboard = keyboard
        self._context = self._keymap = self._state = None
        self._compose_table = self._compose = None
        if _xkb is None:
            return
        layout, variant = keyboards.split(keyboard)
        self._context = _xkb.xkb_context_new(0)
        names = _Names(b"evdev", b"pc105", layout.encode(), variant.encode(), b"")
        self._keymap = _xkb.xkb_keymap_new_from_names(self._context, ctypes.byref(names), 0)
        if not self._keymap:
            _log.warning("xkbcommon has no keymap for %s", keyboard)
            return
        self._state = _xkb.xkb_state_new(self._keymap)
        self._compose_table = _xkb.xkb_compose_table_new_from_locale(
            self._context, locale.encode(), 0)
        if self._compose_table:
            self._compose = _xkb.xkb_compose_state_new(self._compose_table, 0)

    @property
    def ready(self) -> bool:
        """Whether this keyboard can be typed on here."""
        return bool(self._state)

    def press(self, keycode: int) -> str | None:
        if not self._state:
            return None
        text = None
        if self._compose:
            symbol = _xkb.xkb_state_key_get_one_sym(self._state, keycode)
            if _xkb.xkb_compose_state_feed(self._compose, symbol) == _COMPOSE_ACCEPTED:
                status = _xkb.xkb_compose_state_get_status(self._compose)
                if status == _COMPOSING:
                    text = ""
                elif status == _COMPOSED:
                    text = _text(_xkb.xkb_compose_state_get_utf8, self._compose)
                    _xkb.xkb_compose_state_reset(self._compose)
                elif status == _CANCELLED:
                    text = ""
                    _xkb.xkb_compose_state_reset(self._compose)
        if text is None:
            text = _text(_xkb.xkb_state_key_get_utf8, self._state, keycode)
            if not text.isprintable() or not text:
                text = None
        _xkb.xkb_state_update_key(self._state, keycode, _DOWN)
        return text

    def release(self, keycode: int) -> None:
        if self._state:
            _xkb.xkb_state_update_key(self._state, keycode, _UP)

    def __del__(self) -> None:
        if _xkb is None:
            return
        for unref, held in ((_xkb.xkb_compose_state_unref, self._compose),
                            (_xkb.xkb_compose_table_unref, self._compose_table),
                            (_xkb.xkb_state_unref, self._state),
                            (_xkb.xkb_keymap_unref, self._keymap),
                            (_xkb.xkb_context_unref, self._context)):
            if held:
                unref(held)

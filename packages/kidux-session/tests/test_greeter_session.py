"""lib/greeter-session: the trusted screens type on the computer's keyboard,
a layout or a layout and its variant, whatever the child's (D29, D133;
docs/dev/session.md, section 4).

The daemon here is a stand-in for its two answers, the machine's settings
and the children.
"""

import importlib.machinery
import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "lib" / "greeter-session"


@pytest.fixture
def greeter_session(monkeypatch):
    loader = importlib.machinery.SourceFileLoader("greeter_session", str(SCRIPT))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    monkeypatch.setattr(module.Gio, "bus_get_sync", lambda *_args: object())
    return module


def answering(module, monkeypatch, keyboard, children=()):
    def call(_connection, _interface, method, _reply):
        if method == "GetConfig":
            return {"default_language": "es_ES.UTF-8", "default_keyboard": keyboard}
        return list(children)

    monkeypatch.setattr(module, "call", call)
    monkeypatch.delenv("XKB_DEFAULT_LAYOUT", raising=False)
    monkeypatch.delenv("XKB_DEFAULT_VARIANT", raising=False)


def test_a_layout_alone_gives_no_variant(greeter_session, monkeypatch):
    answering(greeter_session, monkeypatch, "es")

    env = greeter_session.environment(None)

    assert env["XKB_DEFAULT_LAYOUT"] == "es"
    assert "XKB_DEFAULT_VARIANT" not in env


def test_a_variant_reaches_the_compositor(greeter_session, monkeypatch):
    answering(greeter_session, monkeypatch, "ch:fr")

    env = greeter_session.environment(None)

    assert (env["XKB_DEFAULT_LAYOUT"], env["XKB_DEFAULT_VARIANT"]) == ("ch", "fr")


def test_the_lock_screen_keeps_the_computer_s_keyboard_and_takes_the_child_s_language(
        greeter_session, monkeypatch):
    answering(greeter_session, monkeypatch, "es", [
        {"username": "ana", "language": "fr_FR.UTF-8", "keyboard": "fr"}])

    env = greeter_session.environment("ana")

    assert env["XKB_DEFAULT_LAYOUT"] == "es"
    assert env["LANG"] == "fr_FR.UTF-8"

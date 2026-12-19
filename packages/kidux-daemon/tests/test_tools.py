"""The adult's tools (tools.py, D127): who may open the files and close them,
one tool at a time, every way the files close and what each does to the
panel's unlock, a token that outlives its minutes while they are open, and
the audit lines; and the pure parts of kidux-files, the folders' names and
the file manager's bookmarks and settings."""

from pathlib import Path

import pytest

from kidux import paths, state
from kiduxd import files
from kiduxd.accounts import FakeAccounts
from kiduxd.adults import AdultPassword
from kiduxd.children import Children
from kiduxd.errors import AccessDenied, Busy, InvalidArgument, NotAuthorized, NotUnlocked
from kiduxd.gate import Gate
from kiduxd.logind import FakeLogind
from kiduxd.service import Service
from kiduxd.tokens import Tokens

from conftest import LANGUAGES, RULES
from test_service import ADMIN, ADULT_PASSWORD, ANA, GREETER, FakeAuthority


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class ToolsMachine:
    """systemd as the tools need it: units started, stopped, and running."""

    def __init__(self):
        self.started: list[tuple[str, list[str]]] = []
        self.stopped: list[str] = []
        self.running = False
        self.busy = False

    def start_tool(self, tool, arguments):
        if self.busy:
            raise Busy("the files are open already")
        self.started.append((tool, list(arguments)))
        self.running = True

    def stop_tool(self, tool):
        self.stopped.append(tool)
        self.running = False

    def tool_running(self, tool):
        return self.running

    front = 7
    switched: list = []
    went_back: list = []

    def active_vt(self):
        return self.front

    def to_console(self):
        self.switched = self.switched + [9]

    def back_from_console(self, terminal):
        self.went_back = self.went_back + [terminal]


@pytest.fixture
def machine(fast_hasher):
    accounts = FakeAccounts()
    accounts.add_user("admin", 1000, (paths.ADMIN_GROUP, "sudo"))
    accounts.add_user(paths.GREETER_USER, 110)
    accounts.add_user("ana", 3001, (paths.CHILDREN_GROUP, "video"))
    accounts.add_user("luis", 3002, (paths.CHILDREN_GROUP, "video"))
    for child, name in (("ana", "Ana"), ("luis", "Luis Ángel")):
        state.write(paths.child_profile(child), {"display_name": name,
                                                 "language": "es_ES.UTF-8",
                                                 "keyboard": "es", "avatar": "fox"}, "profile")
    clock = Clock()
    tools = ToolsMachine()
    audit_log, emitted = [], []
    logind = FakeLogind()
    service = Service(
        gate=Gate(FakeAuthority(accounts), accounts),
        accounts=accounts,
        logind=logind,
        adults=AdultPassword(fast_hasher),
        tokens=Tokens(300, clock=clock),
        children=Children(accounts, logind, LANGUAGES, RULES),
        emit=lambda *signal: emitted.append(signal),
        audit=lambda action, outcome, **fields: audit_log.append((action, outcome, fields)),
        tools_machine=tools,
    )
    service.adults.set(ADULT_PASSWORD)
    service.greeter_display_exists = lambda display: display == "wayland-0"

    class Machine:
        pass

    m = Machine()
    m.service, m.tools, m.clock, m.logind = service, tools, clock, logind
    m.audit, m.emitted = audit_log, emitted
    m.call = lambda caller, interface, method, *args: service.dispatch(caller, interface,
                                                                        method, *args)
    m.token = service.dispatch(GREETER, "Parental1", "Unlock", ADULT_PASSWORD)
    return m


def closed(machine) -> list[tuple]:
    return [args for interface, name, _sig, args in machine.emitted
            if (interface, name) == ("Tools1", "Closed")]


def still_unlocked(machine) -> bool:
    try:
        machine.service.tokens.check(machine.token, GREETER.unique_name, GREETER.uid)
    except NotUnlocked:
        return False
    return True


# --- opening ---------------------------------------------------------------------

def test_the_panel_opens_the_files_with_every_child_and_the_machines_language_and_keyboard(machine):
    machine.call(GREETER, "Tools1", "OpenFiles", machine.token, "wayland-0")

    tool, arguments = machine.tools.started[0]
    assert tool == "files"
    assert arguments[:3] == ["wayland-0", "en_US.UTF-8", "us"]
    assert sorted(arguments[3:]) == ["ana=Ana", "luis=Luis Ángel"]
    assert machine.call(GREETER, "Tools1", "State") == "files"
    assert ("files opened", "ok", {"caller": paths.GREETER_USER}) in machine.audit


def test_opening_them_takes_the_adults_token(machine):
    with pytest.raises(NotUnlocked):
        machine.call(GREETER, "Tools1", "OpenFiles", "", "wayland-0")
    with pytest.raises(NotUnlocked):
        machine.call(GREETER, "Tools1", "OpenFiles", "not the token", "wayland-0")
    assert machine.tools.started == []


def test_a_childs_connection_may_not_open_them(machine):
    with pytest.raises(AccessDenied):
        machine.call(ANA, "Tools1", "OpenFiles", machine.token, "wayland-0")


def test_a_display_that_is_not_the_trusted_screens_is_refused(machine):
    for display in ("wayland-1", "wayland-0/../x", "/run/user/3001/wayland-0", "", "x11-0"):
        with pytest.raises(InvalidArgument):
            machine.call(GREETER, "Tools1", "OpenFiles", machine.token, display)
    assert machine.tools.started == []


def test_one_tool_at_a_time(machine):
    machine.call(GREETER, "Tools1", "OpenFiles", machine.token, "wayland-0")
    with pytest.raises(Busy):
        machine.call(GREETER, "Tools1", "OpenFiles", machine.token, "wayland-0")
    assert len(machine.tools.started) == 1


# --- closing ---------------------------------------------------------------------

def opened(machine):
    machine.call(GREETER, "Tools1", "OpenFiles", machine.token, "wayland-0")
    machine.emitted.clear()


def test_closed_by_its_own_window_the_panel_stays_unlocked(machine):
    opened(machine)
    assert machine.service.poll_tool()
    machine.tools.running = False

    assert not machine.service.poll_tool()
    assert closed(machine) == [("files", "closed")]
    assert machine.call(GREETER, "Tools1", "State") == "none"
    assert still_unlocked(machine)
    assert ("files closed", "ok", {"reason": "closed"}) in machine.audit


def test_closed_by_the_panel_the_panel_stays_unlocked(machine):
    assert machine.call(GREETER, "Tools1", "LastClosed") == ("", "")
    opened(machine)
    machine.call(GREETER, "Tools1", "Close", "asked")
    assert machine.call(GREETER, "Tools1", "LastClosed") == ("files", "asked")

    assert machine.tools.stopped == ["files"]
    assert closed(machine) == [("files", "asked")]
    assert still_unlocked(machine)


def test_left_alone_the_files_and_the_panel_close(machine):
    opened(machine)
    machine.call(GREETER, "Tools1", "Close", "idle")

    assert closed(machine) == [("files", "idle")]
    assert not still_unlocked(machine)


def test_only_the_trusted_screens_may_close_them_and_only_as_asked_or_idle(machine):
    opened(machine)
    with pytest.raises(NotAuthorized):
        machine.call(ADMIN, "Tools1", "Close", "asked")
    with pytest.raises(AccessDenied):
        machine.call(ANA, "Tools1", "Close", "asked")
    for reason in ("attention", "locked", "closed", ""):
        with pytest.raises(InvalidArgument):
            machine.call(GREETER, "Tools1", "Close", reason)
    assert machine.call(GREETER, "Tools1", "State") == "files"


def test_locking_the_panel_closes_them(machine):
    opened(machine)
    machine.call(GREETER, "Parental1", "Lock", machine.token)

    assert machine.tools.stopped == ["files"]
    assert closed(machine) == [("files", "locked")]
    assert not still_unlocked(machine)


def test_the_panel_leaving_the_bus_closes_them(machine):
    opened(machine)
    machine.service.connection_closed(GREETER.unique_name)

    assert closed(machine) == [("files", "locked")]
    assert not still_unlocked(machine)


def test_the_power_button_closes_them_and_the_panel(machine):
    opened(machine)
    machine.service.attention("power_button")

    assert closed(machine) == [("files", "attention")]
    assert not still_unlocked(machine)
    assert ("Daemon1", "AttentionRequested", "(s)", ("power_button",)) in machine.emitted


def test_a_childs_session_starting_closes_them(machine):
    opened(machine)
    machine.service.session_appeared({"id": "7", "path": "/org/freedesktop/login1/session/_37",
                                      "uid": ANA.uid, "class": "user", "vtnr": 7,
                                      "scope": "session-7.scope"})
    assert closed(machine) == [("files", "locked")]


def test_turning_the_computer_off_or_the_daemon_stopping_closes_them(machine):
    opened(machine)
    machine.call(ANA, "System1", "Shutdown")
    assert closed(machine) == [("files", "locked")]

    machine.token = machine.service.dispatch(GREETER, "Parental1", "Unlock", ADULT_PASSWORD)
    opened(machine)
    machine.service.stopping()
    assert closed(machine) == [("files", "locked")]


def test_before_a_sleep_they_close_and_every_adults_token_dies(machine):
    opened(machine)
    other = machine.service.dispatch(ADMIN, "Parental1", "Unlock", ADULT_PASSWORD)
    machine.service.going_to_sleep()

    assert closed(machine) == [("files", "locked")]
    assert not still_unlocked(machine)
    with pytest.raises(NotUnlocked):
        machine.service.tokens.check(other, ADMIN.unique_name, ADMIN.uid)
    assert ("panel locked", "ok", {"reason": "sleep", "uid": ADMIN.uid}) in machine.audit


def test_before_a_sleep_with_nothing_open_the_panel_locks_all_the_same(machine):
    machine.service.going_to_sleep()
    assert closed(machine) == []
    assert not still_unlocked(machine)


def test_nothing_open_closes_quietly(machine):
    machine.call(GREETER, "Tools1", "Close", "asked")
    machine.service.attention("power_button")
    assert closed(machine) == []


# --- the token, while a tool is open ------------------------------------------------

def test_the_token_outlives_its_minutes_while_the_files_are_open(machine):
    opened(machine)
    machine.clock.now += 3600
    machine.service.expire_tokens()
    assert still_unlocked(machine)

    machine.call(GREETER, "Tools1", "Close", "asked")
    machine.clock.now += 299
    assert still_unlocked(machine)
    machine.clock.now += 301
    machine.service.expire_tokens()
    assert not still_unlocked(machine)


# --- kidux-files' pure parts ---------------------------------------------------------

def test_each_child_has_a_folder_named_as_a_person_reads_the_name():
    assert files.folder_names([("ana", "Ana"), ("luis", "Luis Ángel")]) == [
        ("ana", "Ana"), ("luis", "Luis Ángel")]


def test_two_children_of_one_name_and_odd_names_get_folders_of_their_own():
    assert files.folder_names([("ana", "Ana"), ("ana2", "ana"), ("x", "../.."), ("y", ".x/y"),
                               ("z", "  ")]) == [
        ("ana", "Ana"), ("ana2", "ana 2"), ("x", "x"), ("y", "xy"), ("z", "z")]


def test_the_bookmarks_are_every_childs_folder_and_the_drives():
    text = files.bookmarks(Path("/run/Niños"), ["Ana", "Luis Ángel"],
                           "Memorias USB y tarjetas")
    assert text.splitlines() == [
        "file:///run/Ni%C3%B1os/Ana Ana",
        "file:///run/Ni%C3%B1os/Luis%20%C3%81ngel Luis Ángel",
        "file:///media Memorias USB y tarjetas",
    ]


def test_the_view_is_named_children_as_a_folder_may_be(monkeypatch):
    assert files.view_name("en_US.UTF-8") == "Children"
    assert files.view_of("en_US.UTF-8") == Path("/run/Children")

    class Said:
        def __init__(self, word):
            self.word = word

        def gettext(self, _message):
            return self.word

    for word, name in (("Niños", "Niños"), ("../Kinder/", "Kinder"), ("  ", "Children")):
        monkeypatch.setattr(files.i18n, "translations", lambda language, w=word: Said(w))
        assert files.view_name("xx") == name


def test_the_file_managers_settings_hide_the_system_and_its_home():
    text = files.thunar_settings(Path("/tmp/home"))
    assert '<value type="string" value="file:///"/>' in text
    assert '<value type="string" value="file:///tmp/home"/>' in text
    assert 'name="misc-thumbnail-mode" type="string" value="THUNAR_THUMBNAIL_MODE_NEVER"' in text
    assert 'name="misc-volume-management" type="bool" value="false"' in text
    assert "hidden-devices" not in text


def test_the_drives_plugged_in_are_hidden_from_its_devices():
    text = files.thunar_settings(Path("/tmp/home"), ["KIDUX", "Fotos de Ana & Luis"])
    assert '<property name="hidden-devices" type="array">' in text
    assert '<value type="string" value="KIDUX"/>' in text
    assert '<value type="string" value="Fotos de Ana &amp; Luis"/>' in text


def test_a_childs_ids_come_first_in_the_mapping():
    assert files.idmap(3001, 3001, 110, 115) == "X-mount.idmap=u:3001:110:1 g:3001:115:1"


def test_kidux_files_takes_a_display_a_language_a_keyboard_and_children():
    assert files.parse(["wayland-0", "es_ES.UTF-8", "es", "ana=Ana", "luis=Luis = L"]) == (
        "wayland-0", "es_ES.UTF-8", "es", [("ana", "Ana"), ("luis", "Luis = L")])
    assert files.parse(["wayland-0", "fr_FR.UTF-8", "ch:fr"]) == (
        "wayland-0", "fr_FR.UTF-8", "ch:fr", [])
    # A variant's name may have capitals, as Japan's most usual keyboard has.
    assert files.parse(["wayland-0", "es_ES.UTF-8", "jp:OADG109A"])[2] == "jp:OADG109A"
    for wrong in (["x", "es", "es"], ["wayland-0", "es"], ["wayland-0", "es", "../es"],
                  ["wayland-0", "es", "es", "../root=x"], ["wayland-0", "es", "ch:"]):
        with pytest.raises(ValueError):
            files.parse(wrong)


def test_the_file_manager_types_on_the_machines_keyboard():
    assert files.keyboard_environment("fr") == {"XKB_DEFAULT_LAYOUT": "fr"}
    assert files.keyboard_environment("ch:fr") == {"XKB_DEFAULT_LAYOUT": "ch",
                                                   "XKB_DEFAULT_VARIANT": "fr"}


# --- the text console (D128) ------------------------------------------------------

def test_the_console_opens_on_terminal_9_and_locks_the_panel(machine):
    machine.call(GREETER, "Tools1", "OpenConsole", machine.token)

    assert machine.tools.started == [("console", [])]
    assert machine.tools.switched == [9]
    assert machine.call(GREETER, "Tools1", "State") == "console"
    assert not still_unlocked(machine)
    actions = [action for action, _outcome, _fields in machine.audit]
    assert "panel locked" in actions and "console opened" in actions


def test_the_console_takes_the_token_and_a_trusted_screens_connection(machine):
    with pytest.raises(NotUnlocked):
        machine.call(GREETER, "Tools1", "OpenConsole", "not the token")
    with pytest.raises(AccessDenied):
        machine.call(ANA, "Tools1", "OpenConsole", machine.token)
    assert machine.tools.started == []


def test_the_console_waits_while_the_files_are_open(machine):
    machine.call(GREETER, "Tools1", "OpenFiles", machine.token, "wayland-0")
    with pytest.raises(Busy):
        machine.call(GREETER, "Tools1", "OpenConsole", machine.token)


def test_leaving_the_console_goes_back_to_the_terminal_it_came_from(machine):
    machine.tools.front = 8
    machine.call(GREETER, "Tools1", "OpenConsole", machine.token)
    machine.emitted.clear()
    machine.tools.running = False

    assert not machine.service.poll_tool()
    assert machine.tools.went_back == [8]
    assert closed(machine) == [("console", "closed")]
    assert machine.call(GREETER, "Tools1", "LastClosed") == ("console", "closed")


def test_the_power_button_at_the_console_closes_it_and_goes_back(machine):
    machine.call(GREETER, "Tools1", "OpenConsole", machine.token)
    machine.emitted.clear()
    machine.service.attention("ctrl_alt_escape")

    assert machine.tools.stopped == ["console"]
    assert machine.tools.went_back == [7]
    assert closed(machine) == [("console", "attention")]
    assert ("Daemon1", "AttentionRequested", "(s)", ("ctrl_alt_escape",)) in machine.emitted


def test_the_console_outlives_the_panel(machine):
    machine.call(GREETER, "Tools1", "OpenConsole", machine.token)
    machine.call(GREETER, "Parental1", "Lock", machine.token)
    machine.service.connection_closed(GREETER.unique_name)
    assert machine.call(GREETER, "Tools1", "State") == "console"
    assert machine.tools.stopped == []

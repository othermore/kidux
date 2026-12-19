"""A child's keyboard (D133). Marta, whose language is not the computer's,
types on the computer's keyboard: a language never changes a keyboard. Leo
is given another from the panel, by keyboard: on his page *Another
keyboard…* lists every keyboard, the language's own first, and a layout
with variants offers them after it; saved, his session types on the one
chosen, its variant in its environment, while the sign-in screen stays on
the computer's. Given the computer's again, he has none of his own. On the
System page the computer is given a keyboard whose letters are elsewhere,
from the same list: the adult password typed on the old keyboard's keys is
refused, typed on the new one's it keeps it, and the sign-in screen starts
again on it."""

import sessionlib
from sessionlib import (
    ADULT_PASSWORD,
    CHILD,
    CHILD_PASSWORD,
    LANGUAGE,
    SPEAKS,
    Machine,
    active_terminal,
    children_count,
    greeter_log,
    open_panel,
    report,
    root,
    shlex_quote,
    ssh,
    wait,
)


#: Run in every language (tests/lib/session-vm.py): the keyboards' names, in
#: the screen's language, are what makes the lists and the child's page
#: longer, and test 13 has run before these screens are shown.
EVERY_LANGUAGE = True

AS = "/usr/local/bin/kidux-as"
MARTA, MARTA_PASSWORD = "marta", "marta password"
#: A language that is not the computer's, for Marta.
OTHER = "es_ES.UTF-8" if LANGUAGE == "fr" else "fr_FR.UTF-8"
#: A keyboard for the computer whose letters are not where the computer's
#: are; the first letters of its name in the list, which go to the first
#: that begins with them, and how many further down it is, as
#: xkeyboard-config names and the screen's language sorts them (in
#: English, the Democratic Republic of the Congo's French is before
#: France's); and a line to try it.
ELSEWHERE = {"es": ("fr", "frances", 0, "Bonjour à tous"),
             "en": ("fr", "french", 1, "Bonjour à tous"),
             "fr": ("es", "espagnol", 0, "Hola Kidux")}[LANGUAGE]


def session_of(user: str) -> str | None:
    for line in ssh("loginctl list-sessions --no-legend").stdout.splitlines():
        fields = line.split()
        if len(fields) >= 6 and fields[2] == user and fields[5] == "user":
            return fields[0]
    return None


def environment(process: str) -> str:
    """The environment of the first process pgrep finds with `process`, its
    options: a line a variable, each ending in a newline. Waited for: a
    session is logind's a moment before its compositor has started."""
    found = ""

    def there() -> bool:
        nonlocal found
        found = root(f"cat /proc/$(pgrep {process} | head -1)/environ 2>/dev/null "
                     "| tr '\\0' '\\n'").stdout
        return bool(found.strip())

    wait(there, 30, 1)
    return found


def profile(user: str) -> str:
    return root(f"cat /home/.kidux/children/{user}/profile.toml").stdout


def sign_in(machine: Machine, user: str, password: str, tabs: int) -> bool:
    """From everyone's pictures, the picture `tabs` past the first."""
    before = machine.mark()
    for _ in range(tabs):
        machine.key("tab")
    machine.key("ret")
    machine.shown("password", before)
    machine.still()
    machine.type(password + "\n")
    return wait(lambda: session_of(user) is not None, 30)


def end(machine: Machine, user: str, password: str) -> bool:
    before = machine.mark()
    ssh(f"{AS} end {user} {shlex_quote(password)}")
    back = wait(lambda: active_terminal() == "tty7"
                and "greeter" in ssh("loginctl list-sessions --no-legend").stdout, 30)
    return back and machine.shown("choose", before, 30)


def keyboard_menu(machine: Machine, *keys: str) -> None:
    """From the child's name on his page, his keyboard's menu opened, and
    `keys` pressed in it: name, picture, language, keyboard."""
    for _ in range(3):
        machine.key("tab")
    machine.key("ret")
    machine.still(2)
    for key in keys:
        machine.key(key)


def run(machine: Machine) -> None:
    machine.still()
    # Made by kidux-as with a new child's time, by an adult's grant alone.
    ssh(f"{AS} set-policy {MARTA} unlimited 0")
    ssh(f"{AS} set-profile {MARTA} language {OTHER}")
    machine.still()
    signed_in = sign_in(machine, MARTA, MARTA_PASSWORD, 1)
    report("Marta, in a language that is not the computer's, signs in", signed_in,
           greeter_log())
    session = environment(f"-u {MARTA} -x labwc")
    report("her session is in her language and types on the computer's keyboard",
           f"LANG={OTHER}\n" in session
           and f"XKB_DEFAULT_LAYOUT={SPEAKS['keyboard']}\n" in session
           and "XKB_DEFAULT_VARIANT" not in session, session)
    report("her language gave her no keyboard of her own", 'keyboard = ""' in profile(MARTA),
           profile(MARTA))
    end(machine, MARTA, MARTA_PASSWORD)
    ssh(f"{AS} set-profile {MARTA} language {SPEAKS['locale']}")
    ssh(f"{AS} set-policy {MARTA} manual 60")

    # Leo is given the language's second keyboard, in its first variant
    # after the plain one, as xkeyboard-config lists them.
    layout = SPEAKS["keyboards"][1]
    chosen = root("python3 -c 'from kidux import keyboards; "
                  f"print(keyboards.variants(\"{layout}\")[1])'").stdout.strip()
    report("the adult panel opens from the sign-in screen", open_panel(machine), greeter_log())
    machine.still()
    before = machine.mark()
    keyboard_menu(machine, "down", "ret")    # Another keyboard…, after The computer's
    report("Another keyboard… on Leo's page lists every keyboard",
           machine.shown("panel_keyboards", before), greeter_log())
    machine.still()
    machine.screenshot("panel-keyboards")
    before = machine.mark()
    machine.key("down")                      # the language's second
    machine.key("ret")
    report("a keyboard with variants offers them", machine.shown("panel_variants", before),
           greeter_log())
    machine.still()
    machine.screenshot("panel-keyboard-variants")
    before = machine.mark()
    machine.key("down")                      # the first after the plain one
    machine.key("ret")
    report("the one chosen is back on Leo's page", machine.shown("panel_children", before),
           greeter_log())
    machine.still()
    machine.screenshot("panel-child-keyboard")
    machine.key("ret")                       # Enter in his name saves
    report("saved, it is Leo's own",
           wait(lambda: f'keyboard = "{chosen}"' in profile(CHILD), 10), profile(CHILD))
    before = machine.mark()
    machine.key("esc")
    machine.shown("choose", before)
    machine.still()

    report("Leo signs in", sign_in(machine, CHILD, CHILD_PASSWORD, 0), greeter_log())
    variant_layout, variant = chosen.split(":")
    session = environment(f"-u {CHILD} -x labwc")
    report("his session types on his own keyboard, its variant in its environment",
           f"XKB_DEFAULT_LAYOUT={variant_layout}\n" in session
           and f"XKB_DEFAULT_VARIANT={variant}\n" in session, session)
    end(machine, CHILD, CHILD_PASSWORD)
    report("and the sign-in screen types on the computer's",
           wait(lambda: f"XKB_DEFAULT_LAYOUT={SPEAKS['keyboard']}\n"
                in environment("-x cage"), 15)
           and "XKB_DEFAULT_VARIANT" not in environment("-x cage"),
           environment("-x cage"))

    # The computer's again: the first in his keyboard's menu.
    machine.still()
    open_panel(machine)
    machine.still()
    keyboard_menu(machine, "up", "ret")
    machine.still(2)
    for _ in range(3):
        machine.key("shift-tab")            # back to his name
    machine.key("ret")
    report("given the computer's keyboard again, Leo has none of his own",
           wait(lambda: 'keyboard = ""' in profile(CHILD), 10), profile(CHILD))
    before = machine.mark()
    machine.key("esc")
    machine.shown("choose", before)

    computer_keyboard(machine)

    too_tall = root("journalctl -b --no-pager -o cat -t kidux-greeter "
                    "| grep -E 'the (panel_keyboards|panel_variants|panel_children"
                    "|panel_keyboard_try) screen does not fit' | sort -u").stdout.strip()
    report("the lists of keyboards, Leo's page with his own and the page to try "
           "the computer's fit 1280x800 whole", not too_tall, too_tall)


def computer_keyboard(machine: Machine) -> None:
    """The System page gives the computer a keyboard whose letters are
    elsewhere, tried on a line, and kept by the adult password typed on it;
    the computer's own is given back afterwards from the command line."""
    layout, name, further, tried = ELSEWHERE
    config = lambda: root("cat /home/.kidux/config.toml").stdout
    machine.still()
    open_panel(machine)
    machine.still()
    # From the first child's name: back past the five controls that give
    # time, every child, Add and Network, to System.
    for _ in range(5 + children_count() + 3):
        machine.key("shift-tab")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_system", before, 10)
    machine.still()
    # From the adult's current password, on past the new one twice and
    # Save, and the language, to the keyboard; its menu: the language's
    # keyboards, then Another keyboard….
    for _ in range(5):
        machine.key("tab")
    machine.key("ret")
    machine.still(2)
    for _ in SPEAKS["keyboards"]:
        machine.key("down")
    before = machine.mark()
    machine.key("ret")
    report("Another keyboard… on the System page lists every keyboard",
           machine.shown("panel_keyboards", before), greeter_log())
    machine.still()
    machine.type(name)
    for _ in range(further):
        machine.key("down")
    before = machine.mark()
    machine.key("ret")
    machine.shown("panel_variants", before)
    machine.still()
    before = machine.mark()
    machine.key("ret")                       # the plain one, the first
    report("the keyboard chosen for the computer is tried on a line, with the adult password",
           machine.shown("panel_keyboard_try", before), greeter_log())
    machine.still()

    # The adult password on the keys it has on the computer's keyboard:
    # on the new one, they are other letters.
    machine.type(tried.replace("à", "a") + "\n")
    before = machine.mark()
    machine.type(ADULT_PASSWORD + "\n")
    machine.shown("panel_keyboard_try", before)
    report("the adult password typed on the old keyboard's keys keeps the computer's",
           f'default_keyboard = "{SPEAKS["keyboard"]}"' in config(), config())

    machine.still()
    sessionlib.KEYBOARD = layout
    machine.type(tried + "\n")              # the line, then the password
    machine.screenshot("panel-keyboard-try")
    before = machine.mark()
    machine.type(ADULT_PASSWORD + "\n")
    report("typed on the new one's, the adult password keeps it",
           machine.shown("panel_system", before)
           and wait(lambda: f'default_keyboard = "{layout}"' in config(), 10), config())
    sessionlib.KEYBOARD = SPEAKS["keyboard"]
    before = machine.mark()
    machine.key("esc")
    machine.shown("choose", before, 30)
    report("and the sign-in screen starts again on it",
           wait(lambda: f"XKB_DEFAULT_LAYOUT={layout}\n" in environment("-x cage"), 30),
           environment("-x cage"))

    # The computer's own again, for the tests after this one.
    ssh(f"{AS} set-config default_keyboard '\"{SPEAKS['keyboard']}\"'")
    before = machine.mark()
    root("systemctl restart greetd")
    machine.shown("choose", before, 30)
    report("the computer's keyboard given back, the sign-in screen types on it",
           wait(lambda: f"XKB_DEFAULT_LAYOUT={SPEAKS['keyboard']}\n"
                in environment("-x cage"), 30), environment("-x cage"))

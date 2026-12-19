"""The first start, by keyboard, in Spanish: plan step 9.6b's acceptance. The
keyboard is tried before it is kept, and the Spanish start keeps the United
States' from the list of every keyboard (D133)."""

import sessionlib
from sessionlib import (
    ADULT_PASSWORD,
    LANGUAGE,
    Machine,
    NIGHT,
    SPEAKS,
    WIZARD_CHILD,
    WIZARD_CHILD_NAME,
    WIZARD_CHILD_PASSWORD,
    active_terminal,
    colour_share,
    greeter_log,
    report,
    root,
    screens_shown,
    shlex_quote,
    ssh,
    wait,
)



#: Run in every language (tests/lib/session-vm.py): it sets the machine up,
#: or checks what a language can change.
EVERY_LANGUAGE = True

#: What is typed on the line that tries the keyboard, on the keyboard kept:
#: the French one types the à where the US keyboard has the 0.
TRIED = {"es": "Hola Kidux", "en": "Hello Kidux", "fr": "Bonjour à tous"}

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


def run(machine: Machine) -> None:
    def showing(name: str) -> bool:
        return wait(lambda: screens_shown(name) > 0, 20)

    report("a machine never set up starts the wizard", showing("wiz_language"), greeter_log())
    welcome = machine.screenshot("wizard-language")
    report("the welcome shows Kidux's logo",
           colour_share(welcome, NIGHT, (0.3, 0.05, 0.7, 0.5)) > 0.01, str(welcome))
    for _ in range(SPEAKS["tabs"]):          # English is first; Español is next
        machine.key("tab")
    machine.key("ret")
    showing("wiz_keyboard")
    machine.screenshot("wizard-keyboard")
    # Past the language's own keyboards, *Another keyboard…* lists every one
    # xkeyboard-config has, the language's own first (D133).
    for _ in SPEAKS["keyboards"]:
        machine.key("tab")
    before = machine.mark()
    machine.key("ret")
    report("Another keyboard… lists every keyboard", machine.shown("wiz_keyboards", before),
           greeter_log())
    machine.still()
    machine.screenshot("wizard-keyboards")
    if LANGUAGE == "es":
        # A Spanish first start that keeps the United States' keyboard: a
        # name typed goes to the first that begins with it, Cameroon's, and
        # the United States' is the next; its variants come after it, the
        # plain one first.
        machine.type("ingles")
        machine.key("down")
        before = machine.mark()
        machine.key("ret")
        report("a keyboard with variants offers them", machine.shown("wiz_variants", before),
               greeter_log())
        machine.still()
        machine.screenshot("wizard-keyboard-variants")
        chosen = "us"
    else:
        before = machine.mark()
        machine.key("esc")
        machine.shown("wiz_keyboard", before)
        chosen = SPEAKS["keyboard"]
    before = machine.mark()
    machine.key("ret")                       # the plain variant, or the language's first
    report("the keyboard chosen is tried on a line before it is kept",
           machine.shown("wiz_keyboard_try", before), greeter_log())
    sessionlib.KEYBOARD = chosen
    machine.still()
    machine.type(TRIED[LANGUAGE])
    machine.screenshot("wizard-keyboard-try")
    machine.key("ret")
    report("keeping it restarts the screen on it, at the adult password",
           showing("wiz_password"), greeter_log())
    config = root("cat /home/.kidux/config.toml").stdout
    report("the machine's language and keyboard are saved",
           f'default_language = "{SPEAKS["locale"]}"' in config
           and f'default_keyboard = "{chosen}"' in config,
           config)
    report("and the screen that starts again types on that keyboard",
           wait(lambda: f"XKB_DEFAULT_LAYOUT={chosen}\n" in environment("-x cage"), 10),
           environment("-x cage"))
    machine.screenshot("wizard-adult-password")
    machine.type(ADULT_PASSWORD + "\n")
    machine.type(ADULT_PASSWORD + "\n")
    report("then the question on usage statistics, on unless the adult says no",
           showing("wiz_statistics"), greeter_log())
    machine.screenshot("wizard-statistics")
    machine.key("ret")                       # Continue has the focus, the switch left on
    report("then the first child's form, the same as the panel's", showing("wiz_child"),
           greeter_log())
    machine.screenshot("wizard-child")
    # Enter moves from the name to the password, then to the password again,
    # and adds the child: the picture and the access keep what the form shows.
    machine.type(WIZARD_CHILD_NAME + "\n")
    machine.type(WIZARD_CHILD_PASSWORD + "\n")
    machine.type(WIZARD_CHILD_PASSWORD + "\n")
    done = showing("wiz_done")
    machine.screenshot("wizard-done")
    report("the wizard ends with everything ready", done, greeter_log())
    machine.key("ret")
    showing("choose")
    machine.screenshot("wizard-first-child")

    config = root("cat /home/.kidux/config.toml").stdout
    report("the machine is set up", "setup_complete = true" in config, config)
    snippet = root("cat /etc/apt/apt.conf.d/61kidux-statistics").stdout
    report("every fetch of the archive carries an identifier of this machine's own",
           "apt_statistics = true" in config and 'apt_statistics_id = "' in config
           and "Kidux/" in snippet, snippet)
    profile = root(f"cat /home/.kidux/children/{WIZARD_CHILD}/profile.toml").stdout
    report("the first child exists, in the machine's language, with no keyboard of their own",
           f'language = "{SPEAKS["locale"]}"' in profile and 'keyboard = ""' in profile,
           profile)
    access = root(f"cat /home/.kidux/children/{WIZARD_CHILD}/access.toml").stdout
    report("with the form's hour a day", 'mode = "daily"' in access
           and "daily_minutes = 60" in access, access)

    # The child the wizard made signs in, from the only picture there is.
    machine.key("ret")
    showing("password")
    machine.still()
    machine.type(WIZARD_CHILD_PASSWORD + "\n")
    signed_in = wait(lambda: WIZARD_CHILD in ssh("loginctl list-sessions --no-legend").stdout, 30)
    report("and signs in with the password the wizard gave them", signed_in, greeter_log())
    session = environment(f"-u {WIZARD_CHILD} -x labwc")
    report("their session types on the computer's keyboard",
           f"XKB_DEFAULT_LAYOUT={chosen}\n" in session and "XKB_DEFAULT_VARIANT" not in session,
           session)
    if chosen != SPEAKS["keyboard"]:
        # The rest of the run types on the language's keyboard: the
        # computer's is the language's again, as on the System page, from
        # the sign-in screen that comes back.
        ssh(f"/usr/local/bin/kidux-as set-config default_keyboard '\"{SPEAKS['keyboard']}\"'")
        sessionlib.KEYBOARD = SPEAKS["keyboard"]
    ssh(f"/usr/local/bin/kidux-as end {WIZARD_CHILD} {shlex_quote(WIZARD_CHILD_PASSWORD)}")
    wait(lambda: active_terminal() == "tty7"
         and "greeter" in ssh("loginctl list-sessions --no-legend").stdout, 30)
    if chosen != SPEAKS["keyboard"]:
        report("and the sign-in screen that comes back types on the computer's new keyboard",
               wait(lambda: f"XKB_DEFAULT_LAYOUT={SPEAKS['keyboard']}\n"
                    in environment("-x cage"), 15),
               environment("-x cage"))
    return None

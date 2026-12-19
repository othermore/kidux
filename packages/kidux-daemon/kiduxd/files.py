"""The adult's files: a file manager over a view of the children's folders
and the drives (D127; daemon.md section 17).

`/usr/libexec/kidux-files`, run as root by `kidux-files.service`, the
transient unit `Tools1.OpenFiles` starts, in a mount namespace of its own
(`PrivateMounts=yes`), so that drives plugged in later still appear in it:

1. a tmpfs at /run/<Children>, the unit's runtime directory, named in the
   machine's language so that the file manager's title and path say it,
   with a folder for each child, named as a person reads the child's name,
   on which the child's home is mounted with the child's uid and gid
   mapped to the trusted screens' user's (`X-mount.idmap`, the child's ids
   first: files-plan.md, section 1);
2. a tmpfs over /home, so that /home/.kidux, the administrator's home and a
   child's home under its real owner are not there, and the drives already
   plugged in writable again in a system the unit makes read-only;
3. a home for the program in the unit's own /tmp, with its bookmarks, every
   child's folder and /media, and its settings: no thumbnails, no volume
   management, the home and the whole system hidden from its side pane,
   and so is each drive plugged in now under *Devices*, whose eject
   cannot work here (a drive plugged in later is not);
4. tmpfs over what the file manager would offer and must not: the programs
   of *Open with* (`/usr/share/applications`), its plugins, whose custom
   actions bring *Open Terminal Here*, and *Send to*'s programs;
5. then, as `_greetd` with no capability and `no_new_privs`, a session bus
   of its own and, on it, labwc with a configuration of its own and the
   machine's keyboard, a client of the trusted screen's cage, which shows
   a program's second window as cage does not, running Thunar at the view
   and ending with it.

So the file manager is the trusted screens' user, writing nowhere on the
system, looking at the children's folders through a view in which they are
its own: a file it puts in a child's folder is that child's on the disk.
"""

import grp
import os
import shlex
import pwd
import re
import subprocess
import sys
from pathlib import Path

from kidux import drives as kidux_drives, i18n, paths

#: The view's folder, the unit's runtime directory under /run, as a person
#: reads it in the machine's language.
CHILDREN = i18n.N_("Children")
#: The program's home and runtime directory, in the unit's own /tmp.
HOME = Path("/tmp/home")
RUNTIME = Path("/tmp/runtime")
#: labwc's configuration for the files (kidux-session).
LABWC = Path("/usr/share/kidux/labwc/files")
#: What is hidden under an empty tmpfs, where it is there.
HIDDEN = ("/usr/share/applications", "/usr/share/Thunar/sendto")
PLUGINS = "/usr/lib/*/thunarx-3"
#: The bookmark of every drive's folder.
DRIVES = kidux_drives.DRIVES
NAME_LENGTH = 40


def view_name(language: str) -> str:
    """The view's folder under /run: *Children* in `language`, as a folder
    may be named, or `Children` when nothing is left."""
    said = i18n.translations(language).gettext(CHILDREN)
    kept = "".join(c for c in said if c != "/" and ord(c) >= 32 and c != "\x7f")
    return kept.strip().lstrip(".").strip()[:NAME_LENGTH] or "Children"


def view_of(language: str) -> Path:
    return Path("/run") / view_name(language)


def folder_names(children: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Each child's (username, folder): the name a person reads, without
    `/`, control characters or a leading dot, the username when nothing is
    left, ` 2`, ` 3` for a name two children share."""
    taken: set[str] = set()
    found = []
    for username, name in children:
        kept = "".join(c for c in name if c != "/" and ord(c) >= 32 and c != "\x7f")
        base = kept.strip().lstrip(".").strip()[:NAME_LENGTH].rstrip() or username
        folder, number = base, 1
        while folder.casefold() in taken:
            number += 1
            folder = f"{base} {number}"
        taken.add(folder.casefold())
        found.append((username, folder))
    return found


def uri(path: Path) -> str:
    """A path as a file: URI, as GTK's bookmarks write it."""
    from urllib.parse import quote

    return "file://" + quote(str(path))


def bookmarks(view: Path, folders: list[str], drives: str) -> str:
    """GTK's bookmarks: every child's folder by its name, then the drives'
    folder under `drives`."""
    lines = [f"{uri(view / folder)} {folder}" for folder in folders]
    lines.append(f"{uri(Path('/media'))} {drives}")
    return "\n".join(lines) + "\n"


def thunar_settings(home: Path, drives: list[str] = ()) -> str:
    """Thunar's settings, as xfconfd reads them: the home and the whole
    system hidden from its side pane, which is wide enough for the drives'
    bookmark, and each of `drives` hidden from its *Devices*, whose eject
    cannot work behind the unit's walls: Thunar knows a mount with no
    volume by its name, the folder's under /media (files-plan.md, F8);
    no thumbnails, no volume management."""
    from xml.sax.saxutils import quoteattr

    hidden = "".join(f'    <value type="string" value={quoteattr(name)}/>\n' for name in drives)
    devices = ('  <property name="hidden-devices" type="array">\n' + hidden + '  </property>\n'
               if drives else '')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<channel name="thunar" version="1.0">\n'
            '  <property name="hidden-bookmarks" type="array">\n'
            '    <value type="string" value="file:///"/>\n'
            f'    <value type="string" value={quoteattr(uri(home))}/>\n'
            '  </property>\n'
            + devices +
            '  <property name="misc-thumbnail-mode" type="string" '
            'value="THUNAR_THUMBNAIL_MODE_NEVER"/>\n'
            '  <property name="misc-volume-management" type="bool" value="false"/>\n'
            '  <property name="last-show-hidden" type="bool" value="false"/>\n'
            '  <property name="last-separator-position" type="int" value="240"/>\n'
            '</channel>\n')


def idmap(child_uid: int, child_gid: int, uid: int, gid: int) -> str:
    """The mount option that shows the child's files as `uid`'s."""
    return f"X-mount.idmap=u:{child_uid}:{uid}:1 g:{child_gid}:{gid}:1"


def parse(args: list[str]) -> tuple[str, str, str, list[tuple[str, str]]]:
    """`<display> <language> <keyboard> <username>=<name>...`, as the daemon
    gives them."""
    if len(args) < 3 or not re.fullmatch(r"wayland-[0-9]+", args[0]):
        raise ValueError("kidux-files <display> <language> <keyboard> <username>=<name>...")
    # A layout, or a layout and its variant, whose name xkeyboard-config
    # writes with capitals too (jp:OADG109A).
    if not re.fullmatch(r"[a-z][a-z0-9_+-]{0,31}(:[A-Za-z0-9_+-]{1,31})?", args[2]):
        raise ValueError(f"not a keyboard: {args[2]!r}")
    children = []
    for argument in args[3:]:
        username, _, name = argument.partition("=")
        if not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", username):
            raise ValueError(f"not a username: {username!r}")
        children.append((username, name))
    return args[0], args[1], args[2], children


def keyboard_environment(keyboard: str) -> dict[str, str]:
    """The keyboard, a layout or `layout:variant`, as labwc reads it."""
    layout, _, variant = keyboard.partition(":")
    return {"XKB_DEFAULT_LAYOUT": layout, **({"XKB_DEFAULT_VARIANT": variant} if variant else {})}


def say(text: str) -> None:
    print(text, file=sys.stderr, flush=True)


def run(*command: str) -> bool:
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode != 0:
        say(f"{' '.join(command)}: {done.stderr.strip() or done.returncode}")
    return done.returncode == 0


def main(args: list[str]) -> int:
    try:
        display, language, keyboard, children = parse(args)
    except ValueError as error:
        say(str(error))
        return 2
    greeter = pwd.getpwnam(paths.GREETER_USER)
    uid, gid = greeter.pw_uid, greeter.pw_gid
    view = view_of(language)

    run("mount", "-t", "tmpfs", "-o", "mode=0755,size=1m", "kidux-files", str(view))
    folders = []
    for username, folder in folder_names(children):
        try:
            child = pwd.getpwnam(username)
        except KeyError:
            continue
        home = Path(child.pw_dir)
        if not home.is_dir():
            continue
        (view / folder).mkdir()
        if run("mount", "--bind", "-o", idmap(child.pw_uid, child.pw_gid, uid, gid),
               str(home), str(view / folder)):
            folders.append(folder)
            say(f"{username}'s folder is {folder}")
        else:
            (view / folder).rmdir()
    run("mount", "-t", "tmpfs", "-o", "mode=0755,size=1m", "kidux-files-home", "/home")
    # The unit's system is read-only, the drives mounted before it started
    # with it; a drive plugged in later comes as it was mounted.
    from kidux import drives
    plugged = drives.connected()
    for name in plugged:
        run("mount", "-o", "remount,bind,rw", f"{drives.MEDIA}/{name}")

    words = i18n.translations(language)
    for directory in (HOME / ".config" / "gtk-3.0",
                      HOME / ".config" / "xfce4" / "xfconf" / "xfce-perchannel-xml",
                      RUNTIME):
        directory.mkdir(parents=True, exist_ok=True)
    (HOME / ".config" / "gtk-3.0" / "bookmarks").write_text(
        bookmarks(view, folders, words.gettext(DRIVES)))
    (HOME / ".config" / "xfce4" / "xfconf" / "xfce-perchannel-xml" / "thunar.xml").write_text(
        thunar_settings(HOME, plugged))
    for path in (HOME, *HOME.rglob("*"), RUNTIME):
        os.chown(path, uid, gid)
    RUNTIME.chmod(0o700)

    import glob
    for hidden in (*HIDDEN, *glob.glob(PLUGINS)):
        if Path(hidden).is_dir():
            run("mount", "-t", "tmpfs", "-o", "mode=0755,size=4k", "kidux-files-hidden", hidden)

    environment = {
        "HOME": str(HOME), "LANG": language, "PATH": "/usr/bin:/bin",
        "XDG_RUNTIME_DIR": str(RUNTIME), "XDG_SESSION_TYPE": "wayland",
        # The trusted screen's cage, whose runtime directory is _greetd's.
        "WAYLAND_DISPLAY": f"/run/user/{uid}/{display}",
        "GDK_BACKEND": "wayland", "NO_AT_BRIDGE": "1",
        # What is typed in the location bar and the shortcuts, Ctrl+A among
        # them, on the machine's keyboard, not on labwc's own, American.
        **keyboard_environment(keyboard),
        # GIO's own files only, whatever gvfs is installed: no trash, so a
        # delete is final and leaves nothing in a child's home, and no
        # network place.
        "GIO_USE_VFS": "local", "GIO_USE_VOLUME_MONITOR": "unix",
    }
    groups = ",".join(str(g.gr_gid) for g in grp.getgrall() if paths.GREETER_USER in g.gr_mem)
    command = ["setpriv", f"--reuid={uid}", f"--regid={gid}",
               f"--groups={groups}" if groups else "--clear-groups",
               "--inh-caps=-all", "--bounding-set=-all", "--no-new-privs",
               "env", "-i", *(f"{key}={value}" for key, value in environment.items()),
               "dbus-run-session", "--",
               "labwc", "-C", str(LABWC), "-S", f"thunar {shlex.quote(str(view))}"]
    say(f"the files open for {', '.join(folders) or 'no child'}, in {language}")
    os.execvp(command[0], command)
    return 1

"""Step as the launcher and the panel will find it: its manifest read by the
one reader (D34), its words complete, and its starter giving the program
the module's restrictions on KDE's actions before it starts Step."""

import shutil
import subprocess
import tomllib
from pathlib import Path

from kidux import lessons, modules

PACKAGE = Path(__file__).resolve().parents[1]
MODULE = "step"
KDE = f"/usr/share/kidux/modules/{MODULE}/kde"


def test_the_manifest_reads_as_the_launcher_reads_it(tmp_path):
    (tmp_path / "step").mkdir()
    for name in ("module.toml", "icon.svg"):
        shutil.copy(PACKAGE / name, tmp_path / "step" / name)

    step = modules.read("step", root=tmp_path)

    assert step is not None
    assert step.name == "Step"
    assert step.launch == {"exec": "/usr/libexec/kidux-module-step"}
    assert step.i18n_domain == "kidux-module-step"
    assert (step.min_age, step.max_age, step.memory_max) == (10, 16, "2G")
    assert step.recommended_before == ("simulations",)
    assert step.icon == str(tmp_path / "step" / "icon.svg")


def started(tmp_path, **environment) -> str:
    """What the starter runs, printed by a stand-in instead of Step itself."""
    script = tmp_path / "kidux-module-step"
    script.write_text((PACKAGE / "bin" / "kidux-module-step").read_text()
                      .replace("exec /usr/bin/step", 'exec echo "$XDG_CONFIG_DIRS"'))
    return subprocess.run(["sh", str(script), *environment.pop("args", [])], check=True,
                          capture_output=True, text=True,
                          env={"HOME": str(tmp_path / "home"), "PATH": "/usr/bin:/bin",
                               **environment}).stdout.strip()


def test_the_starter_gives_the_program_the_modules_restrictions_first(tmp_path):
    assert started(tmp_path, args=["a.step"]) == f"{KDE}:/etc/xdg a.step"
    assert started(tmp_path, XDG_CONFIG_DIRS="/x:/y") == f"{KDE}:/x:/y"


def test_the_starter_adds_the_drives_to_qts_file_windows_once(tmp_path):
    config = tmp_path / "config"
    config.mkdir()
    settings = config / "QtProject.conf"
    home = tmp_path / "home"

    started(tmp_path, XDG_CONFIG_HOME=str(config))
    assert settings.read_text() == f"[FileDialog]\nshortcuts=file:, file://{home}, file:///media\n"
    started(tmp_path, XDG_CONFIG_HOME=str(config))
    assert settings.read_text().count("file:///media") == 1

    settings.write_text("[FileDialog]\nhistory=file:///x\nshortcuts=file:, file:///home/leo\n")
    started(tmp_path, XDG_CONFIG_HOME=str(config))
    assert "shortcuts=file:, file:///home/leo, file:///media\n" in settings.read_text()
    assert "history=file:///x\n" in settings.read_text()

    settings.write_text("[FileDialog]\nviewMode=Detail\n")
    started(tmp_path, XDG_CONFIG_HOME=str(config))
    assert settings.read_text().splitlines()[:2] == [
        "[FileDialog]", f"shortcuts=file:, file://{home}, file:///media"]


def test_without_the_launchers_settings_folder_the_starter_writes_nothing(tmp_path):
    started(tmp_path)
    assert not (tmp_path / "home").exists()


def test_the_restrictions_switch_off_what_a_child_has_no_business_in():
    lines = (PACKAGE / "kde" / "kdeglobals").read_text().splitlines()

    assert "[KDE Action Restrictions][$i]" in lines
    for key in ("ghns", "shell_access", "action/help_contents", "action/help_report_bug",
                "action/help_donate", "action/switch_application_language",
                "action/fullscreen"):
        assert f"{key}=false" in lines, key
    assert not [line for line in lines if "=true" in line]


def test_the_manifests_version_is_the_packages():
    changelog = (PACKAGE / "debian" / "changelog").read_text().split("\n", 1)[0]
    version = changelog.split("(", 1)[1].split(")", 1)[0]

    assert f'version = "{version}"' in (PACKAGE / "module.toml").read_text()


def test_the_catalogue_is_complete_and_holds_the_manifests_words():
    catalogue = PACKAGE / "po" / "es.po"
    untranslated = subprocess.run(
        ["msgattrib", "--untranslated", "--only-fuzzy", "--no-obsolete", str(catalogue)],
        capture_output=True, text=True, check=True).stdout

    assert [line for line in untranslated.splitlines() if line.startswith('msgid "')
            and line != 'msgid ""'] == []
    # The manifest's own name and description, each a msgid of the catalogue,
    # read whole whatever the catalogue's line wrapping.
    manifest = tomllib.loads((PACKAGE / "module.toml").read_text())
    flat = subprocess.run(["msgcat", "--no-wrap", str(catalogue)],
                          capture_output=True, text=True, check=True).stdout
    for words in (manifest["name"], manifest["description"]):
        escaped = words.replace("\\", "\\\\").replace('"', '\\"')
        assert f'msgid "{escaped}"' in flat


def test_the_guide_has_six_lessons_in_both_languages_with_their_missions_and_pictures(tmp_path):
    shutil.copytree(PACKAGE, tmp_path / "step", ignore=shutil.ignore_patterns("debian", "tests"))
    step = modules.read("step", root=tmp_path)

    assert step.guide == str(tmp_path / "step" / "content")
    english = lessons.read(step.guide, "en_US.UTF-8")
    spanish = lessons.read(step.guide, "es_ES.UTF-8")
    assert [lesson.number for lesson in english] == [1, 2, 3, 4, 5, 6]
    assert [lesson.title for lesson in spanish][:2] == ["Una bola cae", "Un muelle"]
    for found in (english, spanish):
        kinds = [{block[0] for block in lesson.blocks} for lesson in found]
        assert all("image" in k for k in kinds), kinds
        assert ["mission" in k for k in kinds] == [True, True, True, True, False, True]
    assert [Path(m).name for m in lessons.missions(spanish)] == [
        "caida.step", "muelle.step", "pendulo.step", "lanzamiento.step", "rebote.step"]
    for mission in lessons.missions(english) + lessons.missions(spanish):
        text = Path(mission).read_text()
        assert "StepCoreXML" in text and 'class="Note"' in text

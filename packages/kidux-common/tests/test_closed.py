"""Kidux's answer to a link out of a module (kidux.closed, D107): a
bubble, in the child's words, and nothing opened."""

from kidux import closed


def test_a_link_out_sends_the_bubble_and_says_it_was_not_opened(capsys):
    sent = []

    assert closed.main(["https://phet.colorado.edu/"], send=sent.append,
                       translate=lambda text: f"[{text}]") == 0

    assert sent == [("Kidux", 0, "", "[That opens the internet, which is closed here.]",
                     "", [], {}, -1)]
    assert "not opened: https://phet.colorado.edu/" in capsys.readouterr().err


def test_without_a_bubble_the_program_that_asked_is_still_told_all_went_well(capsys):
    def no_bus(_arguments):
        raise OSError("no session bus")

    assert closed.main(["file:///tmp/a.html"], send=no_bus) == 0
    assert "no bubble: no session bus" in capsys.readouterr().err


def test_a_folder_sends_a_bubble_of_its_own(tmp_path):
    sent = []
    for link in (str(tmp_path), f"file://{tmp_path}"):
        closed.main([link], send=sent.append, translate=lambda text: text)
    assert [arguments[3] for arguments in sent] == [closed.FOLDER, closed.FOLDER]


def test_a_file_or_a_link_is_not_a_folder(tmp_path):
    (tmp_path / "a.html").write_text("<p>a</p>")
    assert not closed.is_folder(str(tmp_path / "a.html"))
    assert not closed.is_folder(f"file://{tmp_path}/missing")
    assert not closed.is_folder("https://example.org/")

from pathlib import Path

from gridplayer.utils.next_file import file_after_delete


def _make_files(directory: Path, *names: str) -> list[Path]:
    files = []
    for name in names:
        f = directory / name
        f.write_bytes(b"")
        files.append(f)
    return files


def test_returns_next_sibling(tmp_path):
    first, second, _ = _make_files(tmp_path, "a.mp4", "b.mp4", "c.mp4")

    assert file_after_delete(first) == second


def test_wraps_around_from_last_file(tmp_path):
    first, _, last = _make_files(tmp_path, "a.mp4", "b.mp4", "c.mp4")

    assert file_after_delete(last) == first


def test_ignores_non_media_files(tmp_path):
    video, _, other_video = _make_files(tmp_path, "a.mp4", "b.txt", "c.mkv")

    assert file_after_delete(video) == other_video


def test_only_media_file_in_folder_returns_none(tmp_path):
    (only_file,) = _make_files(tmp_path, "a.mp4")
    _make_files(tmp_path, "notes.txt")

    assert file_after_delete(only_file) is None


def test_missing_file_returns_none(tmp_path):
    _make_files(tmp_path, "a.mp4")

    assert file_after_delete(tmp_path / "gone.mp4") is None

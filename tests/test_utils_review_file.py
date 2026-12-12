import pytest

from gridplayer.utils.review_file import (
    is_marked_for_review,
    is_marked_ok,
    mark_for_review,
    mark_ok,
)


def test_prefixes_file_name(tmp_path):
    video = tmp_path / "clip.mp4"
    video.write_bytes(b"data")

    new_file = mark_for_review(video)

    assert new_file == tmp_path / "review_clip.mp4"
    assert new_file.read_bytes() == b"data"
    assert not video.exists()


def test_keeps_multi_dot_names_intact(tmp_path):
    video = tmp_path / "my.holiday.mkv"
    video.write_bytes(b"")

    assert mark_for_review(video) == tmp_path / "review_my.holiday.mkv"


def test_refuses_to_overwrite_existing_file(tmp_path):
    video = tmp_path / "clip.mp4"
    video.write_bytes(b"new")
    existing = tmp_path / "review_clip.mp4"
    existing.write_bytes(b"old")

    with pytest.raises(FileExistsError):
        mark_for_review(video)

    assert video.read_bytes() == b"new"
    assert existing.read_bytes() == b"old"


def test_detects_already_marked_files(tmp_path):
    assert is_marked_for_review(tmp_path / "review_clip.mp4")
    assert not is_marked_for_review(tmp_path / "clip.mp4")
    assert not is_marked_for_review(tmp_path / "reviewed_clip.mp4")


def test_marks_file_ok(tmp_path):
    video = tmp_path / "my.holiday.mkv"
    video.write_bytes(b"data")

    new_file = mark_ok(video)

    assert new_file == tmp_path / "ok_my.holiday.mkv"
    assert new_file.read_bytes() == b"data"
    assert not video.exists()


def test_mark_ok_refuses_to_overwrite_existing_file(tmp_path):
    video = tmp_path / "clip.mp4"
    video.write_bytes(b"new")
    existing = tmp_path / "ok_clip.mp4"
    existing.write_bytes(b"old")

    with pytest.raises(FileExistsError):
        mark_ok(video)

    assert video.read_bytes() == b"new"
    assert existing.read_bytes() == b"old"


def test_detects_already_ok_files(tmp_path):
    assert is_marked_ok(tmp_path / "ok_clip.mp4")
    assert not is_marked_ok(tmp_path / "clip.mp4")
    assert not is_marked_ok(tmp_path / "okay_clip.mp4")

from pathlib import Path

from gridplayer.params.extensions import SUPPORTED_MEDIA_EXT


def next_video_file(file: Path) -> Path | None:
    siblings = file_siblings(file)

    try:
        next_id = siblings.index(file) + 1
    except ValueError:
        return None

    if next_id >= len(siblings):
        next_id = 0

    return siblings[next_id]


def previous_video_file(file: Path) -> Path | None:
    siblings = file_siblings(file)

    try:
        next_id = siblings.index(file) - 1
    except ValueError:
        return None

    if next_id >= len(siblings):
        next_id = 0

    return siblings[next_id]


def file_after_delete(file: Path) -> Path | None:
    next_file = next_video_file(file)

    if next_file == file:
        return None

    return next_file


def file_siblings(file: Path):
    return sorted(
        f
        for f in file.parent.iterdir()
        if f.is_file() and f.suffix[1:].lower() in SUPPORTED_MEDIA_EXT
    )

from pathlib import Path

REVIEW_PREFIX = "review_"
OK_PREFIX = "ok_"


def has_prefix(file: Path, prefix: str) -> bool:
    return file.name.startswith(prefix)


def prefixed_path(file: Path, prefix: str) -> Path:
    return file.with_name(f"{prefix}{file.name}")


def add_prefix(file: Path, prefix: str) -> Path:
    new_file = prefixed_path(file, prefix)

    # Path.rename silently overwrites on POSIX
    if new_file.exists():
        raise FileExistsError(new_file)

    return file.rename(new_file)


def is_marked_for_review(file: Path) -> bool:
    return has_prefix(file, REVIEW_PREFIX)


def review_path(file: Path) -> Path:
    return prefixed_path(file, REVIEW_PREFIX)


def mark_for_review(file: Path) -> Path:
    return add_prefix(file, REVIEW_PREFIX)


def is_marked_ok(file: Path) -> bool:
    return has_prefix(file, OK_PREFIX)


def ok_path(file: Path) -> Path:
    return prefixed_path(file, OK_PREFIX)


def mark_ok(file: Path) -> Path:
    return add_prefix(file, OK_PREFIX)

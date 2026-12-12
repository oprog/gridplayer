import random
from pathlib import Path

from gridplayer.utils.next_file import file_siblings


class ShuffleHistory:
    """Session-scoped, per-directory record of already-played videos.

    Used to pick the next shuffled video for a grid cell while avoiding both
    files that already played this session and files currently shown in other
    cells, so the directory is cycled through before anything repeats.
    """

    def __init__(self):
        self._played: dict[Path, set[Path]] = {}

    def next(self, current_file: Path, busy: set[Path]) -> Path:
        siblings = file_siblings(current_file)

        if len(siblings) <= 1:
            return siblings[0] if siblings else current_file

        played_here = self._played.setdefault(current_file.parent, set())
        played_here.add(current_file)

        # current_file is always in `busy` (the cell's own uri), so `busy`
        # already excludes it.
        pool = [f for f in siblings if f not in played_here and f not in busy]
        if not pool:
            # Folder exhausted for this session -> start a new cycle.
            played_here.clear()
            pool = [f for f in siblings if f not in busy]
        if not pool:
            # Every file is on screen (cells >= files) -> collision unavoidable.
            pool = [f for f in siblings if f != current_file]
        if not pool:
            return current_file

        pick = random.choice(pool)
        played_here.add(pick)
        return pick

    def reset(self) -> None:
        self._played.clear()

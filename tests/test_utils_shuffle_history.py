from pathlib import Path

from gridplayer.utils.shuffle_history import ShuffleHistory


def _make_files(directory: Path, count: int) -> list[Path]:
    files = []
    for i in range(count):
        f = directory / f"video_{i:02d}.mp4"
        f.write_bytes(b"")
        files.append(f)
    return sorted(files)


def test_single_file_folder_returns_same_file(tmp_path):
    (only_file,) = _make_files(tmp_path, 1)

    history = ShuffleHistory()

    assert history.next(only_file, busy={only_file}) == only_file


def test_never_picks_a_busy_file(tmp_path):
    files = _make_files(tmp_path, 4)
    current, other_on_screen = files[0], files[1]
    busy = {current, other_on_screen}

    history = ShuffleHistory()

    for _ in range(50):
        pick = history.next(current, busy=busy)
        assert pick != other_on_screen
        assert pick in files


def test_cycles_through_all_others_before_repeating(tmp_path):
    files = _make_files(tmp_path, 5)
    start = files[0]

    history = ShuffleHistory()

    picks = []
    current = start
    for _ in range(len(files) - 1):
        current = history.next(current, busy={current})
        picks.append(current)

    # Every other file appears exactly once, and the start file is not repeated
    assert set(picks) == set(files) - {start}
    assert len(picks) == len(set(picks))


def test_batch_reroll_produces_distinct_picks(tmp_path):
    files = _make_files(tmp_path, 5)
    cells = {0: files[0], 1: files[1], 2: files[2]}

    history = ShuffleHistory()

    # Simulate a synchronous batch re-roll: each cell reads the live busy set,
    # picks, and immediately updates its own uri before the next cell picks.
    for cell_id in sorted(cells):
        busy = set(cells.values())
        cells[cell_id] = history.next(cells[cell_id], busy=busy)

    assert len(set(cells.values())) == len(cells)


def test_more_cells_than_files_does_not_crash(tmp_path):
    files = _make_files(tmp_path, 2)

    history = ShuffleHistory()

    pick = history.next(files[0], busy={files[0], files[1]})
    assert pick in files


def test_reset_clears_history(tmp_path):
    files = _make_files(tmp_path, 3)
    start = files[0]

    history = ShuffleHistory()

    # Exhaust the folder from the start file
    current = start
    for _ in range(len(files) - 1):
        current = history.next(current, busy={current})

    history.reset()

    # After reset the start file is eligible to be picked again
    seen = set()
    current = start
    for _ in range(20):
        current = history.next(current, busy={current})
        seen.add(current)
    assert start in seen


def test_empty_folder_returns_current(tmp_path):
    missing = tmp_path / "gone.mp4"

    history = ShuffleHistory()

    assert history.next(missing, busy=set()) == missing

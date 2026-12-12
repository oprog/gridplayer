# No-repeat shuffle + "re-roll all" shortcut — Design

Date: 2026-07-21

## Problem

When multiple videos are open and the user selects **ALL → Playback → Loop →
Repeat Directory → Shuffle** (`VideoRepeat.DIR_SHUFFLE`), the same video
sometimes appears in more than one grid cell, and videos repeat long before the
directory has been exhausted.

Root cause: every grid cell (`VideoBlock`) independently calls the stateless
`next_video_file(..., is_shuffle=True)` in
[`gridplayer/utils/next_file.py`](../../../gridplayer/utils/next_file.py). That
function shuffles the current file's directory siblings and returns the file
immediately after the current one — effectively a local random pick. There is
**no shared history and no coordination between cells**, so two cells can land
on the same file, and a file can reappear after just one step (rather than only
after the folder has been fully cycled).

## Goals

1. Track which videos have played during the session and exclude them from the
   random pool for the next pick, so the directory is cycled through before any
   video repeats.
2. Also exclude videos currently shown in other cells, so no two cells display
   the same file at the same time.
3. Add a keyboard shortcut that re-rolls **all** shuffle/directory cells at once
   to fresh videos, following the same no-repeat rules.

## Decisions (confirmed with user)

- **History scope:** per directory. Each folder keeps its own played set. This
  matches the existing shuffle logic, which already picks from the current
  file's own directory siblings, and prevents cross-folder interference.
- **Exclusion set:** played-this-session **and** currently-on-screen. When a
  folder is exhausted, the cycle resets (still avoiding on-screen files).
- **Re-roll action scope:** only cells whose repeat mode is `DIR` or
  `DIR_SHUFFLE`. Single-file and stream cells are left untouched.
- **Shortcut:** `Ctrl+Shift+R` (⌘⇧R on macOS — free; existing `Ctrl+Shift+`
  bindings are `'` `;` `[` `]` `Left` `Right` `Q`).
- **Reset:** history resets on `close_all()`; a reload-all therefore also clears
  history, which is acceptable.

## Component 1 — `ShuffleHistory`

New module `gridplayer/utils/shuffle_history.py` containing a single pure-logic
class (no Qt dependency).

State:

```
played: dict[Path, set[Path]]   # directory -> set of files already played this session
```

Method:

```
next(current_file: Path, busy: set[Path]) -> Path:
    siblings = _file_siblings(current_file)          # reuse helper from next_file.py
    if len(siblings) <= 1:
        return siblings[0] if siblings else current_file

    played_here = played.setdefault(current_file.parent, set())
    played_here.add(current_file)                    # current counts as played
    # NB: current_file is always in `busy` (the cell's own uri is in .videos),
    # so `busy` already excludes it — no separate `!= current_file` needed.

    pool = [f for f in siblings if f not in played_here and f not in busy]
    if not pool:                                     # folder exhausted -> new cycle
        played_here.clear()
        pool = [f for f in siblings if f not in busy]
    if not pool:                                     # every file is on screen
        pool = [f for f in siblings if f != current_file]  # cells >= files: collision unavoidable
    if not pool:
        return current_file

    pick = random.choice(pool)
    played_here.add(pick)
    return pick

reset() -> None:
    played.clear()
```

Notes:

- `busy` is the set of `Path` URIs currently shown in any cell, gathered by the
  calling block from the shared `video_blocks` collection.
- **Distinctness guarantee and mechanism:** `VideoBlock.switch_video` sets
  `video_params.uri` **synchronously**, and the `all_reshuffle_video` signal is
  a direct connection whose slots run one block at a time in block order. So
  during a batch re-roll, by the time cell *N* picks, the URIs chosen by cells
  *1..N-1* are already reflected in `busy`. Combined with the `- busy` exclusion
  in the first two branches, this guarantees **no cell picks a file currently on
  screen** — i.e. no two cells collide — *unless every file in the folder is
  already on screen* (cells ≥ files in that folder), in which case the third
  branch is the last resort; note that even at cells == files the greedy
  per-cell approach is not guaranteed collision-free. This is a
  greedy per-cell guarantee, not a global derangement optimizer; that is
  sufficient for the target use case (folder larger than the cell count).
- `_file_siblings` currently lives in `next_file.py`. It will be reused by
  `ShuffleHistory` (import it, or move it to a shared location — implementer's
  choice, keep it DRY).

## Component 2 — Wiring into playback

- `VideoBlocksManager.__init__` creates `self._ctx.shuffle_history =
  ShuffleHistory()`. The context object is already shared with every
  `VideoBlock`, so all cells consult the same instance.
- `VideoBlocksManager.close_all()` calls `self._ctx.shuffle_history.reset()`.
- `VideoBlock.shuffle_video()` (currently at
  [`video_block.py:1119`](../../../gridplayer/widgets/video_block.py)) changes
  from the stateless call to:

  ```python
  busy = {v.uri for v in self._ctx.video_blocks.videos if isinstance(v.uri, Path)}
  self.switch_video(self._ctx.shuffle_history.next(self.video_params.uri, busy))
  ```

  This is the method invoked at loop end for `DIR_SHUFFLE`
  (`loop_end_action`), so auto-advance is fixed automatically.
- `next_video` / `previous_video` (sequential `DIR` mode) are unchanged.

## Component 3 — "Re-roll all" action + shortcut

- New `VideoBlock.reshuffle_video()`: sets the cell's `repeat_mode` to
  `VideoRepeat.DIR_SHUFFLE`, then performs the same pick-and-switch as
  `shuffle_video()`. (Factor the shared pick logic so `shuffle_video` and
  `reshuffle_video` don't duplicate it.) The mode switch makes the shortcut
  work in one keypress on freshly opened videos (which default to Repeat
  Single File) instead of silently no-op'ing; the trade-off is that a cell
  deliberately left on another repeat mode is switched to shuffle too.
  Non-local (stream) cells are still skipped via `@only_local_file`.
- New manager signal `all_reshuffle_video = pyqtSignal()`, connected to every
  block's `reshuffle_video` in `_add_video_block` (fires in block order →
  distinct picks via the shared history).
- New action **"Reshuffle Videos [ALL]"** in
  [`gridplayer/params/actions.py`](../../../gridplayer/params/actions.py) with
  `"func": ("all", "reshuffle_video")`, `"key": "Ctrl+Shift+R"`, and
  `"show_if": "is_any_videos_local_file"` (consistent with the other `[ALL]`
  actions, which all carry a guard). Routed through the existing `cmd_all`
  dispatch (`cmd_all("reshuffle_video")` emits `all_reshuffle_video`).
- Add the action to the menu in
  [`gridplayer/params/menu.py`](../../../gridplayer/params/menu.py) in the
  `[ALL] → Playback → Loop` group, next to the existing
  "Repeat Directory (Shuffle) [ALL]" entry — that is where per-cell *video
  content* is controlled. (Note: the existing "Shuffle Grid" reorders cell
  *positions*, a different operation, so the new action is intentionally *not*
  placed beside it.)

## Testing

`ShuffleHistory` is pure logic (file path + busy set → path) and unit-testable
without Qt. Cases:

- Distinctness: repeated `next()` calls within one folder never repeat until the
  folder is exhausted.
- On-screen exclusion: files in `busy` are never chosen.
- Exhaustion/reset: once every file has played, the cycle resets and starts over
  (still avoiding `busy`).
- More cells than files: falls back to "anything but current", never crashes.
- Single-file / empty folders: returns the current file / handles gracefully.
- `reset()` clears all per-directory history.

Follow existing test conventions under `tests/`.

## Out of scope

- Changing sequential (`DIR`, non-shuffle) navigation.
- Persisting play history across app restarts (session-only, as requested).
- Cross-directory global de-duplication.

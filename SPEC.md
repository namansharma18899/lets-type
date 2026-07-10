# Bug Report & Code Review: lets_type

## Critical Bug: q/r keys don't work after typing completes

**File:** `lets_type/__main__.py`, line 141

**Root cause:** `stdscr.getch()` returns an **int** (character code), but the comparison checks against **strings**:

```python
while(key not in ['q', 'r']):       # BUG: int never equals string
    key = stdscr.getch()
```

**Fix:** Compare against ordinal values:

```python
while key not in [ord('q'), ord('r')]:
    key = stdscr.getch()
```

The same pattern on line 143 (`chr(key) == "q"`) works correctly because it converts the int back to a char first.

---

## Secondary Bug: Stats never rendered to screen

**File:** `lets_type/__main__.py`, lines 108-136

After the typing loop breaks at line 84, the stats (WPM, accuracy, time, emoticon, and the "Press q/r" prompt) are written to the curses buffer but `stdscr.refresh()` is never called. The stats only appear because `getch()` on line 140 triggers an implicit refresh — but this is fragile and undocumented behavior.

**Fix:** Add `stdscr.refresh()` after writing all the stats (after line 136).

---

## Other Code Issues

### 1. No backspace support

Users cannot correct mistakes. The only option is to keep typing wrong characters. Supporting `KEY_BACKSPACE` (and `127`/`8` for portability) would make the app much more usable.

### 2. Special key crash (line 92)

```python
input_text = input_text + chr(KEY)
```

If the user presses a special key (arrow keys, function keys, etc.), `KEY` can be a value where `chr()` raises a `ValueError` or produces a garbage character. Special keys should be filtered before this line.

### 3. Enter key appended before being checked (line 92 vs 103)

The Enter key character is appended to `input_text` at line 92, then checked at line 103. This means the newline character gets included in the typed text, which inflates the character count and skews accuracy calculation.

**Fix:** Check for Enter (and other control keys) *before* appending to `input_text`.

### 4. Original text mutated every loop iteration (line 62)

```python
original_text = original_text if len(original_text)<window_width else original_text[:window_width-3]
```

This runs inside the `while True` event loop. If the terminal is narrower than the quote, the text gets truncated on the first iteration — fine. But if the user then resizes the terminal *wider*, the original text is already truncated and can't be restored. This should be done once, or use a separate display variable.

### 5. Stats rendered at hardcoded offsets (lines 108-136)

Stats are placed at `middle_y + 12`, `+13`, `+14`, `+17`, `+19`. Since `middle_y` increments during multi-line wrapping (line 100), these offsets can push content off-screen on shorter terminals. No bounds checking is done.

### 6. Elapsed time label says "sec" but value is in minutes (line 125)

```python
elapsed_time = (time.time() - start_time) / 60   # this is minutes
f"Time: {round(elapsed_time, 2)} sec"             # labeled as seconds
```

---

## Suggested Refactored Flow

The current code puts everything in nested functions inside `main()`. A cleaner structure:

```
1. Initialize curses (colors, cursor) — done once
2. Game loop:
   a. Fetch quote
   b. Input loop:
      - Filter special/control keys before processing
      - Support backspace
      - Check completion AFTER rendering
   c. Calculate & display stats
   d. Explicit stdscr.refresh()
   e. Wait for q/r using ord() comparison
   f. Break on 'q', continue on 'r'
3. Cleanup
```

Key principles:
- Separate input handling (filtering special keys, backspace) from rendering
- Don't mutate the original quote text
- Bounds-check all screen writes against terminal dimensions
- Compare getch() results as ints consistently (use `ord()`)

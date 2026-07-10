# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Let's Type is a terminal-based typing speed test built in Python using `curses`. Users type a randomly fetched quote and get WPM/accuracy stats. Inspired by MonkeyType.

Published to PyPI as `lets_type` (current version 1.0.19).

## Commands

```bash
# Run the app
python3 -m lets_type

# Install dependencies
pip3 install -r requirements.txt

# Build for distribution
python setup.py sdist bdist_wheel

# Upload to TestPyPI (uses twine)
./upload.sh
```

There is no test suite or linter configured.

## Architecture

The app has two modules in `lets_type/`:

- **`__main__.py`** — Entry point. Contains the curses game loop (`play` function), input handling, WPM/accuracy calculation, and terminal rendering. Uses 5 curses color pairs for the UI (header=white-on-blue, errors=white-on-red, body=white-on-black, borders=yellow-on-black, footer=green-on-black).
- **`utils.py`** — Fetches random quotes from `api.quotable.io` via urllib3, provides emoji feedback based on speed/accuracy, text wrapping, and logging (to `logfile.log`).

**Flow**: Fetch quote → render in terminal → capture keystrokes and compare → calculate WPM (`word_count / elapsed_minutes`) and accuracy (`(total - wrong) / total * 100`) → show results → replay or quit.

A `LetsType` class exists in `__main__.py` with stub methods — it's an incomplete refactor.

## Dependencies

Runtime: `urllib3`. Also listed in requirements.txt: `requests`, `colorama`. Requires Python >=3.7.

## Packaging

Both `setup.py` (setuptools) and `pyproject.toml` (Poetry) exist. The version in `pyproject.toml` (1.0.7) is out of sync with `__init__.py` (1.0.19) — `__init__.py` is the source of truth.

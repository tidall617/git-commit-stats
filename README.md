# Git Commit Stats

A small Python CLI that summarizes commit activity in a Git repository, including weekdays, hours, frequently changed files, and commit streaks. It uses only Python's standard library and reads history with `git log`.

Requires Python 3 and Git. Run `python3 stats.py --path . --since 2026-01-01` to analyze the current repository from a date onward.

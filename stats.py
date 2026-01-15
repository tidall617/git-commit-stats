import argparse
import subprocess
import sys
from collections import Counter
from datetime import date, datetime

from charts import print_stats


def git_output(path, *args):
    return subprocess.run(["git", "-C", path, *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True).stdout


def main():
    parser = argparse.ArgumentParser(description="Summarize a Git repository's commit history.")
    parser.add_argument("--path", default=".", help="repository path (default: current directory)")
    parser.add_argument("--since", help="include commits on or after this date (YYYY-MM-DD)")
    args = parser.parse_args()

    try:
        git_output(args.path, "rev-parse", "--git-dir")
        command = ["log", "--format=%H%x1f%an%x1f%aI"]
        if args.since:
            datetime.strptime(args.since, "%Y-%m-%d")
            command.append("--since=" + args.since)
        rows = [line.split("\x1f", 2) for line in git_output(args.path, *command).splitlines()]
        rows = [row for row in rows if len(row) == 3]
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: path is not a Git repository (or git is unavailable).", file=sys.stderr)
        return 1
    except ValueError:
        print("Error: --since must be a date in YYYY-MM-DD format.", file=sys.stderr)
        return 1

    if not rows:
        print("No commits found.")
        return 0

    weekdays = Counter()
    hours = Counter()
    authors = set()
    files = Counter()
    dates = set()
    for commit, author, timestamp in rows:
        moment = datetime.fromisoformat(timestamp)
        authors.add(author)
        weekdays[moment.weekday()] += 1
        hours[moment.hour] += 1
        dates.add(moment.date())
        # Read each commit's changed paths as NUL-separated names, so spaces are safe.
        names = git_output(args.path, "show", "--format=", "--name-only", "-z", commit)
        files.update(name for name in names.split("\0") if name)

    # Walk sorted commit dates to find the longest run of consecutive days.
    streak = best = 0
    previous = None
    for day in sorted(dates):
        streak = streak + 1 if previous and (day - previous).days == 1 else 1
        best = max(best, streak)
        previous = day

    first = min(datetime.fromisoformat(row[2]).date() for row in rows)
    last = max(datetime.fromisoformat(row[2]).date() for row in rows)
    stats = {
        "commits": len(rows), "authors": len(authors),
        "dates": f"{first} to {last}",
        "weekdays": [weekdays[i] for i in range(7)],
        "hours": [hours[i] for i in range(24)],
        "files": files.most_common(5), "streak": best,
    }
    print_stats(stats)
    return 0


if __name__ == "__main__":
    sys.exit(main())

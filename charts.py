def bar_chart(title, values, labels, width=30):
    print(title)
    largest = max(values, default=0)
    for label, value in zip(labels, values):
        size = round(width * value / largest) if largest else 0
        print(f"{label:>4} | {'#' * size} {value}")


def print_stats(stats):
    print(f"Commits: {stats['commits']}")
    print(f"Authors: {stats['authors']}")
    print(f"Dates:   {stats['dates']}")
    print()
    bar_chart("Commits by weekday (Mon-Sun)", stats["weekdays"],
              ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    print()
    bar_chart("Commits by hour", stats["hours"],
              [f"{hour:02d}:00" for hour in range(24)])
    print()
    bar_chart("Top modified files", [count for _, count in stats["files"]],
              [path[-24:] for path, _ in stats["files"]])
    print(f"\nLongest commit streak: {stats['streak']} day(s)")

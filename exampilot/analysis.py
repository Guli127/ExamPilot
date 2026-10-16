"""Performance analysis and weak-topic identification (FR-05, FR-06)."""

WEAK_THRESHOLD = 60.0  # a topic below this percentage is a weak topic


def percentage(score, max_marks):
    """Performance Percentage = Total Score / Total Maximum Marks x 100."""
    return score / max_marks * 100 if max_marks else 0.0


def topic_summary(results):
    """Totals per topic, ordered from the lowest percentage to the highest.

    Each row: topic, attempts, score, max_marks, percent, weak.
    """
    totals = {}
    for r in results:
        row = totals.setdefault(r["topic"], {"topic": r["topic"], "attempts": 0, "score": 0, "max_marks": 0})
        row["attempts"] += 1
        row["score"] += r["score"]
        row["max_marks"] += r["max_marks"]

    rows = list(totals.values())
    for row in rows:
        row["percent"] = percentage(row["score"], row["max_marks"])
        row["weak"] = row["percent"] < WEAK_THRESHOLD
    return sorted(rows, key=lambda row: (row["percent"], row["topic"].lower()))


def weak_topics(summary):
    """Weak topics only, keeping the lowest-first order."""
    return [row for row in summary if row["weak"]]


def overall(summary):
    """(total score, total maximum marks, percentage) across every topic."""
    score = sum(row["score"] for row in summary)
    max_marks = sum(row["max_marks"] for row in summary)
    return score, max_marks, percentage(score, max_marks)


def format_number(value):
    """Show 7.0 as 7 but keep 7.5 as 7.5."""
    return str(int(value)) if float(value).is_integer() else f"{value:g}"

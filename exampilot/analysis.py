"""Performance analysis and weak-topic identification (FR-05, FR-06).

A topic is weak when its percentage is strictly below 60% (WEAK_THRESHOLD).
60% exactly is on target, so it is not weak. The same line is used for one
student and for each student inside the class count.

Percentage = total score / total maximum marks x 100.

For one student, add up that student's attempts on the topic. For the whole
class, class_topic_summary still reports the pooled percentage, and also
counts how many students are individually below 60% on that topic. A healthy
class average can hide one student who is struggling, so the count is not
taken from the pooled percentage.
"""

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


def class_topic_summary(results):
    """Whole-class rows, lowest pooled percentage first.

    Each row has the pooled totals from topic_summary, plus:
    students — how many students attempted the topic
    weak_students — how many of those students are below 60% on it

    A student who never attempted the topic is not counted. Repeated attempts
    by the same student are combined before the 60% check, then the student
    is counted once.
    """
    pooled = topic_summary(results)
    per_student = {}
    for record in results:
        key = (record["student_id"], record["topic"])
        row = per_student.setdefault(key, {"score": 0, "max_marks": 0})
        row["score"] += record["score"]
        row["max_marks"] += record["max_marks"]

    students = {}
    weak_students = {}
    for (student_id, topic), row in per_student.items():
        students.setdefault(topic, set()).add(student_id)
        if percentage(row["score"], row["max_marks"]) < WEAK_THRESHOLD:
            weak_students.setdefault(topic, set()).add(student_id)

    for row in pooled:
        row["students"] = len(students.get(row["topic"], ()))
        row["weak_students"] = len(weak_students.get(row["topic"], ()))
    return pooled


def overall(summary):
    """(total score, total maximum marks, percentage) across every topic."""
    score = sum(row["score"] for row in summary)
    max_marks = sum(row["max_marks"] for row in summary)
    return score, max_marks, percentage(score, max_marks)


def format_number(value):
    """Show 7.0 as 7 but keep 7.5 as 7.5."""
    return str(int(value)) if float(value).is_integer() else f"{value:g}"

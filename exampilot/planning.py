"""Revision plans and practice sets (FR-07, FR-08).

Suggested difficulty uses the student's percentage on that topic:
below 40% is Easy (priority HIGH), from 40% up to but not including 60%
is Medium, and 60% or above is Hard. A topic at 60% or above is not weak.

Question order has four bands. New questions at the suggested difficulty
come first, then new questions one level harder. Already-attempted
questions at the suggested difficulty come next, so a student can redo
that level before seeing anything harder. Everything else is last.
A student on Easy is therefore not offered a new Hard question first.
"""

import random

from .analysis import WEAK_THRESHOLD, topic_summary, weak_topics
from .questions import DIFFICULTIES, format_question, search_questions
from .results import attempted_question_ids, results_for_student

QUESTIONS_PER_WEAK_TOPIC = 3


def suggested_difficulty(percent):
    """Easy below 40%, Medium below 60%, Hard once the topic is on target."""
    if percent < 40:
        return "Easy"
    if percent < WEAK_THRESHOLD:
        return "Medium"
    return "Hard"


def priority(percent):
    return "HIGH" if percent < 40 else "MEDIUM"


def rank_for_student(questions, attempted, preferred_difficulty):
    """Four bands: new at the suggested level, new one level up, redo that level, then the rest.

    Inside the first three bands, questions are ordered by ID. In the last
    band, questions closer to the suggested level come first, and a new
    question comes before an attempted one at the same distance.
    """
    levels = list(DIFFICULTIES)
    preferred_index = levels.index(preferred_difficulty) if preferred_difficulty in levels else 0

    def sort_key(question):
        done = question["question_id"].lower() in attempted
        level_index = levels.index(question["difficulty"]) if question["difficulty"] in levels else len(levels)
        if not done and level_index == preferred_index:
            band = 0
        elif not done and level_index == preferred_index + 1:
            band = 1
        elif done and level_index == preferred_index:
            band = 2
        else:
            band = 3
        distance = abs(level_index - preferred_index) if band == 3 else 0
        tried_later = done if band == 3 else False
        return (band, distance, tried_later, question["question_id"].lower())

    return sorted(questions, key=sort_key)


def build_revision_plan(questions, results, student_id, per_topic=QUESTIONS_PER_WEAK_TOPIC):
    """Return a plan dict for the student, or None if they have no results."""
    student_results = results_for_student(results, student_id)
    if not student_results:
        return None

    summary = topic_summary(student_results)
    attempted = attempted_question_ids(results, student_id)
    weak_items = []
    for row in weak_topics(summary):
        level = suggested_difficulty(row["percent"])
        on_topic = search_questions(questions, topic=row["topic"], exact_topic=True)
        weak_items.append({
            **row,
            "priority": priority(row["percent"]),
            "difficulty": level,
            "questions": rank_for_student(on_topic, attempted, level)[:per_topic],
        })

    return {
        "student_id": student_id.strip().upper(),
        "weak": weak_items,
        "strong": sorted((row["topic"] for row in summary if not row["weak"]), key=str.lower),
        "attempted": attempted,
    }


def format_revision_plan(plan, today):
    lines = [f"Revision plan for {plan['student_id']} (created {today.isoformat()})", ""]

    if not plan["weak"]:
        lines.append(f"No weak topics - every topic is at or above {WEAK_THRESHOLD:.0f}%.")
        lines.append("Suggestion: practise Hard questions and complete full timed papers "
                     "to keep improving.")
        return lines

    lines.append(f"Weak topics (below {WEAK_THRESHOLD:.0f}%), highest priority first:")
    for rank, item in enumerate(plan["weak"], start=1):
        lines.append("")
        lines.append(f"{rank}. {item['topic']} - {item['percent']:.1f}%  (priority: {item['priority']})")
        lines.append(f"   Suggested practice level: {item['difficulty']}")
        lines.append("   Focus: review notes, attempt the questions below, then self-mark "
                     "against the mark scheme.")
        if item["questions"]:
            lines.append("   Suggested questions:")
            for q in item["questions"]:
                note = "  (already attempted)" if q["question_id"].lower() in plan["attempted"] else ""
                lines.extend("     " + line for line in format_question(q, note=note))
        else:
            lines.append("   No questions on this topic are in the question bank yet.")

    if plan["strong"]:
        lines.append("")
        lines.append("Topics at or above the target (light review only): " + ", ".join(plan["strong"]))
    return lines


def build_practice_set(questions, topic, difficulty, count, results=(), student_id=None, rng=None):
    """Pick up to `count` questions matching the topic and difficulty (None = any difficulty).

    When the student already has results on the topic, questions use the same
    four bands as the revision plan. If the teacher chose a difficulty, only
    questions of that level are used.
    """
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("Number of questions must be a whole number of at least 1.")

    matches = search_questions(questions, topic=topic, difficulty=difficulty, exact_topic=True)
    on_topic = []
    if student_id:
        on_topic = [r for r in results_for_student(results, student_id)
                    if r["topic"].lower() == topic.strip().lower()]
    if on_topic:
        # Use the teacher's chosen difficulty when they set one. Otherwise
        # follow the same level the revision plan would suggest.
        level = difficulty or suggested_difficulty(topic_summary(on_topic)[0]["percent"])
        attempted = attempted_question_ids(results, student_id)
        matches = rank_for_student(matches, attempted, level)
    else:
        (rng or random.Random()).shuffle(matches)
        if student_id:
            attempted = attempted_question_ids(results, student_id)
            matches.sort(key=lambda q: q["question_id"].lower() in attempted)
    return matches[:count]


def format_practice_set(chosen, topic, difficulty, today, student_id=None, attempted=frozenset()):
    title = f"Practice set: {topic} ({difficulty or 'any difficulty'})"
    if student_id:
        title += f" for {student_id}"
    lines = [f"{title} - {today.isoformat()}", ""]
    for number, q in enumerate(chosen, start=1):
        note = "  (already attempted)" if q["question_id"].lower() in attempted else ""
        lines.extend(format_question(q, number=number, note=note))
        lines.append("")
    total = sum(q["max_marks"] for q in chosen)
    lines.append(f"{len(chosen)} question(s), {total} marks in total.")
    return lines

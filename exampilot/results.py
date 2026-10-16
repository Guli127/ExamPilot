"""Student result logic (FR-04)."""

from datetime import date

from .questions import find_question


def create_result(questions, student_id, question_id, score, today=None):
    """Validate and return a new result record. Topic and max marks come from the question.

    Raises ValueError if the student ID is empty, the question does not exist,
    or the score is not between 0 and the question's maximum marks.
    """
    student_id = student_id.strip().upper()
    if not student_id:
        raise ValueError("Student ID cannot be empty.")

    question = find_question(questions, question_id)
    if question is None:
        raise ValueError(f"No question with ID '{question_id.strip()}' exists in the question bank.")

    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Score must be a number.")
    if score < 0:
        raise ValueError("Score cannot be below zero.")
    if score > question["max_marks"]:
        raise ValueError(f"Score cannot be greater than the maximum marks ({question['max_marks']}).")

    return {
        "student_id": student_id,
        "question_id": question["question_id"],
        "topic": question["topic"],
        "score": score,
        "max_marks": question["max_marks"],
        "date": (today or date.today()).isoformat(),
    }


def student_ids(results):
    return sorted({r["student_id"] for r in results})


def results_for_student(results, student_id):
    target = student_id.strip().upper()
    return [r for r in results if r["student_id"] == target]


def attempted_question_ids(results, student_id):
    """Lower-case IDs of every question this student has a result for."""
    return {r["question_id"].lower() for r in results_for_student(results, student_id)}

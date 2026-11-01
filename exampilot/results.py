"""Student result logic (FR-04)."""

import csv
from datetime import date
import re

from .questions import find_question


DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CSV_FIELDS = ("student_id", "question_id", "score", "date")


def _normalise_date(value):
    """Return a date as a strict ISO date string, or raise ValueError."""
    if isinstance(value, str):
        if not DATE_PATTERN.fullmatch(value):
            raise ValueError("Date must use YYYY-MM-DD format.")
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            raise ValueError("Date must be a valid calendar date in YYYY-MM-DD format.")
    elif type(value) is date:
        parsed = value
    else:
        raise ValueError("Date must use YYYY-MM-DD format.")
    if parsed > date.today():
        raise ValueError("Date cannot be in the future.")
    return parsed.isoformat()


def create_result(questions, student_id, question_id, score, today=None, record_date=None):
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

    if isinstance(score, bool) or not isinstance(score, int):
        raise ValueError("Score must be a whole number.")
    if score < 0:
        raise ValueError("Score cannot be below zero.")
    if score > question["max_marks"]:
        raise ValueError(f"Score cannot be greater than the maximum marks ({question['max_marks']}).")

    if record_date is not None:
        saved_date = _normalise_date(record_date)
    elif today is not None:
        saved_date = _normalise_date(today)
    else:
        saved_date = date.today().isoformat()

    return {
        "student_id": student_id,
        "question_id": question["question_id"],
        "topic": question["topic"],
        "score": score,
        "max_marks": question["max_marks"],
        "date": saved_date,
    }


def import_results_csv(questions, results, csv_path):
    """Import valid CSV result rows, returning (count, warnings).

    Invalid rows are skipped and never mutate ``results``. The caller is
    responsible for saving the list after reviewing the returned warnings.
    """
    imported = []
    warnings = []
    try:
        with open(csv_path, "r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if reader.fieldnames != list(CSV_FIELDS):
                return 0, [f"CSV header must be: {', '.join(CSV_FIELDS)}."]

            for line_number, row in enumerate(reader, start=2):
                try:
                    student_id = (row.get("student_id") or "").strip()
                    question_id = (row.get("question_id") or "").strip()
                    raw_score = (row.get("score") or "").strip()
                    if not raw_score:
                        raise ValueError("Score is required.")
                    if not re.fullmatch(r"[+-]?\d+", raw_score):
                        raise ValueError("Score must be a whole number.")
                    score = int(raw_score)
                    record_date = (row.get("date") or "").strip() or date.today().isoformat()
                    imported.append(create_result(
                        questions, student_id, question_id, score,
                        record_date=record_date,
                    ))
                except (TypeError, ValueError, AttributeError) as error:
                    warnings.append(f"Warning: CSV row {line_number} skipped ({error})")
    except UnicodeDecodeError:
        return 0, ["Could not read the file. Please save it in Excel as CSV UTF-8."]
    except (OSError, csv.Error) as error:
        return 0, [f"Warning: could not read CSV file ({error})."]

    results.extend(imported)
    return len(imported), warnings


def student_ids(results):
    return sorted({r["student_id"] for r in results})


def results_for_student(results, student_id):
    target = student_id.strip().upper()
    return [r for r in results if r["student_id"] == target]


def attempted_question_ids(results, student_id):
    """Lower-case IDs of every question this student has a result for."""
    return {r["question_id"].lower() for r in results_for_student(results, student_id)}

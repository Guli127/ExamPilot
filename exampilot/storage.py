"""Local JSON storage for questions and student results (spec section 6.3)."""

import json
import os
import re
from datetime import date

from .questions import DIFFICULTIES

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA_DIR = os.path.join(PROJECT_DIR, "data")

QUESTION_FIELDS = ("question_id", "question_text", "paper_id", "topic", "max_marks", "difficulty")
RESULT_FIELDS = ("student_id", "question_id", "topic", "score", "max_marks", "date")
NUMBER_FIELDS = ("max_marks", "score")


class StorageError(Exception):
    """Raised when data cannot be read from or written to disk."""


def get_data_dir():
    """Data folder: EXAMPILOT_DATA_DIR if set (used by tests), otherwise ./data."""
    return os.environ.get("EXAMPILOT_DATA_DIR") or DEFAULT_DATA_DIR


def write_json(path, records):
    """Write records to a JSON file safely (write to a temp file, then rename)."""
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, path)


def is_valid_record(record, required_fields):
    if not isinstance(record, dict):
        return False
    if any(field not in record for field in required_fields):
        return False
    for field in NUMBER_FIELDS:
        if field in record:
            value = record[field]
            if type(value) is not int:
                return False
    if "date" in record:
        value = record["date"]
        if (type(value) is not str or
                not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)):
            return False
        try:
            date.fromisoformat(value)
        except ValueError:
            return False
    return True


def _is_non_empty_text(value):
    return type(value) is str and bool(value.strip())


def is_valid_question_record(record):
    """Return whether a loaded question satisfies the question data rules."""
    if not is_valid_record(record, QUESTION_FIELDS):
        return False

    text_fields = ("question_id", "question_text", "paper_id", "topic")
    return (
        all(_is_non_empty_text(record[field]) for field in text_fields)
        and record["max_marks"] >= 1
        and record["difficulty"] in DIFFICULTIES
    )


def is_valid_result_record(record, questions):
    """Return whether a loaded result satisfies result and question-link rules."""
    if not is_valid_record(record, RESULT_FIELDS):
        return False

    text_fields = ("student_id", "question_id", "topic")
    if not all(_is_non_empty_text(record[field]) for field in text_fields):
        return False
    if record["max_marks"] < 1:
        return False
    if record["score"] < 0 or record["score"] > record["max_marks"]:
        return False
    if date.fromisoformat(record["date"]) > date.today():
        return False

    question_map = {
        question["question_id"].strip().casefold(): question
        for question in questions
    }
    question = question_map.get(record["question_id"].strip().casefold())
    if question is None:
        return False

    return (
        record["topic"] == question["topic"]
        and record["max_marks"] == question["max_marks"]
    )


class DataStore:
    """Holds questions and results in memory and saves them to JSON files."""

    def __init__(self, data_dir=None):
        self.data_dir = data_dir or get_data_dir()
        self.questions_path = os.path.join(self.data_dir, "questions.json")
        self.results_path = os.path.join(self.data_dir, "results.json")
        self.warnings = []
        self._ensure_files()
        self.questions = self._load(
            self.questions_path,
            is_valid_question_record,
            unique_field="question_id",
        )
        self.results = self._load(
            self.results_path,
            lambda record: is_valid_result_record(record, self.questions),
        )

    def _ensure_files(self):
        """Create the data folder and empty data files if they do not exist."""
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            for path in (self.questions_path, self.results_path):
                if not os.path.exists(path):
                    write_json(path, [])
        except OSError as e:
            raise StorageError(f"Could not create data files in {self.data_dir} ({e}).")

    def _load(self, path, validator, unique_field=None):
        name = os.path.basename(path)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("expected a list of records")
        except (OSError, ValueError) as e:  # JSONDecodeError is a ValueError
            self._set_aside_damaged_file(path, e)
            return []

        valid = []
        seen_values = set()
        skipped = 0
        for record in data:
            if not validator(record):
                skipped += 1
                continue
            if unique_field:
                key = record[unique_field].strip().casefold()
                if key in seen_values:
                    skipped += 1
                    continue
                seen_values.add(key)
            valid.append(record)
        if skipped:
            self.warnings.append(
                f"{skipped} invalid or incomplete record(s) in {name} were ignored. "
                "They will be removed the next time this file is saved.")
        return valid

    def _set_aside_damaged_file(self, path, error):
        """Keep a copy of an unreadable file so nothing is silently lost, then start empty."""
        name = os.path.basename(path)
        backup = path + ".corrupt"
        try:
            os.replace(path, backup)
            write_json(path, [])
            self.warnings.append(
                f"{name} could not be read ({error}). It was renamed to "
                f"{os.path.basename(backup)} and an empty file was created.")
        except OSError:
            self.warnings.append(f"{name} could not be read ({error}). Starting with no data.")

    def save_questions(self):
        self._save(self.questions_path, self.questions)

    def save_results(self):
        self._save(self.results_path, self.results)

    def _save(self, path, records):
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            write_json(path, records)
        except OSError as e:
            raise StorageError(f"Could not save {os.path.basename(path)} ({e}).")

    def save_text(self, filename, lines):
        """Save lines of text (e.g. a revision plan) in the data folder. Returns the path."""
        safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", filename)
        path = os.path.join(self.data_dir, safe_name)
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except OSError as e:
            raise StorageError(f"Could not save {safe_name} ({e}).")
        return path

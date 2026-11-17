"""Tests for ExamPilot, following the evaluation plan in specification.md section 10.

Run from the project folder:  python -m unittest discover tests -v
"""

import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from unittest.mock import patch

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)

from exampilot import analysis, app, inputs, planning  # noqa: E402
from exampilot.questions import create_question, search_questions  # noqa: E402
from exampilot.results import create_result  # noqa: E402
from exampilot.storage import DataStore, StorageError  # noqa: E402


def sample_questions():
    bank = []
    for args in [
        ("Q1", "Declare a 1D array of 10 integers.", "4CP0/01 June 2023", "Arrays", 4, "Easy"),
        ("Q2", "Write a linear search on an array.", "4CP0/01 June 2023", "Arrays", 6, "Medium"),
        ("Q3", "Explain a 2D array traversal.", "4CP0/01 June 2024", "Arrays", 8, "Hard"),
        ("Q4", "Describe how packet switching works.", "4CP0/01 June 2024", "Networks", 5, "Medium"),
        ("Q5", "Convert denary 45 to binary.", "4CP0/01 June 2025", "Data Representation", 2, "Easy"),
    ]:
        bank.append(create_question(bank, *args))
    return bank


def run_app(data_dir, keystrokes):
    """Run main.py as a real process with typed input, returning everything it printed."""
    env = dict(os.environ, EXAMPILOT_DATA_DIR=data_dir, PYTHONIOENCODING="utf-8")
    completed = subprocess.run(
        [sys.executable, os.path.join(PROJECT_DIR, "main.py")],
        input="\n".join(keystrokes) + "\n", capture_output=True, text=True,
        encoding="utf-8", env=env, timeout=30)
    return completed.returncode, completed.stdout


class QuestionTests(unittest.TestCase):
    def test_add_valid_question(self):
        bank = []
        q = create_question(bank, " Q1 ", "Define an array.", "4CP0/01 June 2025", "Arrays", 3, "easy")
        self.assertEqual(q["question_id"], "Q1")
        self.assertEqual(q["difficulty"], "Easy")
        self.assertEqual(set(q), {"question_id", "question_text", "paper_id",
                                  "topic", "max_marks", "difficulty"})

    def test_duplicate_id_rejected(self):
        bank = sample_questions()
        with self.assertRaisesRegex(ValueError, "already exists"):
            create_question(bank, "q1", "Other text", "4CP0/01 June 2025", "Arrays", 3, "Easy")

    def test_empty_required_fields_rejected(self):
        with self.assertRaisesRegex(ValueError, "Question ID"):
            create_question([], "  ", "text", "P1", "Arrays", 3, "Easy")
        with self.assertRaisesRegex(ValueError, "Question text"):
            create_question([], "Q9", "", "P1", "Arrays", 3, "Easy")

    def test_invalid_difficulty_and_marks_rejected(self):
        with self.assertRaisesRegex(ValueError, "Difficulty"):
            create_question([], "Q9", "text", "P1", "Arrays", 3, "Very hard")
        with self.assertRaisesRegex(ValueError, "Maximum marks"):
            create_question([], "Q9", "text", "P1", "Arrays", 0, "Easy")

    def test_topic_spelling_reused(self):
        bank = sample_questions()
        q = create_question(bank, "Q9", "text", "P1", "arrays", 3, "Easy")
        self.assertEqual(q["topic"], "Arrays")

    def test_search_existing_topic_partial_and_case_insensitive(self):
        ids = [q["question_id"] for q in search_questions(sample_questions(), topic="ARR")]
        self.assertEqual(ids, ["Q1", "Q2", "Q3"])

    def test_search_by_difficulty_and_both(self):
        bank = sample_questions()
        self.assertEqual({q["question_id"] for q in search_questions(bank, difficulty="Easy")}, {"Q1", "Q5"})
        both = search_questions(bank, topic="arrays", difficulty="Medium")
        self.assertEqual([q["question_id"] for q in both], ["Q2"])

    def test_search_no_matches(self):
        self.assertEqual(search_questions(sample_questions(), topic="Networking"), [])


class ResultTests(unittest.TestCase):
    def setUp(self):
        self.bank = sample_questions()

    def test_record_valid_result(self):
        r = create_result(self.bank, "s001", "q2", 4, today=date(2026, 10, 2))
        self.assertEqual(r, {"student_id": "S001", "question_id": "Q2", "topic": "Arrays",
                             "score": 4, "max_marks": 6, "date": "2026-10-02"})

    def test_score_above_max_rejected(self):
        with self.assertRaisesRegex(ValueError, "greater than the maximum"):
            create_result(self.bank, "S001", "Q2", 7)

    def test_negative_and_non_numeric_score_rejected(self):
        with self.assertRaisesRegex(ValueError, "below zero"):
            create_result(self.bank, "S001", "Q2", -1)
        with self.assertRaisesRegex(ValueError, "number"):
            create_result(self.bank, "S001", "Q2", "four")

    def test_nonexistent_question_rejected(self):
        with self.assertRaisesRegex(ValueError, "No question with ID"):
            create_result(self.bank, "S001", "Q99", 1)


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.bank = sample_questions()
        self.results = [
            create_result(self.bank, "S001", "Q1", 1),  # Arrays 1/4
            create_result(self.bank, "S001", "Q2", 2),  # Arrays 2/6 -> Arrays 3/10 = 30%
            create_result(self.bank, "S001", "Q4", 4),  # Networks 4/5 = 80%
            create_result(self.bank, "S001", "Q5", 1),  # Data Rep 1/2 = 50%
            create_result(self.bank, "S002", "Q1", 4),  # another student, must not affect S001
        ]
        self.s001 = [r for r in self.results if r["student_id"] == "S001"]

    def test_percentages_correct_and_sorted_lowest_first(self):
        summary = analysis.topic_summary(self.s001)
        self.assertEqual([(row["topic"], row["attempts"], row["score"], row["max_marks"], row["percent"])
                          for row in summary],
                         [("Arrays", 2, 3, 10, 30.0),
                          ("Data Representation", 1, 1, 2, 50.0),
                          ("Networks", 1, 4, 5, 80.0)])

    def test_whole_class_combines_students(self):
        arrays = analysis.topic_summary(self.results)[0]
        self.assertEqual((arrays["topic"], arrays["score"], arrays["max_marks"]), ("Arrays", 7, 14))

    def test_below_60_is_weak(self):
        weak = analysis.weak_topics(analysis.topic_summary(self.s001))
        self.assertEqual([row["topic"] for row in weak], ["Arrays", "Data Representation"])

    def test_exactly_60_is_not_weak(self):
        results = [{"topic": "T", "score": 3, "max_marks": 5}]
        self.assertFalse(analysis.topic_summary(results)[0]["weak"])

    def test_revision_plan(self):
        plan = planning.build_revision_plan(self.bank, self.results, "s001")
        self.assertEqual([item["topic"] for item in plan["weak"]], ["Arrays", "Data Representation"])
        arrays = plan["weak"][0]
        self.assertEqual((arrays["priority"], arrays["difficulty"]), ("HIGH", "Easy"))
        self.assertEqual(arrays["questions"][0]["question_id"], "Q1")  # Easy first
        self.assertEqual(plan["strong"], ["Networks"])
        text = "\n".join(planning.format_revision_plan(plan, date(2026, 10, 2)))
        self.assertIn("30.0%", text)

    def test_revision_plan_with_no_weak_topics(self):
        results = [create_result(self.bank, "S003", "Q4", 5)]
        plan = planning.build_revision_plan(self.bank, results, "S003")
        self.assertEqual(plan["weak"], [])
        self.assertIn("No weak topics", "\n".join(planning.format_revision_plan(plan, date.today())))

    def test_revision_plan_unknown_student(self):
        self.assertIsNone(planning.build_revision_plan(self.bank, self.results, "NOBODY"))

    def test_revision_difficulty_and_priority_boundaries(self):
        self.assertEqual(planning.suggested_difficulty(39.9), "Easy")
        self.assertEqual(planning.suggested_difficulty(40), "Medium")
        self.assertEqual(planning.suggested_difficulty(59.9), "Medium")
        self.assertEqual(planning.suggested_difficulty(60), "Hard")
        self.assertEqual(planning.priority(39.9), "HIGH")
        self.assertEqual(planning.priority(40), "MEDIUM")


class PracticeSetTests(unittest.TestCase):
    def setUp(self):
        self.bank = sample_questions()

    def test_returns_requested_number_when_available(self):
        chosen = planning.build_practice_set(self.bank, "Arrays", None, 2, rng=random.Random(1))
        self.assertEqual(len(chosen), 2)
        self.assertTrue(all(q["topic"] == "Arrays" for q in chosen))

    def test_never_exceeds_available(self):
        chosen = planning.build_practice_set(self.bank, "Arrays", "Medium", 10)
        self.assertEqual([q["question_id"] for q in chosen], ["Q2"])

    def test_no_matches(self):
        self.assertEqual(planning.build_practice_set(self.bank, "Networks", "Hard", 3), [])

    def test_unattempted_questions_first_for_student(self):
        results = [create_result(self.bank, "S001", "Q1", 1), create_result(self.bank, "S001", "Q2", 1)]
        for seed in range(10):
            chosen = planning.build_practice_set(self.bank, "Arrays", None, 1, results, "s001",
                                                 rng=random.Random(seed))
            self.assertEqual(chosen[0]["question_id"], "Q3")

    def test_invalid_count_rejected(self):
        with self.assertRaises(ValueError):
            planning.build_practice_set(self.bank, "Arrays", None, 0)


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_dir = os.path.join(self.tmp.name, "data")

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_files_are_created(self):
        DataStore(self.data_dir)
        for name in ("questions.json", "results.json"):
            with open(os.path.join(self.data_dir, name), encoding="utf-8") as f:
                self.assertEqual(json.load(f), [])

    def test_data_survives_restart(self):
        store = DataStore(self.data_dir)
        store.questions.extend(sample_questions())
        store.save_questions()
        store.results.append(create_result(store.questions, "S001", "Q1", 3))
        store.save_results()

        reopened = DataStore(self.data_dir)
        self.assertEqual(len(reopened.questions), 5)
        self.assertEqual(reopened.results[0]["student_id"], "S001")

    def test_corrupt_file_is_set_aside(self):
        os.makedirs(self.data_dir)
        with open(os.path.join(self.data_dir, "results.json"), "w") as f:
            f.write("{not valid json")
        store = DataStore(self.data_dir)
        self.assertEqual(store.results, [])
        self.assertTrue(os.path.exists(os.path.join(self.data_dir, "results.json.corrupt")))
        self.assertTrue(store.warnings)

    def test_incomplete_records_ignored(self):
        os.makedirs(self.data_dir)
        with open(os.path.join(self.data_dir, "questions.json"), "w") as f:
            json.dump([{"question_id": "Q1"}, sample_questions()[0]], f)
        store = DataStore(self.data_dir)
        self.assertEqual(len(store.questions), 1)
        self.assertTrue(store.warnings)


class InputTests(unittest.TestCase):
    def test_text_and_optional_text(self):
        with patch("builtins.input", side_effect=["  answer  ", "  optional  "]):
            self.assertEqual(inputs.get_text("Text: "), "answer")
            self.assertEqual(inputs.get_optional_text("Optional: "), "optional")

    def test_text_rejects_empty_value(self):
        with patch("builtins.input", side_effect=["", "  ", "value"]), patch("builtins.print") as output:
            self.assertEqual(inputs.get_text("Text: "), "value")
        self.assertEqual(output.call_count, 2)

    def test_integer_retries_until_in_range(self):
        with patch("builtins.input", side_effect=["x", "0", "11", "5"]), patch("builtins.print") as output:
            self.assertEqual(inputs.get_int("Number: ", 1, 10), 5)
        self.assertEqual(output.call_count, 3)

    def test_choice_accepts_number_and_name(self):
        with patch("builtins.input", side_effect=["0", "2"]):
            with patch("builtins.print"):
                self.assertEqual(inputs.get_choice("Choice: ", ["Easy", "Hard"]), "Hard")
        with patch("builtins.input", side_effect=["medium"]):
            with patch("builtins.print"):
                self.assertEqual(inputs.get_choice("Choice: ", ["Easy", "Medium"]), "Medium")

    def test_confirm_accepts_yes_no_and_retries(self):
        with patch("builtins.input", side_effect=["maybe", "yes", "no"]), patch("builtins.print") as output:
            self.assertTrue(inputs.confirm("Continue?"))
            self.assertFalse(inputs.confirm("Continue?"))
        self.assertEqual(output.call_count, 1)


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = DataStore(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_empty_store_handlers(self):
        with patch("builtins.print"):
            app.view_question_bank(self.store)
            app.search_question_bank(self.store)
            app.record_result(self.store)
            app.analyse_performance(self.store)
            app.generate_revision_plan(self.store)
            app.generate_practice_set(self.store)

    def test_main_menu_covers_handlers_and_persistence(self):
        values = [
            "1", "Q1", "Define an array.", "P1", "Arrays", "4", "1", "",
            "2", "",
            "3", "2", "1", "",
            "3", "3", "Arrays", "2", "",
            "4", "S001", "Q1", "3", "",
            "5", "1", "S001", "",
            "5", "2", "",
            "6", "S001", "n", "",
            "7", "S001", "1", "4", "1", "n", "",
            "0",
        ]
        with patch.dict(os.environ, {"EXAMPILOT_DATA_DIR": self.tmp.name}), \
                patch("builtins.input", side_effect=values), \
                patch("builtins.print"):
            self.assertEqual(app.main(), 0)
        self.assertEqual(len(DataStore(self.tmp.name).questions), 1)

    def test_save_helpers_cover_success_and_failure(self):
        records = []
        record = {"question_id": "Q1"}
        self.assertTrue(app.add_and_save(records, record, lambda: None))
        self.assertEqual(records, [record])

        def fail_save():
            raise StorageError("disk full")

        with patch("builtins.print"):
            self.assertFalse(app.add_and_save(records, {"question_id": "Q2"}, fail_save))
        self.assertEqual(len(records), 1)

        with patch("exampilot.app.confirm", return_value=True), \
                patch.object(self.store, "save_text", return_value="saved.txt"), \
                patch("builtins.print") as output:
            app.offer_to_save(self.store, "plan.txt", ["line"])
        self.assertIn("Saved to saved.txt", output.call_args[0][0])

        with patch("exampilot.app.confirm", return_value=True), \
                patch.object(self.store, "save_text", side_effect=StorageError("disk full")), \
                patch("builtins.print"):
            app.offer_to_save(self.store, "plan.txt", ["line"])

    def test_main_handles_invalid_action(self):
        with patch.dict(os.environ, {"EXAMPILOT_DATA_DIR": self.tmp.name}), \
                patch("builtins.input", side_effect=["9", "2", "", "0"]), \
                patch("builtins.print"):
            self.assertEqual(app.main(), 0)

    def test_main_reports_storage_and_action_errors(self):
        with patch("exampilot.app.DataStore", side_effect=StorageError("cannot open")), \
                patch("builtins.print"):
            self.assertEqual(app.main(), 1)

        def broken_action(_store):
            raise RuntimeError("broken action")

        with patch.dict(app.ACTIONS, {"x": broken_action}), \
                patch.dict(os.environ, {"EXAMPILOT_DATA_DIR": self.tmp.name}), \
                patch("builtins.input", side_effect=["x", "", "0"]), \
                patch("builtins.print"):
            self.assertEqual(app.main(), 0)

    def test_run_handles_end_of_input(self):
        with patch("exampilot.app.main", side_effect=EOFError), patch("builtins.print"):
            self.assertEqual(app.run(), 0)


class EndToEndTests(unittest.TestCase):
    """Drive the real menu with typed input, including invalid input."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_dir = os.path.join(self.tmp.name, "data")

    def tearDown(self):
        self.tmp.cleanup()

    def test_full_session_with_invalid_input_and_restart(self):
        code, out = run_app(self.data_dir, [
            "9",                                                     # invalid menu choice
            "1", "", "Q1", "", "Define an array.", "4CP0/01 June 2023", "Arrays",  # empty ID and text re-asked
            "abc", "0", "4", "5", "1", "",                           # bad marks, bad difficulty
            "1", "q1", "Q2", "Write a linear search.", "4CP0/01 June 2023", "arrays", "6", "2", "",  # duplicate ID
            "3", "1", "Networking", "",                              # search with no results
            "3", "1", "arr", "",                                     # search with results
            "4", "s001", "Q99", "Q1", "9", "1", "",                  # unknown question, score too high
            "4", "S001", "Q2", "2", "",
            "5", "1", "S001", "",
            "7", "S001", "1", "4", "5", "n", "",                     # practice set, ask for 5
            "6", "S001", "n", "",
            "0",
        ])
        self.assertEqual(code, 0)
        self.assertIn("Invalid choice", out)
        self.assertIn("This field is required", out)
        self.assertIn("Please enter a whole number", out)
        self.assertIn("already exists", out)
        self.assertIn("No questions found for topic 'Networking'", out)
        self.assertIn("No question with ID 'Q99' exists", out)
        self.assertIn("no greater than 4", out)
        self.assertIn("Arrays                          2       3     10     30.0%  WEAK", out)
        self.assertIn("Only 2 matching question(s) are available", out)
        self.assertIn("Revision plan for S001", out)
        self.assertNotIn("Traceback", out)

        # Restart: the data entered above must still be there.
        code, out = run_app(self.data_dir, ["2", "", "0"])
        self.assertIn("[Q1] Arrays", out)
        self.assertIn("[Q2] Arrays", out)
        self.assertIn("2 question(s) shown.", out)

    def test_empty_bank_messages(self):
        code, out = run_app(self.data_dir, ["2", "", "4", "", "5", "", "7", "", "0"])
        self.assertEqual(code, 0)
        self.assertIn("The question bank is empty", out)
        self.assertIn("No results recorded yet", out)
        self.assertNotIn("Traceback", out)

    def test_input_ending_early_exits_cleanly(self):
        code, out = run_app(self.data_dir, ["1", "Q1"])
        self.assertEqual(code, 0)
        self.assertNotIn("Traceback", out)


if __name__ == "__main__":
    unittest.main()

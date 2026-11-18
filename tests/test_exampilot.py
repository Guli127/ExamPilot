"""Tests for ExamPilot, following the evaluation plan in specification.md section 10.

Run from the project folder:  python -m unittest discover tests -v
"""

import io
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from unittest.mock import patch

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)

from exampilot import analysis, app, planning  # noqa: E402
from exampilot.app import add_and_save, class_status_message, print_class_summary  # noqa: E402
from exampilot.inputs import confirm, get_choice, get_int, get_text  # noqa: E402
from exampilot.questions import create_question, find_question, search_questions  # noqa: E402
from exampilot.results import create_result, import_results_csv  # noqa: E402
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
        with self.assertRaisesRegex(ValueError, "Paper ID"):
            create_question([], "Q9", "text", "", "Arrays", 3, "Easy")
        with self.assertRaisesRegex(ValueError, "Topic"):
            create_question([], "Q9", "text", "P1", "", 3, "Easy")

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


class InputTests(unittest.TestCase):
    def test_get_text_reprompts_for_blank_value(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["  ", " Arrays "]), redirect_stdout(output):
            value = get_text("Topic: ")

        self.assertEqual(value, "Arrays")
        self.assertIn("This field is required", output.getvalue())

    def test_get_int_reprompts_for_non_integer_and_out_of_range_values(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["abc", "0", "11", "10"]), redirect_stdout(output):
            value = get_int("Marks: ", minimum=1, maximum=10)

        self.assertEqual(value, 10)
        self.assertIn("Please enter a whole number", output.getvalue())
        self.assertIn("at least 1", output.getvalue())
        self.assertIn("no greater than 10", output.getvalue())

    def test_get_choice_accepts_case_insensitive_name_after_invalid_choice(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["4", "mEdIuM"]), redirect_stdout(output):
            value = get_choice("Difficulty: ", ["Easy", "Medium", "Hard"])

        self.assertEqual(value, "Medium")
        self.assertIn("Invalid choice", output.getvalue())

    def test_confirm_reprompts_until_yes_or_no(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["perhaps", " YES ", "n"]), redirect_stdout(output):
            self.assertTrue(confirm("Save?"))
            self.assertFalse(confirm("Save?"))

        self.assertIn("Please type y or n", output.getvalue())


class AddAndSaveTests(unittest.TestCase):
    def test_successful_save_keeps_record(self):
        records = []
        record = {"question_id": "Q1"}
        saved = []

        self.assertTrue(add_and_save(records, record, lambda: saved.append(True)))
        self.assertEqual(records, [record])
        self.assertEqual(saved, [True])

    def test_failed_save_rolls_back_record(self):
        records = []
        output = io.StringIO()
        record = {"question_id": "Q1"}

        def fail_save():
            raise StorageError("disk full")

        with redirect_stdout(output):
            saved = add_and_save(records, record, fail_save)

        self.assertFalse(saved)
        self.assertEqual(records, [])
        self.assertIn("disk full", output.getvalue())
        self.assertIn("Nothing was saved", output.getvalue())


class AppHandlerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = DataStore(self.tmp.name)
        self.store.questions.extend(sample_questions())
        self.store.save_questions()

    def tearDown(self):
        self.tmp.cleanup()

    def test_question_bank_and_search_handlers(self):
        with patch("builtins.print"):
            app.view_question_bank(self.store)
        with patch("builtins.input", side_effect=["1", "Arrays"]), patch("builtins.print"):
            app.search_question_bank(self.store)
        with patch("builtins.input", side_effect=["2", "Medium"]), patch("builtins.print"):
            app.search_question_bank(self.store)
        with patch("builtins.input", side_effect=["3", "Arrays", "Easy"]), patch("builtins.print"):
            app.search_question_bank(self.store)

    def test_add_and_record_result_handlers(self):
        add_inputs = ["Q6", "Explain binary.", "P2", "Data Representation", "3", "1"]
        with patch("builtins.input", side_effect=add_inputs), patch("builtins.print"):
            app.add_question(self.store)
        self.assertIsNotNone(find_question(self.store.questions, "Q6"))

        result_inputs = ["S001", "Q6", "2", "2026/10/01", "2026-10-01"]
        with patch("builtins.input", side_effect=result_inputs), patch("builtins.print"):
            app.record_result(self.store)
        self.assertEqual(self.store.results[0]["date"], "2026-10-01")

    def test_import_results_handler_and_save_failure(self):
        csv_path = os.path.join(self.tmp.name, "results.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as csv_file:
            csv_file.write("student_id,question_id,score,date\nS001,Q1,2,2026-10-01\n")

        with patch("builtins.input", return_value=csv_path), patch("builtins.print"):
            app.import_results(self.store)
        self.assertEqual(len(self.store.results), 1)

        self.store.results.clear()
        with patch("exampilot.app.import_results_csv", return_value=(1, [])), \
                patch.object(self.store, "save_results", side_effect=StorageError("disk full")), \
                patch("builtins.input", return_value=csv_path), patch("builtins.print"):
            app.import_results(self.store)
        self.assertEqual(self.store.results, [])

    def test_delete_question_handler_branches(self):
        with patch("builtins.input", return_value="missing"), patch("builtins.print"):
            app.delete_question(self.store)
        with patch("builtins.input", return_value="Q1"), patch("builtins.print"):
            app.delete_question(self.store)

        self.store.results.append(create_result(self.store.questions, "S001", "Q2", 1))
        with patch("builtins.input", return_value="Q2"), patch("builtins.print"):
            app.delete_question(self.store)

        with patch("builtins.input", side_effect=["Q3", "no"]), patch("builtins.print"):
            app.delete_question(self.store)
        with patch("builtins.input", side_effect=["Q3", "yes"]), patch("builtins.print"):
            app.delete_question(self.store)
        self.assertIsNone(find_question(self.store.questions, "Q3"))

    def test_edit_question_handler_with_and_without_results(self):
        with patch("builtins.input", side_effect=["missing"]), patch("builtins.print"):
            app.edit_question(self.store)

        with patch("builtins.input", side_effect=[
                "Q4", "Updated text", "P3", "Networks 2", "7", "3"]), \
                patch("builtins.print"):
            app.edit_question(self.store)
        edited = find_question(self.store.questions, "Q4")
        self.assertEqual((edited["question_text"], edited["max_marks"], edited["difficulty"]),
                         ("Updated text", 7, "Hard"))

        self.store.results.append(create_result(self.store.questions, "S001", "Q4", 2))
        with patch("builtins.input", side_effect=["Q4", "", "", "2"]), patch("builtins.print"):
            app.edit_question(self.store)

    def test_analysis_revision_and_practice_handlers(self):
        self.store.results.append(create_result(self.store.questions, "S001", "Q1", 1))
        with patch("builtins.input", side_effect=["1", "S001"]), patch("builtins.print"):
            app.analyse_performance(self.store)
        with patch("builtins.input", side_effect=["2"]), patch("builtins.print"):
            app.analyse_performance(self.store)
        with patch("builtins.input", side_effect=["S001", "n"]), patch("builtins.print"):
            app.generate_revision_plan(self.store)

        practice_inputs = ["S001", "Arrays", "Any difficulty", "2"]
        with patch("builtins.input", side_effect=practice_inputs), \
                patch("exampilot.app.confirm", return_value=False), \
                patch("builtins.print"):
            app.generate_practice_set(self.store)

    def test_main_and_run_error_paths(self):
        with patch("exampilot.app.DataStore", side_effect=StorageError("unavailable")), \
                patch("builtins.print"):
            self.assertEqual(app.main(), 1)
        with patch("exampilot.app.main", side_effect=EOFError), patch("builtins.print"):
            self.assertEqual(app.run(), 0)

    def test_empty_handlers_and_missing_student_paths(self):
        empty = DataStore(os.path.join(self.tmp.name, "empty"))
        with patch("builtins.print"):
            app.view_question_bank(empty)
            app.search_question_bank(empty)
            app.record_result(empty)
            app.analyse_performance(empty)
            app.generate_revision_plan(empty)
            app.generate_practice_set(empty)

        with patch("builtins.input", return_value="NOBODY"), patch("builtins.print"):
            self.assertIsNone(app.choose_student(self.store.results))
            app.generate_revision_plan(self.store)

    def test_save_and_add_error_paths(self):
        with patch("exampilot.app.confirm", return_value=True), \
                patch.object(self.store, "save_text", side_effect=StorageError("disk full")), \
                patch("builtins.print"):
            app.offer_to_save(self.store, "plan.txt", ["line"])

        with patch("exampilot.app.confirm", return_value=False), \
                patch("builtins.print"):
            app.offer_to_save(self.store, "plan.txt", ["line"])

        with patch.object(self.store, "save_questions", side_effect=StorageError("disk full")), \
                patch("builtins.input", side_effect=["Q7", "Text", "P1", "Arrays", "2", "1"]), \
                patch("builtins.print"):
            app.add_question(self.store)
        self.assertIsNone(find_question(self.store.questions, "Q7"))

    def test_delete_and_edit_restore_or_validation_errors(self):
        with patch.object(self.store, "save_questions", side_effect=OSError("read-only")), \
                patch("builtins.input", side_effect=["Q1", "yes"]), patch("builtins.print"):
            app.delete_question(self.store)
        self.assertIsNotNone(find_question(self.store.questions, "Q1"))

        with patch("builtins.input", side_effect=["Q2", "Text", "P2", "bad", "0", "9"]), \
                patch("builtins.print"):
            app.edit_question(self.store)
        question = find_question(self.store.questions, "Q2")
        self.assertEqual(question["max_marks"], 6)

    def test_main_handles_action_exception_and_keyboard_interrupt(self):
        def broken(_store):
            raise RuntimeError("broken")

        with patch.dict(app.ACTIONS, {"x": broken}), \
                patch("builtins.input", side_effect=["x", "", "0"]), \
                patch("builtins.print"):
            self.assertEqual(app.main(), 0)

        with patch.dict(app.ACTIONS, {"x": lambda _store: (_ for _ in ()).throw(KeyboardInterrupt)}), \
                patch("builtins.input", side_effect=["x", "", "0"]), \
                patch("builtins.print"):
            self.assertEqual(app.main(), 0)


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

    def test_custom_date_is_strictly_validated_and_normalised(self):
        result = create_result(self.bank, "S001", "Q1", 1, record_date="2026-10-08")
        self.assertEqual(result["date"], "2026-10-08")
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            create_result(self.bank, "S001", "Q1", 1, record_date="08/10/2026")
        with self.assertRaisesRegex(ValueError, "valid calendar date"):
            create_result(self.bank, "S001", "Q1", 1, record_date="2026-02-30")

    def test_future_date_is_rejected_for_manual_result(self):
        future = (date.today() + timedelta(days=1)).isoformat()
        with self.assertRaisesRegex(ValueError, "Date cannot be in the future."):
            create_result(self.bank, "S001", "Q1", 1, record_date=future)

    def test_csv_import_skips_invalid_rows_and_defaults_date(self):
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         delete=False, suffix=".csv") as csv_file:
            csv_file.write("student_id,question_id,score,date\n")
            csv_file.write("S001,Q1,2,2026-10-08\n")
            csv_file.write("S002,Q99,1,2026-10-08\n")
            csv_file.write("S003,Q1,-1,2026-10-08\n")
            csv_file.write("S004,Q1,1,\n")
            path = csv_file.name
        try:
            results = []
            count, warnings = import_results_csv(self.bank, results, path)
            self.assertEqual(count, 2)
            self.assertEqual(len(warnings), 2)
            self.assertEqual(results[0]["date"], "2026-10-08")
            self.assertRegex(results[1]["date"], r"^\d{4}-\d{2}-\d{2}$")
        finally:
            os.unlink(path)

    def test_csv_import_rejects_future_date_and_decimal_score(self):
        future = (date.today() + timedelta(days=1)).isoformat()
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         delete=False, suffix=".csv") as csv_file:
            csv_file.write("student_id,question_id,score,date\n")
            csv_file.write(f"S001,Q1,1,{future}\n")
            csv_file.write("S002,Q1,1.5,2026-10-08\n")
            path = csv_file.name
        try:
            results = []
            count, warnings = import_results_csv(self.bank, results, path)
            self.assertEqual(count, 0)
            self.assertEqual(results, [])
            self.assertIn("Date cannot be in the future.", "\n".join(warnings))
            self.assertIn("Score must be a whole number.", "\n".join(warnings))
        finally:
            os.unlink(path)

    def test_csv_import_reports_non_utf8_file(self):
        with tempfile.NamedTemporaryFile(mode="wb", delete=False, suffix=".csv") as csv_file:
            csv_file.write(b"student_id,question_id,score,date\n")
            csv_file.write(b"S001,Q1,1,\xff\n")
            path = csv_file.name
        try:
            count, warnings = import_results_csv(self.bank, [], path)
            self.assertEqual(count, 0)
            self.assertEqual(
                warnings,
                ["Could not read the file. Please save it in Excel as CSV UTF-8."],
            )
        finally:
            os.unlink(path)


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
        # Easy and Medium are already done, so redo Easy before the new Hard question.
        self.assertEqual([q["question_id"] for q in arrays["questions"]], ["Q1", "Q2", "Q3"])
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

    def test_new_question_at_suggested_level_comes_first(self):
        bank = sample_questions()
        bank.append(create_question(bank, "Q6", "State what an array index starts at.",
                                    "4CP0/01 June 2025", "Arrays", 2, "Easy"))
        results = [
            create_result(bank, "S001", "Q1", 1),  # attempted Easy
            create_result(bank, "S001", "Q2", 1),  # attempted Medium; Arrays 2/10 = 20%
        ]
        plan = planning.build_revision_plan(bank, results, "S001")
        ids = [q["question_id"] for q in plan["weak"][0]["questions"]]
        self.assertEqual(plan["weak"][0]["difficulty"], "Easy")
        self.assertEqual(ids, ["Q6", "Q1", "Q2"])

    def test_class_counts_students_below_60_on_each_topic(self):
        rows = {row["topic"]: row for row in analysis.class_topic_summary(self.results)}
        # S001 is 30% on Arrays; S002 is 4/4. Pooled 7/14 is still below 60%.
        self.assertEqual((rows["Arrays"]["students"], rows["Arrays"]["weak_students"]), (2, 1))
        self.assertTrue(rows["Arrays"]["weak"])
        self.assertEqual(rows["Data Representation"]["weak_students"], 1)
        self.assertEqual((rows["Networks"]["students"], rows["Networks"]["weak_students"]), (1, 0))

    def test_exactly_60_for_one_student_is_not_a_weak_student(self):
        results = [
            {"student_id": "S001", "topic": "Arrays", "score": 3, "max_marks": 5},
            {"student_id": "S002", "topic": "Arrays", "score": 1, "max_marks": 4},
        ]
        row = analysis.class_topic_summary(results)[0]
        self.assertEqual((row["students"], row["weak_students"]), (2, 1))

    def test_pooled_percentage_can_hide_a_weak_student(self):
        results = [
            {"student_id": "S001", "topic": "Networks", "score": 1, "max_marks": 2},
            {"student_id": "S002", "topic": "Networks", "score": 9, "max_marks": 10},
            {"student_id": "S003", "topic": "Networks", "score": 9, "max_marks": 10},
        ]
        row = analysis.class_topic_summary(results)[0]
        self.assertGreaterEqual(row["percent"], analysis.WEAK_THRESHOLD)
        self.assertFalse(row["weak"])
        self.assertEqual((row["students"], row["weak_students"]), (3, 1))

    def test_latest_attempt_is_the_current_score(self):
        older = create_result(self.bank, "S001", "Q1", 1, today=date(2026, 10, 1))
        newer = create_result(self.bank, "S001", "Q1", 4, today=date(2026, 10, 2))
        recorded = [older, newer]
        summary = analysis.topic_summary(recorded)
        self.assertEqual((summary[0]["score"], summary[0]["max_marks"], summary[0]["attempts"]), (4, 4, 1))
        self.assertFalse(summary[0]["weak"])
        self.assertEqual(len(recorded), 2)

    def test_same_date_keeps_the_later_row(self):
        first = create_result(self.bank, "S001", "Q1", 1, today=date(2026, 10, 1))
        second = create_result(self.bank, "S001", "Q1", 4, today=date(2026, 10, 1))
        self.assertEqual(analysis.topic_summary([first, second])[0]["score"], 4)
        self.assertEqual(analysis.topic_summary([second, first])[0]["score"], 1)

    def test_class_count_uses_the_latest_attempt(self):
        results = [
            create_result(self.bank, "S001", "Q4", 1, today=date(2026, 10, 1)),
            create_result(self.bank, "S001", "Q4", 5, today=date(2026, 10, 2)),
        ]
        row = analysis.class_topic_summary(results)[0]
        self.assertEqual((row["score"], row["weak_students"]), (5, 0))

    def test_class_summary_with_no_results(self):
        self.assertEqual(analysis.class_topic_summary([]), [])

    def test_class_average_message_does_not_hide_weak_students(self):
        hidden = analysis.class_topic_summary([
            {"student_id": "S001", "topic": "Networks", "score": 1, "max_marks": 2},
            {"student_id": "S002", "topic": "Networks", "score": 9, "max_marks": 10},
            {"student_id": "S003", "topic": "Networks", "score": 9, "max_marks": 10},
        ])
        text = class_status_message(hidden)
        self.assertIn("class average is at or above 60%", text)
        self.assertNotIn("No weak topics", text)

        clear = analysis.class_topic_summary([
            create_result(self.bank, "S001", "Q4", 5),
        ])
        self.assertIn("No weak topics", class_status_message(clear))

    def test_class_table_shows_how_many_students_are_weak(self):
        summary = analysis.class_topic_summary(self.results)
        output = io.StringIO()
        with redirect_stdout(output):
            print_class_summary(summary)
        text = output.getvalue()
        self.assertIn("Weak students", text)
        self.assertIn("1/2", text)  # Arrays: S001 is weak, S002 is not
        self.assertIn("0/1", text)  # Networks: S001 is at 80%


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

    def test_practice_set_steps_up_after_suggested_level_is_used(self):
        bank = sample_questions()
        bank.append(create_question(bank, "Q6", "State what an array index starts at.",
                                    "4CP0/01 June 2025", "Arrays", 2, "Easy"))
        results = [
            create_result(bank, "S001", "Q1", 1),
            create_result(bank, "S001", "Q2", 1),  # Arrays 2/10 = 20% -> Easy
        ]
        chosen = planning.build_practice_set(bank, "Arrays", None, 2, results, "S001")
        self.assertEqual([q["question_id"] for q in chosen], ["Q6", "Q1"])

    def test_unattempted_questions_first_for_student(self):
        results = [create_result(self.bank, "S001", "Q1", 1), create_result(self.bank, "S001", "Q2", 1)]
        chosen = planning.build_practice_set(self.bank, "Arrays", None, 1, results, "s001")
        self.assertEqual(chosen[0]["question_id"], "Q1")

    def test_invalid_count_rejected(self):
        with self.assertRaises(ValueError):
            planning.build_practice_set(self.bank, "Arrays", None, 0)

    def test_practice_format_and_unknown_preferred_level(self):
        chosen = [self.bank[0]]
        lines = planning.format_practice_set(
            chosen, "Arrays", None, date(2026, 10, 2), "S001", {"q1"}
        )
        self.assertIn("(already attempted)", "\n".join(lines))
        ranked = planning.rank_for_student(self.bank, set(), "Unknown")
        self.assertEqual(len(ranked), len(self.bank))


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

    def test_invalid_result_dates_are_ignored(self):
        os.makedirs(self.data_dir)
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([], f)
        with open(os.path.join(self.data_dir, "results.json"), "w", encoding="utf-8") as f:
            json.dump([{"student_id": "S1", "question_id": "Q1", "topic": "T",
                        "score": 1, "max_marks": 2, "date": "01/10/2026"}], f)
        store = DataStore(self.data_dir)
        self.assertEqual(store.results, [])
        self.assertTrue(store.warnings)

    def test_records_with_boolean_numeric_fields_are_ignored(self):
        os.makedirs(self.data_dir)
        question = sample_questions()[0]
        question["max_marks"] = True
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([question, sample_questions()[1]], f)

        store = DataStore(self.data_dir)

        self.assertEqual([record["question_id"] for record in store.questions], ["Q2"])
        self.assertTrue(any("1 invalid or incomplete record" in warning
                            for warning in store.warnings))

    def test_future_result_records_are_ignored(self):
        os.makedirs(self.data_dir)
        question = sample_questions()[0]
        future = (date.today() + timedelta(days=1)).isoformat()
        result = {
            "student_id": "S001", "question_id": question["question_id"],
            "topic": question["topic"], "score": 1,
            "max_marks": question["max_marks"], "date": future,
        }
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([question], f)
        with open(os.path.join(self.data_dir, "results.json"), "w", encoding="utf-8") as f:
            json.dump([result], f)

        store = DataStore(self.data_dir)

        self.assertEqual(store.results, [])
        self.assertTrue(store.warnings)

    def test_invalid_question_semantics_are_ignored(self):
        os.makedirs(self.data_dir)
        valid = sample_questions()[0]
        bad_difficulty = dict(sample_questions()[1])
        bad_difficulty["difficulty"] = "Invalid"
        bad_marks = dict(sample_questions()[2])
        bad_marks["max_marks"] = 0
        blank_topic = dict(sample_questions()[3])
        blank_topic["topic"] = "  "
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([valid, bad_difficulty, bad_marks, blank_topic], f)

        store = DataStore(self.data_dir)

        self.assertEqual([record["question_id"] for record in store.questions], ["Q1"])
        self.assertTrue(any("3 invalid or incomplete record" in warning
                            for warning in store.warnings))

    def test_non_integer_result_records_are_ignored(self):
        os.makedirs(self.data_dir)
        question = sample_questions()[0]
        valid = {
            "student_id": "S001", "question_id": "Q1", "topic": "Arrays",
            "score": 1, "max_marks": 4, "date": date.today().isoformat(),
        }
        decimal_score = dict(valid)
        decimal_score["score"] = 1.5
        decimal_marks = dict(valid)
        decimal_marks["max_marks"] = 4.0
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([question], f)
        with open(os.path.join(self.data_dir, "results.json"), "w", encoding="utf-8") as f:
            json.dump([valid, decimal_score, decimal_marks], f)

        store = DataStore(self.data_dir)

        self.assertEqual(store.results, [valid])
        self.assertTrue(any("2 invalid or incomplete record" in warning
                            for warning in store.warnings))

    def test_result_out_of_range_records_are_ignored(self):
        os.makedirs(self.data_dir)
        question = sample_questions()[0]
        too_high = {
            "student_id": "S001", "question_id": "Q1", "topic": "Arrays",
            "score": 5, "max_marks": 4, "date": date.today().isoformat(),
        }
        negative = dict(too_high)
        negative["score"] = -1
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([question], f)
        with open(os.path.join(self.data_dir, "results.json"), "w", encoding="utf-8") as f:
            json.dump([too_high, negative], f)

        store = DataStore(self.data_dir)

        self.assertEqual(store.results, [])
        self.assertTrue(any("2 invalid or incomplete record" in warning
                            for warning in store.warnings))

    def test_result_for_missing_question_is_ignored(self):
        os.makedirs(self.data_dir)
        question = sample_questions()[0]
        result = {
            "student_id": "S001", "question_id": "Q99", "topic": "Arrays",
            "score": 1, "max_marks": 4, "date": date.today().isoformat(),
        }
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([question], f)
        with open(os.path.join(self.data_dir, "results.json"), "w", encoding="utf-8") as f:
            json.dump([result], f)

        store = DataStore(self.data_dir)

        self.assertEqual(store.results, [])
        self.assertTrue(store.warnings)

    def test_result_question_metadata_mismatch_is_ignored(self):
        os.makedirs(self.data_dir)
        question = sample_questions()[0]
        wrong_topic = {
            "student_id": "S001", "question_id": "Q1", "topic": "Networks",
            "score": 1, "max_marks": 4, "date": date.today().isoformat(),
        }
        wrong_marks = dict(wrong_topic)
        wrong_marks["topic"] = "Arrays"
        wrong_marks["max_marks"] = 6
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([question], f)
        with open(os.path.join(self.data_dir, "results.json"), "w", encoding="utf-8") as f:
            json.dump([wrong_topic, wrong_marks], f)

        store = DataStore(self.data_dir)

        self.assertEqual(store.results, [])
        self.assertTrue(any("2 invalid or incomplete record" in warning
                            for warning in store.warnings))

    def test_duplicate_question_ids_are_handled(self):
        os.makedirs(self.data_dir)
        first = sample_questions()[0]
        duplicate = dict(first)
        duplicate["question_id"] = "q1"
        duplicate["question_text"] = "This duplicate should be ignored."
        second = sample_questions()[1]
        with open(os.path.join(self.data_dir, "questions.json"), "w", encoding="utf-8") as f:
            json.dump([first, duplicate, second], f)

        store = DataStore(self.data_dir)

        self.assertEqual([record["question_id"] for record in store.questions], ["Q1", "Q2"])
        self.assertEqual(store.questions[0]["question_text"], first["question_text"])
        self.assertTrue(store.warnings)

    def test_save_text_sanitizes_filename_and_writes_lines(self):
        store = DataStore(self.data_dir)

        saved_path = store.save_text("..\\outside.txt", ["First line", "Second line"])

        self.assertEqual(os.path.dirname(os.path.abspath(saved_path)), os.path.abspath(self.data_dir))
        with open(saved_path, encoding="utf-8") as f:
            self.assertEqual(f.read(), "First line\nSecond line\n")

    def test_storage_reports_creation_and_save_errors(self):
        blocked = os.path.join(self.tmp.name, "blocked")
        with open(blocked, "w", encoding="utf-8") as f:
            f.write("not a directory")
        with self.assertRaises(StorageError):
            DataStore(blocked)

        store = DataStore(self.data_dir)
        store.data_dir = blocked
        with self.assertRaises(StorageError):
            store.save_text("output.txt", ["line"])

    def test_csv_import_reports_header_and_file_errors(self):
        bad_header = os.path.join(self.tmp.name, "bad.csv")
        with open(bad_header, "w", encoding="utf-8") as f:
            f.write("wrong,header\n")
        count, warnings = import_results_csv(sample_questions(), [], bad_header)
        self.assertEqual(count, 0)
        self.assertIn("CSV header must be", warnings[0])

        count, warnings = import_results_csv(sample_questions(), [], os.path.join(self.tmp.name, "missing.csv"))
        self.assertEqual(count, 0)
        self.assertIn("could not read CSV file", warnings[0])


class EndToEndTests(unittest.TestCase):
    """Drive the real menu with typed input, including invalid input."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_dir = os.path.join(self.tmp.name, "data")

    def tearDown(self):
        self.tmp.cleanup()

    def test_full_session_with_invalid_input_and_restart(self):
        code, out = run_app(self.data_dir, [
            "99",                                                     # invalid menu choice
            "1", "", "Q1", "", "Define an array.", "4CP0/01 June 2023", "Arrays",  # empty ID and text re-asked
            "abc", "0", "4", "5", "1", "",                           # bad marks, bad difficulty
            "1", "q1", "Q2", "Write a linear search.", "4CP0/01 June 2023", "arrays", "6", "2", "",  # duplicate ID
            "3", "1", "Networking", "",                              # search with no results
            "3", "1", "arr", "",                                     # search with results
            "4", "s001", "Q99", "Q1", "9", "1", "", "",                    # unknown question, score too high
            "4", "S001", "Q2", "2", "", "",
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

class TestDeleteEdit(unittest.TestCase):

    def setUp(self):
        # 用临时文件夹，不碰项目里真正的 data/ 数据
        self.tmp = tempfile.TemporaryDirectory()
        self.store = DataStore(os.path.join(self.tmp.name, "data"))
        # 添加一道测试题目
        self.test_q = {
            "question_id": "TEST_Q1",
            "question_text": "What is 1+1?",
            "paper_id": "TestPaper",
            "topic": "Math",
            "max_marks": 10,
            "difficulty": "Easy"
        }
        self.store.questions.append(self.test_q)
        self.store.save_questions()

    def tearDown(self):
        self.tmp.cleanup()

    def add_result(self):
        self.store.results.append({
            "student_id": "STU001",
            "question_id": "TEST_Q1",
            "topic": "Math",
            "score": 8,
            "max_marks": 10,
            "date": "2026-11-06"
        })
        self.store.save_results()

    def test_edit_valid(self):
        """正常编辑：改题干和难度"""
        from exampilot.app import edit_question
        # 模拟用户输入：QID -> 新题干 -> 回车保持试卷 -> 回车保持主题 -> 回车保持满分 -> 选2 Medium
        inputs = ["TEST_Q1", "What is 2+2?", "", "", "", "2"]
        with patch('builtins.input', side_effect=inputs):
            edit_question(self.store)
        q = find_question(self.store.questions, "TEST_Q1")
        self.assertEqual(q["question_text"], "What is 2+2?")
        self.assertEqual(q["difficulty"], "Medium")

    def test_edit_invalid_marks(self):
        """无效满分输入，应该保持不变"""
        from exampilot.app import edit_question
        inputs = ["TEST_Q1", "", "", "", "-5", ""]  # -5无效，然后回车跳过难度
        with patch('builtins.input', side_effect=inputs):
            edit_question(self.store)
        q = find_question(self.store.questions, "TEST_Q1")
        self.assertEqual(q["max_marks"], 10)

    def test_delete_no_results(self):
        """无成绩时正常删除"""
        from exampilot.app import delete_question
        inputs = ["TEST_Q1", "yes"]
        with patch('builtins.input', side_effect=inputs):
            delete_question(self.store)
        q = find_question(self.store.questions, "TEST_Q1")
        self.assertIsNone(q)

    def test_delete_has_results_refused(self):
        """有成绩时拒绝删除"""
        from exampilot.app import delete_question
        # 先加一条成绩
        self.store.results.append({
            "student_id": "STU001",
            "question_id": "TEST_Q1",
            "score": 8,
            "max_marks": 10,
            "date": "2026-11-06"
        })
        self.store.save_results()
        inputs = ["TEST_Q1"]
        with patch('builtins.input', side_effect=inputs):
            delete_question(self.store)
        q = find_question(self.store.questions, "TEST_Q1")
        self.assertIsNotNone(q)  # 题目还在

    def test_delete_with_lowercase_id_is_refused_when_results_exist(self):
        """小写题号也不能绕过“有成绩不能删”的检查"""
        from exampilot.app import delete_question
        self.add_result()
        with patch('builtins.input', side_effect=["test_q1"]):
            delete_question(self.store)
        self.assertIsNotNone(find_question(self.store.questions, "TEST_Q1"))

    def test_edit_keeps_topic_and_marks_when_results_exist(self):
        """有成绩时，Topic 和满分都不能改"""
        from exampilot.app import edit_question
        self.add_result()
        # QID(小写) -> 新题干 -> 回车保持试卷 -> （跳过 Topic 和满分）-> 回车保持难度
        with patch('builtins.input', side_effect=["test_q1", "New text", "", ""]):
            edit_question(self.store)
        q = find_question(self.store.questions, "TEST_Q1")
        self.assertEqual((q["question_text"], q["topic"], q["max_marks"]), ("New text", "Math", 10))

    def test_tests_do_not_touch_project_data(self):
        """测试只写临时文件夹"""
        self.assertTrue(self.store.data_dir.startswith(self.tmp.name))


if __name__ == "__main__":
    unittest.main()

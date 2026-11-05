import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
__package__ = "exampilot"

"""Menu screens for ExamPilot. Each menu option has one handler function."""

from datetime import date

from . import analysis, planning
from .inputs import confirm, get_choice, get_int, get_optional_text, get_text
from .questions import (DIFFICULTIES, create_question, find_question, format_question,
                        known_topics, normalise_topic, search_questions, sort_questions)
from .results import (attempted_question_ids, create_result, import_results_csv,
                      results_for_student, student_ids)
from .storage import DataStore, StorageError

MAX_MARKS_LIMIT = 100
MAX_PRACTICE_QUESTIONS = 50
ANY_DIFFICULTY = "Any difficulty"


# ---------------------------------------------------------------------------
# Shared display helpers
# ---------------------------------------------------------------------------

def print_header(title):
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)


def show_questions(questions):
    for question in questions:
        print("\n".join(format_question(question)))
        print()
    print(f"{len(questions)} question(s) shown.")


def add_and_save(records, record, save):
    """Add a record and save it. If saving fails, undo the add so memory matches the file."""
    records.append(record)
    try:
        save()
        return True
    except StorageError as e:
        records.pop()
        print(f"Error: {e} Nothing was saved.")
        return False


def offer_to_save(store, filename, lines):
    if confirm("\nSave this to a text file?"):
        try:
            print(f"Saved to {store.save_text(filename, lines)}")
        except StorageError as e:
            print(f"Error: {e}")


def choose_student(results):
    """Ask for a student ID that has results. Returns the ID, or None if not found."""
    print("Students with results: " + ", ".join(student_ids(results)))
    student_id = get_text("Student ID: ").upper()
    if not results_for_student(results, student_id):
        print(f"No results found for student {student_id}.")
        return None
    return student_id


# ---------------------------------------------------------------------------
# 1-3. Question bank
# ---------------------------------------------------------------------------

def add_question(store):
    print_header("Add an exam question")
    while True:
        question_id = get_text("Question ID (e.g. 4CP0_01_Jun24_Q3): ")
        if find_question(store.questions, question_id) is None:
            break
        print(f"  Question ID '{question_id}' already exists. Please enter a different ID.")

    question_text = get_text("Question text: ")
    paper_id = get_text("Paper ID (e.g. 4CP0/01 June 2024): ")
    topic = normalise_topic(get_text("Topic: "), known_topics(store.questions))
    max_marks = get_int(f"Maximum marks (1-{MAX_MARKS_LIMIT}): ", 1, MAX_MARKS_LIMIT)
    print("Difficulty:")
    difficulty = get_choice("Choose difficulty (1-3): ", DIFFICULTIES)

    try:
        question = create_question(store.questions, question_id, question_text,
                                   paper_id, topic, max_marks, difficulty)
    except ValueError as e:
        print(f"Error: {e}")
        return
    if add_and_save(store.questions, question, store.save_questions):
        print(f"\nQuestion {question['question_id']} saved.")


def view_question_bank(store):
    print_header("Question bank")
    if not store.questions:
        print("The question bank is empty. Use option 1 to add a question.")
        return
    show_questions(sort_questions(store.questions))


def search_question_bank(store):
    print_header("Search questions")
    if not store.questions:
        print("The question bank is empty. Use option 1 to add a question.")
        return

    print("Search by:")
    mode = get_choice("Choose (1-3): ", ["Topic", "Difficulty", "Topic and difficulty"])
    topic = difficulty = None
    if mode != "Difficulty":
        topic = get_text("Topic (full or part of the name): ")
    if mode != "Topic":
        print("Difficulty:")
        difficulty = get_choice("Choose difficulty (1-3): ", DIFFICULTIES)

    matches = search_questions(store.questions, topic=topic, difficulty=difficulty)
    parts = []
    if topic:
        parts.append(f"topic '{topic}'")
    if difficulty:
        parts.append(f"difficulty {difficulty}")
    criteria = " and ".join(parts)
    if not matches:
        print(f"\nNo questions found for {criteria}.")
        return
    print(f"\nQuestions matching {criteria}:\n")
    show_questions(matches)

def delete_question(store):
    print_header("Delete a question")
    if not store.questions:
        print("The question bank is empty. Nothing to delete.")
        return

    question_id = get_text("Question ID to delete: ")
    question = find_question(store.questions, question_id)
    if question is None:
        print(f"  No question with ID '{question_id}' found.")
        return

    print(f"  Found: {question['question_text']}")
    print(f"  Topic: {question['topic']} | Marks: {question['max_marks']}")
    confirm = get_text("Type 'YES' to confirm deletion: ").upper()
    if confirm != "YES":
        print("Deletion cancelled.")
        return

    store.questions.remove(question)
    try:
        store.save_questions()
        print(f"Question {question_id} deleted and saved.")
    except Exception as e:
        store.questions.append(question)
        print(f"Error saving, restored question: {e}")

def edit_question(store):
    print_header("Edit a question")
    if not store.questions:
        print("The question bank is empty. Nothing to edit.")
        return

    question_id = input("Question ID to edit: ").strip()
    question = find_question(store.questions, question_id)
    if question is None:
        print(f"  No question with ID '{question_id}' found.")
        return

    print(f"  Current: {question['question_text']}")
    print(f"  Paper: {question['paper_id']} | Topic: {question['topic']} | "
          f"Marks: {question['max_marks']} | Difficulty: {question['difficulty']}")
    
    # 题干：回车跳过
    new_text = input(f"New question text (blank to keep): ")
    if new_text.strip():
        question["question_text"] = new_text.strip()

    # 试卷：回车跳过（不用 get_text）
    new_paper = input(f"New paper (blank to keep '{question['paper_id']}'): ")
    if new_paper.strip():
        question["paper_id"] = new_paper.strip()

    # 主题：回车跳过（不用 get_text）
    new_topic = input(f"New topic (blank to keep '{question['topic']}'): ")
    if new_topic.strip():
        question["topic"] = normalise_topic(new_topic, known_topics(store.questions))

    # 分数：输 0 回车保持原值（不用 get_int，避免参数报错）
    new_marks_str = input(f"New max marks (0 to keep current, current={question['max_marks']}): ")
    if new_marks_str.strip():
        try:
            new_marks = int(new_marks_str)
            if new_marks > 0:
                question["max_marks"] = new_marks
        except ValueError:
            print("  Invalid number, marks unchanged.")

    # 难度：输 0 回车保持原值
    new_diff = input("New difficulty (1-5, 0 to keep current): ")
    if new_diff.strip() and new_diff != "0":
        if new_diff in ["1","2","3","4","5"]:
            question["difficulty"] = int(new_diff)
        else:
            print("  Invalid difficulty, unchanged.")

    try:
        store.save_questions()
        print(f"Question {question_id} updated and saved.")
    except Exception as e:
        print(f"Error saving changes: {e}")

# ---------------------------------------------------------------------------
# 4. Results
# ---------------------------------------------------------------------------

def record_result(store):
    print_header("Record a student result")
    if not store.questions:
        print("The question bank is empty. Add questions (option 1) before recording results.")
        return

    student_id = get_text("Student ID: ").upper()
    while True:
        question_id = get_text("Question ID: ")
        question = find_question(store.questions, question_id)
        if question is not None:
            break
        ids = [q["question_id"] for q in sort_questions(store.questions)]
        shown = ", ".join(ids[:20]) + (" ..." if len(ids) > 20 else "")
        print(f"  No question with ID '{question_id}' exists in the question bank.")
        print(f"  Available IDs: {shown}")

    print(f"  Topic: {question['topic']} | Maximum marks: {question['max_marks']}")
    score = get_int(f"Score achieved (0-{question['max_marks']}): ", 0, question["max_marks"])

    while True:
        record_date = get_optional_text("Date (YYYY-MM-DD, press Enter for today): ")
        try:
            result = create_result(store.questions, student_id, question["question_id"], score,
                                   record_date=record_date or None)
            break
        except ValueError as e:
            print(f"  Invalid date: {e}")
    if add_and_save(store.results, result, store.save_results):
        percent = analysis.percentage(result["score"], result["max_marks"])
        print(f"\nSaved: {student_id} scored {result['score']}/{result['max_marks']} "
              f"({percent:.1f}%) on {result['question_id']} ({result['topic']}).")


def import_results(store):
    print_header("Import results from CSV")
    path = get_text("CSV file path: ")
    count, warnings = import_results_csv(store.questions, store.results, path)
    for warning in warnings:
        print(warning)
    if not count:
        print("No results were imported.")
        return
    try:
        store.save_results()
    except StorageError as e:
        del store.results[-count:]
        print(f"Error: {e} Nothing was imported.")
        return
    print(f"Imported {count} result(s).")


# ---------------------------------------------------------------------------
# 5. Analysis
# ---------------------------------------------------------------------------

def print_summary(summary):
    fmt = analysis.format_number
    print(f"{'Topic':<24}{'Attempts':>9}{'Score':>8}{'Max':>7}{'Percent':>10}  Status")
    print("-" * 68)
    for row in summary:
        status = "WEAK" if row["weak"] else "OK"
        print(f"{row['topic'][:23]:<24}{row['attempts']:>9}{fmt(row['score']):>8}"
              f"{fmt(row['max_marks']):>7}{row['percent']:>9.1f}%  {status}")


def print_class_summary(summary):
    """Class table. Status uses the pooled percentage. The last column counts students."""
    fmt = analysis.format_number
    print(f"{'Topic':<24}{'Attempts':>9}{'Score':>8}{'Max':>7}{'Percent':>10}  Status  Weak students")
    print("-" * 84)
    for row in summary:
        status = "WEAK" if row["weak"] else "OK"
        print(f"{row['topic'][:23]:<24}{row['attempts']:>9}{fmt(row['score']):>8}"
              f"{fmt(row['max_marks']):>7}{row['percent']:>9.1f}%  {status:<6}  "
              f"{row['weak_students']}/{row['students']}")


def class_status_message(summary):
    """One sentence for the pooled percentage.

    A class average at or above 60% is not described as having no weak topics
    while some students are still below 60% on their own latest attempts.
    """
    weak = analysis.weak_topics(summary)
    if weak:
        return (f"Weak topics (below {analysis.WEAK_THRESHOLD:.0f}%), weakest first: "
                + ", ".join(f"{row['topic']} ({row['percent']:.1f}%)" for row in weak))
    if any(row.get("weak_students") for row in summary):
        return (f"The class average is at or above {analysis.WEAK_THRESHOLD:.0f}% on every topic. "
                "Some students are still below 60% on their own attempts.")
    return f"No weak topics - every topic is at or above {analysis.WEAK_THRESHOLD:.0f}%."


def analyse_performance(store):
    print_header("Analyse performance")
    if not store.results:
        print("No results recorded yet. Use option 4 to record results.")
        return

    print("Analyse:")
    mode = get_choice("Choose (1-2): ", ["One student", "Whole class"])
    if mode == "One student":
        student_id = choose_student(store.results)
        if student_id is None:
            return
        selected = results_for_student(store.results, student_id)
        print(f"\nPerformance for {student_id} (lowest percentage first):\n")
    else:
        selected = store.results
        print(f"\nWhole-class performance, {len(student_ids(selected))} student(s) "
              "(combined marks, lowest percentage first):\n")

    if mode == "Whole class":
        summary = analysis.class_topic_summary(selected)
        print_class_summary(summary)
    else:
        summary = analysis.topic_summary(selected)
        print_summary(summary)

    print()
    print(class_status_message(summary))
    if mode == "Whole class":
        counted = [row for row in summary if row["weak_students"]]
        if counted:
            print("Students below 60% on their own attempts: "
                  + ", ".join(f"{row['topic']} {row['weak_students']} of {row['students']}"
                              for row in counted))
        else:
            print("No student is below 60% on any topic.")
    score, max_marks, percent = analysis.overall(summary)
    print(f"Overall: {analysis.format_number(score)}/{analysis.format_number(max_marks)} = {percent:.1f}%")


# ---------------------------------------------------------------------------
# 6-7. Revision plan and practice set
# ---------------------------------------------------------------------------

def generate_revision_plan(store):
    print_header("Generate a revision plan")
    if not store.results:
        print("No results recorded yet, so there is nothing to base a plan on.")
        return
    student_id = choose_student(store.results)
    if student_id is None:
        return

    plan = planning.build_revision_plan(store.questions, store.results, student_id)
    lines = planning.format_revision_plan(plan, date.today())
    print()
    print("\n".join(lines))
    offer_to_save(store, f"revision_plan_{student_id}.txt", lines)


def generate_practice_set(store):
    print_header("Generate a practice set")
    if not store.questions:
        print("The question bank is empty. Use option 1 to add a question.")
        return

    student_id = get_optional_text("Student ID (optional - press Enter to skip): ").upper() or None
    if student_id and not results_for_student(store.results, student_id):
        print(f"  Note: no results recorded for {student_id}, so all questions count as new.")
    topics = known_topics(store.questions)
    print("Topic:")
    topic = get_choice(f"Choose topic (1-{len(topics)}): ", topics)
    print("Difficulty:")
    choice = get_choice("Choose difficulty (1-4): ", DIFFICULTIES + (ANY_DIFFICULTY,))
    difficulty = None if choice == ANY_DIFFICULTY else choice
    count = get_int(f"Number of questions (1-{MAX_PRACTICE_QUESTIONS}): ", 1, MAX_PRACTICE_QUESTIONS)

    chosen = planning.build_practice_set(store.questions, topic, difficulty, count,
                                         store.results, student_id)
    if not chosen:
        level = f"{difficulty} " if difficulty else ""
        print(f"\nNo {level}questions on {topic} are available in the question bank.")
        return
    if len(chosen) < count:
        print(f"\nOnly {len(chosen)} matching question(s) are available "
              f"(you asked for {count}), so all of them are included.")

    attempted = attempted_question_ids(store.results, student_id) if student_id else set()
    lines = planning.format_practice_set(chosen, topic, difficulty, date.today(), student_id, attempted)
    print()
    print("\n".join(lines))
    name = f"practice_set_{student_id + '_' if student_id else ''}{topic}.txt"
    offer_to_save(store, name, lines)


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

MENU = """
==================== ExamPilot ====================
 1. Add an exam question
 2. View the question bank
 3. Search questions
 4. Delete a question
 5. Edit a question
 6. Record a student result
 7. Analyse performance
 8. Generate a revision plan
 9. Generate a practice set
 10. Import results from CSV
 0. Exit
==================================================="""

ACTIONS = {
    "1": add_question,
    "2": view_question_bank,
    "3": search_question_bank,
    "4": delete_question,
    "5": edit_question,
    "6": record_result,
    "7": analyse_performance,
    "8": generate_revision_plan,
    "9": generate_practice_set,
    "10": import_results,
}


def main():
    try:
        store = DataStore()
    except StorageError as e:
        print(f"Error: {e}")
        return 1
    for warning in store.warnings:
        print(f"Warning: {warning}")

    while True:
        print(MENU)
        choice = input("Choose an option (0-10): ").strip()
        if choice == "0":
            print("Goodbye!")
            return 0
        action = ACTIONS.get(choice)
        if action is None:
            print("Invalid choice. Please enter a number from 0 to 10.")
            continue
        try:
            action(store)
        except KeyboardInterrupt:
            print("\nCancelled. Returning to the menu.")
            continue
        except EOFError:
            raise
        except Exception as e:  # last-resort safety net so the program never crashes
            print(f"\nSorry, something unexpected went wrong ({e}). Returning to the menu.")
        input("\nPress Enter to return to the menu...")


def run():
    try:
        return main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        return 0

if __name__ == "__main__":
    run()
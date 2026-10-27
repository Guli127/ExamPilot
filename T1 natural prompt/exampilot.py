"""
ExamPilot - a command-line tool for teachers to manage past exam questions
and student performance.

Data is stored as JSON files in a "data" folder next to this script.
Run with:  python exampilot.py
"""

import json
import os
from datetime import date

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
QUESTIONS_FILE = os.path.join(DATA_DIR, "questions.json")
RESULTS_FILE = os.path.join(DATA_DIR, "results.json")

DIFFICULTIES = ["Easy", "Medium", "Hard"]
WEAK_THRESHOLD = 60.0       # topics below this percentage count as "weak"
QUESTIONS_PER_TOPIC = 3     # how many practice questions to suggest per topic


# ---------------------------------------------------------------------------
# File storage
# ---------------------------------------------------------------------------

def load_data(path):
    """Load a list of records from a JSON file. Returns [] if missing or unreadable."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("file does not contain a list")
        return data
    except (json.JSONDecodeError, ValueError, OSError) as e:
        # Keep a copy of the damaged file so nothing is silently lost.
        backup = path + ".corrupt"
        try:
            os.replace(path, backup)
            print(f"Warning: could not read {os.path.basename(path)} ({e}).")
            print(f"         The file was moved to {os.path.basename(backup)}; starting empty.")
        except OSError:
            print(f"Warning: could not read {os.path.basename(path)} ({e}). Starting empty.")
        return []


def save_data(path, records):
    """Save a list of records to a JSON file. Returns True on success."""
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        tmp_path = path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)   # write-then-rename avoids half-written files
        return True
    except OSError as e:
        print(f"Error: could not save data ({e}).")
        return False


# ---------------------------------------------------------------------------
# Input helpers (all validation lives here)
# ---------------------------------------------------------------------------

def get_text(prompt, allow_blank=False):
    """Ask for a line of text. Re-asks until non-blank unless allow_blank."""
    while True:
        value = input(prompt).strip()
        if value or allow_blank:
            return value
        print("  This field cannot be empty. Please try again.")


def get_int(prompt, minimum=None, maximum=None):
    """Ask for a whole number within an optional range."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if minimum is not None and value < minimum:
            print(f"  Please enter a number of at least {minimum}.")
        elif maximum is not None and value > maximum:
            print(f"  Please enter a number no greater than {maximum}.")
        else:
            return value


def get_choice(prompt, options):
    """Ask the user to pick one option from a list, by number or by name."""
    for i, option in enumerate(options, start=1):
        print(f"  {i}. {option}")
    while True:
        raw = input(prompt).strip()
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        for option in options:
            if raw.lower() == option.lower():
                return option
        print(f"  Please choose a number from 1 to {len(options)}.")


def confirm(prompt):
    """Ask a yes/no question."""
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("  Please type y or n.")


def normalise_topic(topic, known_topics):
    """Match a typed topic to an existing one (case-insensitive) to keep data consistent."""
    for existing in known_topics:
        if existing.lower() == topic.lower():
            return existing
    return topic


def all_topics(questions, results):
    """Every topic name used anywhere, sorted alphabetically."""
    topics = {q["topic"] for q in questions} | {r["topic"] for r in results}
    return sorted(topics, key=str.lower)


def pause():
    input("\nPress Enter to return to the menu...")


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def print_header(title):
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)


def print_questions_table(questions):
    if not questions:
        print("No questions to show.")
        return
    print(f"{'Question ID':<14}{'Paper ID':<16}{'Topic':<20}{'Marks':>6}  {'Difficulty'}")
    print("-" * 66)
    for q in questions:
        print(f"{q['question_id']:<14}{q['paper_id']:<16}{q['topic'][:19]:<20}"
              f"{q['max_marks']:>6}  {q['difficulty']}")
    print(f"\n{len(questions)} question(s) shown.")


def percentage(score, max_marks):
    return (score / max_marks * 100) if max_marks else 0.0


# ---------------------------------------------------------------------------
# 1. Questions: add and view
# ---------------------------------------------------------------------------

def add_question(questions, results):
    print_header("Add an exam question")
    existing_ids = {q["question_id"].lower() for q in questions}

    while True:
        question_id = get_text("Question ID (e.g. 9618_s23_12_Q3): ")
        if question_id.lower() in existing_ids:
            print("  That question ID already exists. Please use a different one.")
        else:
            break

    paper_id = get_text("Paper ID (e.g. 9618/12 May/June 2023): ")
    topic = normalise_topic(get_text("Topic: "), all_topics(questions, results))
    max_marks = get_int("Maximum marks: ", minimum=1, maximum=100)
    print("Difficulty:")
    difficulty = get_choice("Choose difficulty: ", DIFFICULTIES)

    question = {
        "question_id": question_id,
        "paper_id": paper_id,
        "topic": topic,
        "max_marks": max_marks,
        "difficulty": difficulty,
    }
    questions.append(question)
    if save_data(QUESTIONS_FILE, questions):
        print(f"\nQuestion {question_id} saved.")
    else:
        questions.pop()   # keep memory in step with the file


def view_questions(questions):
    print_header("All exam questions")
    ordered = sorted(questions, key=lambda q: (q["topic"].lower(), q["paper_id"], q["question_id"]))
    print_questions_table(ordered)


# ---------------------------------------------------------------------------
# 2. Search questions
# ---------------------------------------------------------------------------

def search_questions(questions):
    print_header("Search questions")
    if not questions:
        print("The question bank is empty. Add some questions first.")
        return

    print("Search by:")
    mode = get_choice("Choose: ", ["Topic", "Difficulty", "Topic and difficulty"])

    matches = questions
    if mode in ("Topic", "Topic and difficulty"):
        term = get_text("Topic (full or part of the name): ").lower()
        matches = [q for q in matches if term in q["topic"].lower()]
    if mode in ("Difficulty", "Topic and difficulty"):
        print("Difficulty:")
        level = get_choice("Choose difficulty: ", DIFFICULTIES)
        matches = [q for q in matches if q["difficulty"] == level]

    print()
    print_questions_table(sorted(matches, key=lambda q: (q["topic"].lower(), q["question_id"])))


# ---------------------------------------------------------------------------
# 3. Record student results
# ---------------------------------------------------------------------------

def record_result(questions, results):
    print_header("Record a student result")
    student_id = get_text("Student ID: ").upper()
    topic = normalise_topic(get_text("Topic: "), all_topics(questions, results))
    max_marks = get_int("Maximum marks available: ", minimum=1, maximum=1000)
    score = get_int(f"Score achieved (0-{max_marks}): ", minimum=0, maximum=max_marks)

    result = {
        "student_id": student_id,
        "topic": topic,
        "score": score,
        "max_marks": max_marks,
        "date": date.today().isoformat(),
    }
    results.append(result)
    if save_data(RESULTS_FILE, results):
        print(f"\nSaved: {student_id} scored {score}/{max_marks} "
              f"({percentage(score, max_marks):.1f}%) on {topic}.")
    else:
        results.pop()


# ---------------------------------------------------------------------------
# 4. Analyse performance
# ---------------------------------------------------------------------------

def topic_summary(results):
    """Combine results into {topic: {"score", "max", "attempts", "percent"}}."""
    summary = {}
    for r in results:
        entry = summary.setdefault(r["topic"], {"score": 0, "max": 0, "attempts": 0})
        entry["score"] += r["score"]
        entry["max"] += r["max_marks"]
        entry["attempts"] += 1
    for entry in summary.values():
        entry["percent"] = percentage(entry["score"], entry["max"])
    return summary


def print_topic_summary(summary):
    print(f"{'Topic':<24}{'Attempts':>9}{'Marks':>14}{'Percent':>10}  Status")
    print("-" * 70)
    # Weakest topics first so the teacher sees problems straight away.
    for topic, s in sorted(summary.items(), key=lambda item: item[1]["percent"]):
        status = "WEAK" if s["percent"] < WEAK_THRESHOLD else "OK"
        marks = f"{s['score']}/{s['max']}"
        print(f"{topic[:23]:<24}{s['attempts']:>9}{marks:>14}{s['percent']:>9.1f}%  {status}")


def results_for_student(results, student_id):
    return [r for r in results if r["student_id"] == student_id.upper()]


def analyse_performance(results):
    print_header("Analyse performance")
    if not results:
        print("No results recorded yet.")
        return

    print("Analyse:")
    mode = get_choice("Choose: ", ["One student", "Whole class (all students)"])

    if mode == "One student":
        student_ids = sorted({r["student_id"] for r in results})
        print("Students with results: " + ", ".join(student_ids))
        student_id = get_text("Student ID: ").upper()
        selected = results_for_student(results, student_id)
        if not selected:
            print(f"No results found for {student_id}.")
            return
        print(f"\nPerformance for {student_id}:\n")
    else:
        selected = results
        print(f"\nClass performance ({len({r['student_id'] for r in results})} students):\n")

    summary = topic_summary(selected)
    print_topic_summary(summary)

    total_score = sum(s["score"] for s in summary.values())
    total_max = sum(s["max"] for s in summary.values())
    print(f"\nOverall: {total_score}/{total_max} = {percentage(total_score, total_max):.1f}%")


# ---------------------------------------------------------------------------
# 5. Revision plan
# ---------------------------------------------------------------------------

def suggested_difficulty(percent):
    """Pick a sensible practice level: build confidence first, then stretch."""
    if percent < 40:
        return "Easy"
    if percent < WEAK_THRESHOLD:
        return "Medium"
    return "Hard"


def pick_practice_questions(questions, topic, level):
    """Questions on the topic, preferring the suggested difficulty."""
    on_topic = [q for q in questions if q["topic"].lower() == topic.lower()]
    preferred = [q for q in on_topic if q["difficulty"] == level]
    others = [q for q in on_topic if q["difficulty"] != level]
    return (preferred + others)[:QUESTIONS_PER_TOPIC]


def generate_revision_plan(questions, results):
    print_header("Generate a revision plan")
    if not results:
        print("No results recorded yet, so there is nothing to base a plan on.")
        return

    student_ids = sorted({r["student_id"] for r in results})
    print("Students with results: " + ", ".join(student_ids))
    student_id = get_text("Student ID: ").upper()
    selected = results_for_student(results, student_id)
    if not selected:
        print(f"No results found for {student_id}.")
        return

    summary = topic_summary(selected)
    weak = sorted(((t, s) for t, s in summary.items() if s["percent"] < WEAK_THRESHOLD),
                  key=lambda item: item[1]["percent"])

    lines = [f"Revision plan for {student_id} (created {date.today().isoformat()})", ""]
    if not weak:
        lines.append(f"Great work - every topic is at or above {WEAK_THRESHOLD:.0f}%.")
        lines.append("Suggestion: attempt Hard questions and full timed papers to keep improving.")
    else:
        lines.append(f"Topics below {WEAK_THRESHOLD:.0f}%, weakest first:")
        for rank, (topic, s) in enumerate(weak, start=1):
            level = suggested_difficulty(s["percent"])
            priority = "HIGH" if s["percent"] < 40 else "MEDIUM"
            lines.append("")
            lines.append(f"{rank}. {topic} - {s['percent']:.1f}%  (priority: {priority})")
            lines.append(f"   Focus: re-read notes, then practise {level} questions "
                         "and self-mark against the mark scheme.")
            practice = pick_practice_questions(questions, topic, level)
            if practice:
                lines.append("   Suggested questions:")
                for q in practice:
                    lines.append(f"     - {q['question_id']} ({q['paper_id']}, "
                                 f"{q['max_marks']} marks, {q['difficulty']})")
            else:
                lines.append("   (No questions on this topic in the bank yet.)")

    strong = [t for t, s in summary.items() if s["percent"] >= WEAK_THRESHOLD]
    if weak and strong:
        lines.append("")
        lines.append("Keep-warm topics (light review only): " + ", ".join(sorted(strong)))

    print()
    print("\n".join(lines))

    if confirm("\nSave this plan to a text file?"):
        filename = os.path.join(DATA_DIR, f"revision_plan_{student_id}.txt")
        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            with open(filename, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            print(f"Plan saved to {filename}")
        except OSError as e:
            print(f"Error: could not save the plan ({e}).")


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------

MENU = """
==================== ExamPilot ====================
 1. Add an exam question
 2. View all questions
 3. Search questions (topic / difficulty)
 4. Record a student result
 5. Analyse performance
 6. Generate a revision plan
 0. Exit
==================================================="""


def main():
    questions = load_data(QUESTIONS_FILE)
    results = load_data(RESULTS_FILE)

    actions = {
        "1": lambda: add_question(questions, results),
        "2": lambda: view_questions(questions),
        "3": lambda: search_questions(questions),
        "4": lambda: record_result(questions, results),
        "5": lambda: analyse_performance(results),
        "6": lambda: generate_revision_plan(questions, results),
    }

    while True:
        print(MENU)
        choice = input("Choose an option (0-6): ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid choice. Please enter a number from 0 to 6.")
            continue
        try:
            action()
        except KeyboardInterrupt:
            print("\nCancelled. Returning to the menu.")
            continue
        except EOFError:
            raise   # input stream closed - let the top level exit cleanly
        except Exception as e:  # last-resort safety net so the program never crashes
            print(f"\nUnexpected error: {e}. Returning to the menu.")
        pause()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")

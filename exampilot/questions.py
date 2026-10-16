"""Question bank logic: creating, finding, searching and formatting questions (FR-01 to FR-03)."""

import textwrap

DIFFICULTIES = ("Easy", "Medium", "Hard")


def find_question(questions, question_id):
    """Return the question with this ID (case-insensitive), or None."""
    target = question_id.strip().lower()
    for question in questions:
        if question["question_id"].lower() == target:
            return question
    return None


def match_difficulty(value):
    """Return the standard spelling of a difficulty level, or None if it is not valid."""
    for level in DIFFICULTIES:
        if str(value).strip().lower() == level.lower():
            return level
    return None


def known_topics(questions):
    """All topic names in the question bank, sorted alphabetically."""
    return sorted({q["topic"] for q in questions}, key=str.lower)


def normalise_topic(topic, topics):
    """Reuse an existing topic's spelling if it matches case-insensitively ("arrays" -> "Arrays")."""
    topic = topic.strip()
    for existing in topics:
        if existing.lower() == topic.lower():
            return existing
    return topic


def create_question(questions, question_id, question_text, paper_id, topic, max_marks, difficulty):
    """Validate the fields and return a new question record. Raises ValueError if invalid."""
    question_id = question_id.strip()
    question_text = question_text.strip()
    paper_id = paper_id.strip()
    topic = topic.strip()

    if not question_id:
        raise ValueError("Question ID cannot be empty.")
    if not question_text:
        raise ValueError("Question text cannot be empty.")
    if not paper_id:
        raise ValueError("Paper ID cannot be empty.")
    if not topic:
        raise ValueError("Topic cannot be empty.")
    if find_question(questions, question_id) is not None:
        raise ValueError(f"Question ID '{question_id}' already exists.")
    if isinstance(max_marks, bool) or not isinstance(max_marks, int) or max_marks < 1:
        raise ValueError("Maximum marks must be a whole number of at least 1.")
    level = match_difficulty(difficulty)
    if level is None:
        raise ValueError("Difficulty must be Easy, Medium or Hard.")

    return {
        "question_id": question_id,
        "question_text": question_text,
        "paper_id": paper_id,
        "topic": normalise_topic(topic, known_topics(questions)),
        "max_marks": max_marks,
        "difficulty": level,
    }


def sort_questions(questions):
    return sorted(questions, key=lambda q: (q["topic"].lower(), q["paper_id"], q["question_id"].lower()))


def search_questions(questions, topic=None, difficulty=None, exact_topic=False):
    """Filter by topic (case-insensitive, partial unless exact_topic) and/or difficulty."""
    matches = list(questions)
    if topic:
        term = topic.strip().lower()
        if exact_topic:
            matches = [q for q in matches if q["topic"].lower() == term]
        else:
            matches = [q for q in matches if term in q["topic"].lower()]
    if difficulty:
        level = match_difficulty(difficulty)
        matches = [q for q in matches if q["difficulty"] == level]
    return sort_questions(matches)


def format_question(question, number=None, note=""):
    """Return display lines for one question, with the question text wrapped."""
    label = f"{number}. " if number is not None else ""
    marks = f"{question['max_marks']} mark" + ("" if question["max_marks"] == 1 else "s")
    lines = [f"{label}[{question['question_id']}] {question['topic']} | {question['difficulty']} | "
             f"{marks} | Paper {question['paper_id']}{note}"]
    lines += textwrap.wrap(question["question_text"], width=72,
                           initial_indent="    ", subsequent_indent="    ")
    return lines

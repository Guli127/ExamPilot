# ExamPilot

A command-line tool for A-Level / IGCSE Computer Science teachers to manage past exam
questions, record student results, find weak topics, and generate revision plans and
practice sets. Built to `specification.md`. Requires Python 3.8+ and no extra libraries.

## Run

```
python main.py
```

Run the command in this folder (the one that contains `main.py`).

## Menu

| Option | What it does |
|---|---|
| 1. Add an exam question | Question ID, question text, paper ID, topic, max marks, difficulty |
| 2. View the question bank | Lists all questions |
| 3. Search questions | By topic (part of the name is enough), difficulty, or both |
| 4. Record a student result | One result; the date is optional (Enter = today) |
| 5. Analyse performance | Topic percentages for one student or the whole class; topics below 60% are WEAK |
| 6. Generate a revision plan | Weak topics for one student, with a suggested difficulty and questions |
| 7. Generate a practice set | Questions by topic and difficulty; new questions first for a given student |
| 8. Import results from CSV | Imports many results at once (see below) |
| 9. Delete a question | Only if the question has no student results |
| 10. Edit a question | Press Enter to keep a value; topic and max marks are locked if results exist |
| 0. Exit | |

## Importing results from CSV

The file must have this header row:

```
student_id,question_id,score,date
```

- `question_id` must exist in the question bank.
- `score` must be a whole number between 0 and the question's maximum marks.
- `date` uses YYYY-MM-DD and cannot be later than today. Leave it empty to use today.
- In Excel, save the file as **CSV UTF-8 (Comma delimited)**.

Invalid rows are skipped, and ExamPilot lists each skipped row with the reason.

## Demo data

- `data/questions.json`: 30 questions from Pearson Edexcel International GCSE Computer
  Science (4CP0) Paper 1, June 2023-2025, covering the six specification topics.
  Question texts are short summaries, not the original wording.
- `data/demo_class_results.csv`: 84 fictional results for 12 students, covering all six topics. The data is shaped to show a generally healthy class with a few individual weak areas during the demo.

To try the demo, run `python main.py`, choose **8**, and enter `data/demo_class_results.csv`.
Then try options 5, 6 and 7.

Results are saved in `data/results.json`, which is created when the app runs and is not
stored in Git. Revision plans and practice sets can also be saved in `data/` as `.txt` files.

## Test

```
python -m unittest discover tests -v
```

GitHub Actions runs the tests on Python 3.8 and 3.12 for every push and pull request.

The test suite also supports a local HTML coverage report. To generate it, install
`coverage` and run:

```
python -m pip install coverage
python -m coverage run --source=exampilot -m unittest discover tests -v
python -m coverage report -m
python -m coverage html -d coverage_html
```

Open `coverage_html/index.html` to view the detailed report. The current suite
contains 84 tests. The latest recorded local coverage run reports 94% coverage;
GitHub Actions runs the same coverage command and fails if total coverage is
below 94%.

## Project layout

| File | Responsibility |
|---|---|
| `main.py` | Starts the program |
| `exampilot/app.py` | Numbered menu and one handler per menu option (including edit and delete, FR-10) |
| `exampilot/inputs.py` | Keyboard input with validation (re-asks on invalid input) |
| `exampilot/questions.py` | Question bank: create, validate, find, search, display (FR-01 to FR-03) |
| `exampilot/results.py` | Student results, result dates and CSV import (FR-04, FR-09) |
| `exampilot/analysis.py` | Topic percentages, latest-attempt scoring, weak topics below 60% (FR-05, FR-06) |
| `exampilot/planning.py` | Revision plans and practice sets (FR-07, FR-08) |
| `exampilot/storage.py` | JSON files: create, load, save, recover from damaged files (6.3) |
| `tests/test_exampilot.py` | Automated tests, including every case in the evaluation plan (section 10) |
| `coverage_html/` | Locally generated HTML test coverage report; not committed to the repository |
| `docs/test_plan.md` | Maps the evaluation plan to the tests |

## How we worked

Changes were developed on branches and merged through pull requests. The pull
request history records testing, generative AI use, and teammate review where
those details were documented. New pull requests should complete the template,
attach test evidence, and obtain teammate review before merging.

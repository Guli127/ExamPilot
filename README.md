# ExamPilot

A command-line tool for A-Level / IGCSE teachers to manage past exam questions,
record student results, find weak topics, and generate revision plans and practice sets.
Built to `specification.md`. Requires Python 3.8+ and no extra libraries.

## Run

```
python main.py
```

Data is saved in the `data/` folder (`questions.json`, `results.json`), which is
created automatically. Revision plans and practice sets can also be saved there as `.txt` files.

## Test

```
python -m unittest discover tests -v
```

## Project layout

| File | Responsibility |
|---|---|
| `main.py` | Starts the program |
| `exampilot/app.py` | Numbered menu and one handler per menu option |
| `exampilot/inputs.py` | Keyboard input with validation (re-asks on invalid input) |
| `exampilot/questions.py` | Question bank: create, validate, find, search, display (FR-01 to FR-03) |
| `exampilot/results.py` | Student results linked to Question IDs (FR-04) |
| `exampilot/analysis.py` | Topic percentages and weak topics below 60% (FR-05, FR-06) |
| `exampilot/planning.py` | Revision plans and practice sets (FR-07, FR-08) |
| `exampilot/storage.py` | JSON files: create, load, save, recover from damaged files (6.3) |
| `tests/test_exampilot.py` | Tests covering every row of the evaluation plan (section 10) |

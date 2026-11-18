# ExamPilot – Software Requirements Specification

| Version | Date | Changes |
|---|---|---|
| 1.0 | 2026-10-02 | First version |
| 1.1 | 2026-10-28 | Latest-attempt scoring, class weak-student count, revised question ranking, IGCSE 4CP0 demo question bank |
| 1.2 | 2026-10-29 | Clarified storage error handling and added input and storage evaluation cases |
| 1.3 | 2026-11-12 | CSV import of results, optional result dates, whole-number scores, edit and delete questions |
| 1.4 | 2026-11-18 | Strict validation when loading persisted question and result records |

## 1. Introduction

ExamPilot is a Python command-line application designed to help A-Level and IGCSE Computer Science teachers manage exam questions and student performance.

The demo question bank uses Pearson Edexcel International GCSE Computer Science (4CP0) Paper 1, June 2023-2025.

The system provides a simple way to store and search exam questions, record student results, analyse performance by topic, identify weak topics, generate revision plans, and create practice sets.

The first version will be a local command-line application. It will use local files for data storage and will not require an internet connection or an external database.

## 2. Purpose

The purpose of ExamPilot is to reduce the time teachers spend organising exam questions and analysing student performance.

The system should help teachers identify topics that require additional revision and use this information to create suitable revision plans and practice sets.

The application is intended to support teachers rather than replace teacher judgement. Teachers remain responsible for deciding how the generated revision information should be used.

## 3. Target Users

The primary users of ExamPilot are A-Level and IGCSE Computer Science teachers. The demo question bank uses Pearson Edexcel International GCSE Computer Science (4CP0) Paper 1, June 2023-2025.

The users are expected to have basic computer skills but do not need programming knowledge.

## 4. Scope

### 4.1 Included in the First Version

The first version of ExamPilot shall include:

* Exam question management
* Question searching
* Student result recording
* Student performance analysis
* Weak-topic identification
* Revision plan generation
* Practice set generation
* Importing student results from a CSV file
* Editing and deleting questions
* Revision plans and practice sets can be saved as text files.
* Local data storage
* Input validation and error handling

### 4.2 Out of Scope

The first version shall not include:

* A graphical user interface
* A web application
* User accounts or authentication
* An external database
* Online services
* Automatic AI marking
* OCR or image recognition
* Automatic mark scheme interpretation
* Automatic communication with students

## 5. Functional Requirements

### FR-01 Add Exam Question

The system shall allow the teacher to add a new exam question.

Each question shall contain:

* Question ID
* Question text
* Paper ID
* Topic
* Maximum marks
* Difficulty level

The Question ID shall be unique.

The difficulty level shall be one of:

* Easy
* Medium
* Hard

The system shall reject an empty Question ID or Question text.

The system shall reject a duplicate Question ID.

### FR-02 View Question Bank

The system shall allow the teacher to view all questions stored in the question bank.

Questions shall display their Question ID, question text, paper ID, topic, maximum marks, and difficulty level.

If the question bank is empty, the system shall display an appropriate message instead of producing an error.

### FR-03 Search Questions

The system shall allow the teacher to search the question bank by:

* Topic
* Difficulty
* Topic and difficulty

Topic searches shall be case-insensitive and should support partial topic names.

If no questions match the search criteria, the system shall display a clear message.

### FR-04 Record Student Result

The system shall allow the teacher to record a student's result for an exam question.

Each result shall contain:

* Student ID
* Question ID
* Topic
* Score achieved
* Maximum marks
* Date

The Question ID shall correspond to an existing question in the question bank.

The score shall be a whole number between 0 and the maximum marks.

The teacher may enter a date in YYYY-MM-DD format. If no date is entered, today's date shall be used. A date later than today shall be rejected.


The system shall reject results that refer to a non-existent Question ID.

### FR-05 Analyse Student Performance

The system shall allow the teacher to analyse the performance of:

* One selected student
* The whole class

For each topic, the system shall calculate:

**Performance Percentage = Total Score / Total Maximum Marks × 100**

If a student has more than one result for the same question, only the latest result shall be used in the analysis. The latest result shall be the one with the newest date; if two results have the same date, the one recorded later shall be used. Older results shall remain in the data file.

The analysis shall display:

* Topic
* Number of attempts
* Total score
* Total maximum marks
* Performance percentage

"Attempts" shall mean the number of different questions the student has answered on the topic.

Topics shall be displayed from the lowest percentage to the highest percentage.

### FR-06 Identify Weak Topics

A topic shall be classified as a **weak topic** when the student's performance percentage for that topic is below 60%. A topic at exactly 60% is not weak.

In the whole-class analysis, the system shall also show, for each topic, how many students are individually below 60% (for example "2/5"). A class average at or above 60% shall not be reported as "no weak topics" while some students are still below 60%.

The system shall clearly identify weak topics in the performance analysis.

Weak topics shall be ordered from the lowest performance percentage to the highest.

### FR-07 Generate Revision Plan

The system shall allow the teacher to generate a revision plan for a selected student.

The revision plan shall:

* List weak topics
* Prioritise topics with lower performance percentages
* Display the student's performance percentage for each weak topic
* Suggest a difficulty level for practice
* Suggest relevant questions from the question bank

Suggested difficulty: below 40% - Easy (priority HIGH); 40% to below 60% - Medium (priority MEDIUM).

Suggested questions shall be ordered as follows:

1. not yet attempted, at the suggested difficulty
2. not yet attempted, one level harder
3. already attempted, at the suggested difficulty
4. all other questions

A student shall never be offered a question more than one level above the suggested difficulty while other questions are available.

If the student has no weak topics, the system shall display an appropriate message and suggest further practice.

### FR-08 Generate Practice Set

The system shall provide a separate practice set function.

The teacher shall be able to select:

* Student ID (optional)
* Topic
* Difficulty level
* Number of questions

The teacher may choose "Any difficulty". If a Student ID is given and the student has results on the topic, questions shall be ordered in the same way as in the revision plan, so new questions come first.

The system shall select questions from the question bank that match the selected criteria.

The number of questions generated shall not exceed the number requested by the teacher or the number of matching questions available.

The generated practice set shall display the Question ID, question text, topic, maximum marks, and difficulty level.

If no matching questions are available, the system shall display a clear message.

### FR-09 Import Results from CSV

The system shall allow the teacher to import student results from a CSV file with the header:

student_id,question_id,score,date

Each row shall be checked with the same rules as FR-04. A row with an empty date shall use today's date.

Invalid rows shall be skipped. After the import, the system shall show how many results were imported and, for each skipped row, the row number and the reason.

A missing file, a wrong header, or a file that is not saved as CSV UTF-8 shall produce a clear message, and no results shall be imported.

### FR-10 Edit and Delete Questions

The system shall allow the teacher to edit an existing question. Pressing Enter shall keep the current value of a field. Difficulty shall be chosen from Easy, Medium and Hard. An invalid value shall be rejected with a message, and the field shall keep its current value.

If a question already has student results, its topic and maximum marks shall not be changed, because each result stores a copy of them.

The system shall allow the teacher to delete a question after confirmation. A question that has student results shall not be deleted; the system shall show how many results it has.

Question IDs shall be matched without regard to upper or lower case.

## 6. Data Requirements

### 6.1 Question Data

Each exam question shall contain the following fields:

* `question_id` – a unique identifier for the question
* `question_text` – the full text of the exam question
* `paper_id` – the exam paper identifier
* `topic` – the topic associated with the question
* `max_marks` – the maximum number of marks available
* `difficulty` – Easy, Medium, or Hard

The `question_id` shall be unique within the question bank.

The demo question bank is stored in `data/questions.json` (30 questions). Topic names follow the six topics of the 4CP0 specification: Problem solving, Programming, Data, Computers, Communication and the internet, The bigger picture.

### 6.2 Student Result Data

Each student result shall contain:

* `student_id` – the identifier of the student
* `question_id` – the question attempted by the student
* `topic` – the topic of the question
* `score` – the marks achieved by the student
* `max_marks` – the maximum marks for the question
* `date` – the date of the result, in YYYY-MM-DD format, not later than today

Every `question_id` stored in a student result shall correspond to an existing question in the question bank.

### 6.3 Data Storage

The first version shall store data locally using JSON files.

The application shall use at least:

* `questions.json` for question data
* `results.json` for student result data

The data shall remain available after the application is closed and restarted.

The system shall create the required data files or folders if they do not already exist.

## 7. Non-functional Requirements

### NFR-01 Usability

The command-line interface shall use a clear numbered menu. Menu options and error messages shall be written in simple and understandable language.

A teacher should be able to complete common tasks without needing programming knowledge.

### NFR-02 Reliability

Invalid user input shall not cause the application to terminate unexpectedly.

The system shall provide a clear error message and allow the user to try again.

### NFR-03 Maintainability

The program shall be organised into clear functions and, where appropriate, separate modules.

Functions should have clear responsibilities and meaningful names.

### NFR-04 Data Persistence

Data entered by the teacher shall remain available after the application is closed and restarted.

### NFR-05 Performance

For a small educational dataset, common operations such as searching questions and analysing student results should complete without noticeable delay.

## 8. Constraints

The following constraints apply to the first version of ExamPilot:

* The application shall be implemented using Python.
* The application shall run as a command-line application.
* The application shall use local JSON files for data storage.
* The application shall not require an internet connection.
* The application shall not require an external database.
* The application shall not include a graphical user interface.
* The application shall not require user accounts or authentication.
* The application shall use only standard Python libraries unless an additional library is clearly necessary.

## 9. Error Handling

The system shall handle common user input errors without terminating the application.

The system shall:

* Reject empty required fields.
* Reject duplicate Question IDs.
* Reject invalid difficulty levels.
* Reject non-numeric values where numbers are required.
* Reject scores below zero.
* Reject scores greater than the maximum marks.
* Reject results linked to a Question ID that does not exist.
* Reject scores that are not whole numbers.
* Reject dates that are not in YYYY-MM-DD format or are later than today.
* Skip invalid rows in a CSV import, report each one with a reason, and import the valid rows.
* Report a CSV file that is missing, has a wrong header, or is not saved as CSV UTF-8.
* Refuse to delete a question, or change its topic or maximum marks, when it has student results.
* Display a clear error message when no search results are found.
* Display a clear message when no suitable practice questions are available.
* Handle missing data files by creating them when necessary.
* Ignore incomplete or invalid records loaded from a data file and warn the user.
* When loading questions, require non-empty required text fields, a positive whole-number maximum mark, a valid difficulty, and case-insensitively unique Question IDs.
* When loading results, require non-empty identifiers and topic, a whole-number score within the stored maximum marks, a valid date not later than today, an existing Question ID, and topic and maximum marks that match the question bank.
* Preserve an unreadable data file as a backup, start with no records from that file, and warn the user.
* If saving a newly added record fails, display an error and remove the unsaved record from the in-memory data.
* Keep generated text files inside the application data folder, even when generated filenames contain unsafe characters.

Unexpected errors should be handled safely where possible so that the application does not terminate without an understandable message.

## 10. Evaluation Plan

The application shall be evaluated using functional tests and invalid-input tests.

The following cases shall be tested:

| Test Case                                     | Expected Result                                                        |
| --------------------------------------------- | ---------------------------------------------------------------------- |
| Add a valid exam question                     | The question is saved successfully                                     |
| Add a question with a duplicate ID            | The system rejects the question                                        |
| Add a question with empty required fields     | The system requests valid input                                        |
| Search for an existing topic                  | Matching questions are displayed                                       |
| Search for a topic with no matches            | A clear no-results message is displayed                                |
| Record a valid student result                 | The result is saved successfully                                       |
| Enter a score greater than the maximum marks  | The result is rejected                                                 |
| Analyse a student's results                   | Topic percentages are calculated correctly                             |
| Enter a result for a non-existent Question ID | The result is rejected                                                 |
| A topic has a percentage below 60%            | The topic is identified as weak                                        |
| Generate a practice set                       | The requested number of suitable questions is displayed when available |
| Restart the application                       | Previously saved data is still available                               |
| Import a CSV file with some invalid rows      | Valid rows are imported; invalid rows are listed with a reason          |
| Import a CSV file not saved as UTF-8          | A clear message asks the teacher to save it as CSV UTF-8                |
| Enter a result date later than today          | The date is rejected                                                    |
| Edit a question                               | Valid changes are saved; invalid values are rejected                    |
| Delete a question that has student results    | The deletion is refused and the number of results is shown              |
| Enter invalid numeric input or an out-of-range value | The system explains the problem and requests valid input again |
| Enter an invalid menu choice or confirmation response | The system rejects the response and requests a valid choice |
| Load incomplete or invalid records            | Invalid records are ignored and a warning is displayed                 |
| Load a damaged JSON data file                 | The damaged file is preserved as a backup and a warning is displayed   |
| Fail to save a newly added record             | The system displays an error and does not retain the unsaved record    |
| Save a generated text file with an unsafe filename | The file is saved inside the application data folder                |

The evaluation will also consider usability, code organisation, input validation, error handling, and data persistence.

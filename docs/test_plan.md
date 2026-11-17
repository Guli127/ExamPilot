# Test Plan

This plan maps every functional test case in [section 10 of the specification](../specification.md#10-evaluation-plan) to the automated tests that verify it.

## Functional evaluation cases

| Evaluation case | Test(s) | Expected result | Actual result |
| --- | --- | --- | --- |
| Add a valid exam question | `QuestionTests.test_add_valid_question`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | The question is accepted and saved successfully. | **PASS** — the unit test verifies the normalized question fields; the end-to-end test adds questions and finds them after restarting the application. |
| Add a question with a duplicate ID | `QuestionTests.test_duplicate_id_rejected`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | The duplicate question is rejected. | **PASS** — the unit test expects a `ValueError`; the end-to-end test confirms the duplicate-ID message is shown. |
| Add a question with empty required fields | `QuestionTests.test_empty_required_fields_rejected`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | The user is asked for valid input instead of an incomplete question being accepted. | **PASS** — invalid fields raise validation errors, and the end-to-end test confirms the application prompts again. |
| Search for an existing topic | `QuestionTests.test_search_existing_topic_partial_and_case_insensitive`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | Matching questions are displayed. | **PASS** — partial, case-insensitive search returns the three Arrays questions; the end-to-end test confirms matching questions are shown in the menu. |
| Search by difficulty | `QuestionTests.test_search_by_difficulty_and_both` | Questions matching the selected difficulty and topic are displayed. | **PASS** — difficulty-only and combined topic/difficulty filters return the expected questions. |
| Search for a topic with no matches | `QuestionTests.test_search_no_matches`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | A clear no-results message is displayed. | **PASS** — the unit test returns an empty list; the end-to-end test confirms the no-results message is shown. |
| Edit an existing question | `AppHandlerTests.test_edit_question_handler_with_and_without_results`; `TestDeleteEdit.test_edit_valid`; `TestDeleteEdit.test_edit_invalid_marks`; `TestDeleteEdit.test_edit_keeps_topic_and_marks_when_results_exist` | Editable fields are updated, invalid values are rejected, and fields protected by existing results remain unchanged. | **PASS** — valid edits are saved, invalid marks are retained, and topic/max-marks restrictions are enforced. |
| Delete a question | `AppHandlerTests.test_delete_question_handler_branches`; `AppHandlerTests.test_delete_and_edit_restore_or_validation_errors`; `TestDeleteEdit.test_delete_no_results`; `TestDeleteEdit.test_delete_has_results_refused`; `TestDeleteEdit.test_delete_with_lowercase_id_is_refused_when_results_exist` | Confirmed questions without results are deleted; questions with results are protected. | **PASS** — confirmation, missing-question, case-insensitive ID, and recorded-result branches are handled correctly. |
| Record a valid student result | `ResultTests.test_record_valid_result`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | The result is accepted and saved successfully. | **PASS** — the unit test verifies the complete normalized result record; the end-to-end test records a result and uses it in the analysis and revision plan. |
| Enter a score greater than the maximum marks | `ResultTests.test_score_above_max_rejected`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | The result is rejected. | **PASS** — the unit test expects a `ValueError`; the end-to-end test confirms the application reports the score limit. |
| Enter an invalid or future result date | `ResultTests.test_custom_date_is_strictly_validated_and_normalised`; `ResultTests.test_future_date_is_rejected_for_manual_result` | Invalid dates and dates later than today are rejected; omitted dates use today. | **PASS** — only strict YYYY-MM-DD calendar dates not later than today are accepted. |
| Import results from CSV | `ResultTests.test_csv_import_skips_invalid_rows_and_defaults_date`; `ResultTests.test_csv_import_rejects_future_date_and_decimal_score`; `ResultTests.test_csv_import_reports_non_utf8_file`; `AppHandlerTests.test_import_results_handler_and_save_failure` | Valid rows are imported, invalid rows are reported and skipped, and malformed files import nothing. | **PASS** — row validation, default dates, UTF-8 handling, and save-failure reporting are covered. |
| Analyse a student's results | `AnalysisTests.test_percentages_correct_and_sorted_lowest_first`; `AnalysisTests.test_revision_plan`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | Topic percentages are calculated correctly. | **PASS** — the tests verify S001's topic totals and percentages (30%, 50%, and 80%), sorted from lowest to highest; the end-to-end test confirms the analysis is displayed. |
| Analyse whole-class results | `AnalysisTests.test_whole_class_combines_students`; `AnalysisTests.test_class_counts_students_below_60_on_each_topic`; `AnalysisTests.test_class_summary_with_no_results`; `AnalysisTests.test_class_average_message_does_not_hide_weak_students`; `AnalysisTests.test_class_table_shows_how_many_students_are_weak` | Class topic summaries show averages and the number of individually weak students. | **PASS** — latest-attempt data is aggregated correctly, empty classes are handled, and weak students are not hidden by the class average. |
| Use the latest result for repeated attempts | `AnalysisTests.test_latest_attempt_is_the_current_score`; `AnalysisTests.test_same_date_keeps_the_later_row`; `AnalysisTests.test_class_count_uses_the_latest_attempt` | The newest dated attempt, or the later row on the same date, determines the current score. | **PASS** — older records remain available while analysis uses the correct latest attempt. |
| Enter a result for a non-existent Question ID | `ResultTests.test_nonexistent_question_rejected`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | The result is rejected. | **PASS** — the unit test expects a `ValueError`; the end-to-end test confirms the application reports that Q99 does not exist. |
| A topic has a percentage below 60% | `AnalysisTests.test_below_60_is_weak`; `AnalysisTests.test_exactly_60_is_not_weak`; `AnalysisTests.test_revision_plan` | The topic is identified as weak. | **PASS** — 30% and 50% topics are marked weak, while the boundary test confirms exactly 60% is not weak. |
| Generate a practice set | `PracticeSetTests.test_returns_requested_number_when_available`; `PracticeSetTests.test_never_exceeds_available`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | The requested number of suitable questions is displayed when available. | **PASS** — the unit test returns the requested two matching questions; when fewer are available, tests confirm the set is capped at the available count and the end-to-end test confirms the shortage message is shown. |
| Restart the application | `StorageTests.test_data_survives_restart`; `EndToEndTests.test_full_session_with_invalid_input_and_restart` | Previously saved data is still available after restart. | **PASS** — reopening the data store preserves questions and results; restarting the application displays the saved questions. |

## Additional evaluation criteria

Section 10 also names broader criteria that are not separate functional test cases.

| Criterion | Test evidence | Actual result |
| --- | --- | --- |
| Usability | `EndToEndTests.test_full_session_with_invalid_input_and_restart`; `EndToEndTests.test_empty_bank_messages` | **PARTIALLY VERIFIED** — menu flows, prompts, and empty-state messages are exercised. Overall ease of use still requires human evaluation. |
| Code organisation | No automated test directly evaluates code organisation. | **NOT AUTOMATED** — assess through code review. |
| Input validation | Question, result, and practice-set validation tests; `InputTests.test_get_text_reprompts_for_blank_value`; `InputTests.test_get_int_reprompts_for_non_integer_and_out_of_range_values`; `InputTests.test_get_choice_accepts_case_insensitive_name_after_invalid_choice`; `InputTests.test_confirm_reprompts_until_yes_or_no`; end-to-end invalid-input coverage. | **PASS** — invalid values are rejected or re-prompted as expected. |
| Error handling | `StorageTests.test_corrupt_file_is_set_aside`; `StorageTests.test_incomplete_records_ignored`; `StorageTests.test_records_with_boolean_numeric_fields_are_ignored`; `AddAndSaveTests.test_failed_save_rolls_back_record`; `EndToEndTests.test_empty_bank_messages`; `EndToEndTests.test_input_ending_early_exits_cleanly` | **PASS** — damaged or invalid records, failed saves, empty data, and early input termination are handled without losing in-memory consistency or raising an uncaught traceback. |
| Data persistence | `StorageTests.test_data_survives_restart`; `EndToEndTests.test_full_session_with_invalid_input_and_restart`; `TestDeleteEdit.test_tests_do_not_touch_project_data` | **PASS** — saved data remains available after reopening the store or restarting the application, and tests isolate their temporary data from project data. |

## Verification record

Run with `python -m unittest discover tests -v`.

| Date | Python | Result |
| --- | --- | --- |
| 2026-10-22 | 3.13.5 | **PASS** — 31 tests ran successfully. |
| 2026-10-29 | 3.14.8 | **PASS** — 50 tests ran successfully. |
| 2026-11-17 | 3.13.5 | **PASS** — 77 tests ran successfully. |

As new feature pull requests arrive, add rows for their new features to the functional evaluation cases table, including the relevant tests and their expected and actual results.

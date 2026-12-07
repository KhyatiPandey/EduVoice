import unittest
from unittest.mock import patch

import offline_assistant


SAMPLE = {
    "timetable": [{"day": "Monday", "subject": "Python", "time": "12:00 PM"}],
    "exams": [{"subject": "Python", "date": "Wednesday", "time": "2:00 PM"}],
    "assignments": [{"subject": "Python", "deadline": "Monday"}],
    "subjects": [{"code": "CSE101", "name": "Python Programming", "faculty": "Faculty A"}],
    "notices": [{"title": "Library Notice", "details": "Library timing update", "date": "2026-12-01"}],
}


class OfflineAssistantTests(unittest.TestCase):
    def setUp(self):
        self.data_patch = patch.object(offline_assistant, "get_college_data", return_value=SAMPLE)
        self.data_patch.start()

    def tearDown(self):
        self.data_patch.stop()

    def test_exam_answer(self):
        self.assertIn("Wednesday at 2:00 PM", offline_assistant.answer_from_database("When is my Python exam?"))

    def test_assignment_answer(self):
        self.assertIn("Monday", offline_assistant.answer_from_database("Python assignment deadline"))

    def test_timetable_answer(self):
        self.assertIn("Python at 12:00 PM", offline_assistant.answer_from_database("Show timetable"))

    def test_unknown_college_fact_is_not_invented(self):
        self.assertEqual("I don't have that information.", offline_assistant.answer_from_database("What is my attendance?"))

    def test_latest_notices_do_not_match_exam_keyword_inside_latest(self):
        answer = offline_assistant.answer_from_database("What are the latest college notices?")
        self.assertIn("Active college notices:", answer)
        self.assertIn("Library Notice", answer)

    def test_exam_notice_is_treated_as_notice_query(self):
        answer = offline_assistant.answer_from_database("Show me the latest exam notice")
        self.assertIn("Active college notices:", answer)
        self.assertIn("Library Notice", answer)

    def test_general_question_is_left_for_ai(self):
        self.assertIsNone(offline_assistant.answer_from_database("Explain photosynthesis"))


if __name__ == "__main__":
    unittest.main()

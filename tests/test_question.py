# type: ignore[no-untyped-def]
# pylint: disable=R0801
"""Tests for the question service."""

import unittest
from unittest.mock import Mock

from app.application import question as app_question
from app.domain.question import Question


class TestQuestionService(unittest.TestCase):
    """Tests for the question service."""

    def setUp(self):
        self.repository_mock = Mock()
        self.service_mock = app_question.Service(self.repository_mock)

    def test_get_all_questions(self):
        """Test the call to the repository to get all questions"""
        # Arrange
        data = [
            {
                "id": 1,
                "brand": "brand",
                "name": "question_1",
                "prompt": "prompt 1",
                "question": "question",
                "yes_or_no": True,
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
            {
                "id": 2,
                "brand": "brand",
                "name": "question_2",
                "prompt": "prompt 2",
                "question": "question",
                "yes_or_no": True,
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
            {
                "id": 3,
                "brand": "brand",
                "name": "question_3",
                "prompt": "prompt 3",
                "question": "question",
                "yes_or_no": True,
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
        ]
        expected_questions = [
            Question.from_dict(data[0]),
            Question.from_dict(data[1]),
            Question.from_dict(data[2]),
        ]

        self.repository_mock.find_all.return_value = expected_questions

        # Act
        questions = self.service_mock.get_all_questions()

        # Assert
        self.assertEqual(questions, expected_questions)

    def test_create_question(self):
        """Test the call to the repository to add a question"""
        # Arrange
        expected_question_to_add = Question(
            id=0,
            brand="brand",
            name="question_3",
            question="question about mandates",
            prompt="prompt 4",
            yes_or_no=True,
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        # Act
        self.service_mock.create_question(
            "brand", "question_3", "question about mandates", "prompt 4", True
        )

        # Assert
        self.repository_mock.add.assert_called_once_with(expected_question_to_add)

    def test_delete_question(self):
        """Test the call to the repository to delete a question"""
        # Act
        self.service_mock.delete_question(1)

        # Assert
        self.repository_mock.remove.assert_called_once_with(1)

    def test_update_question(self):
        """Test the call to the repository to update a question"""
        # Arrange
        expected_question_to_update = Question(
            id=4,
            brand="brand",
            name="question_3",
            question="question about mandates",
            prompt="prompt 4",
            yes_or_no=True,
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        # Act
        self.service_mock.update_question(
            4, "brand", "question_3", "question about mandates", "prompt 4", True
        )

        # Assert
        self.repository_mock.update.assert_called_once_with(
            4, expected_question_to_update
        )

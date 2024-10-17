# type: ignore[no-untyped-def]
# pylint: disable=R0801

"""Tests for the QuestionRepository class in the app.storage.mysql.question module"""

import unittest
from datetime import datetime
from unittest.mock import Mock
from mysql import connector

from app.domain.question import Question
from app.storage import repository
from app.storage.mysql.question import QuestionRepository


class TestQuestionRepository(unittest.TestCase):
    """Tests for the QuestionRepository class"""

    def setUp(self):
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository_mock = QuestionRepository(self.connection_mock)

    def test_find_all_success(self):
        """Test the call to the repository to get all questions"""
        # Arrange
        question_expected = [
            Question(
                1,
                "name",
                "question",
                "prompt",
                True,
                datetime(2024, 1, 1),
                datetime(2024, 1, 9),
                None,
            )
        ]
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [
            (
                1,
                "name",
                "question",
                "prompt",
                True,
                datetime(2024, 1, 1),
                datetime(2024, 1, 9),
                None,
            )
        ]

        # Act
        question_resulted = self.repository_mock.find_all()

        # Assert
        self.assertEqual(question_expected, question_resulted)

    def test_find_all_connection_error(self):
        # pylint: disable=R0801
        """Test the call to the repository to get all questions and
        raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_all_error(self):
        """Test the call to the repository to get all questions and
        raise an error when a MySQL error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        self.assertEqual(str(context.exception), "could not fetch questions")

    def test_add_success(self):
        """Test the call to the repository to add a question
        and check if the cursor was called"""
        # Arrange
        question = Question(
            1,
            "name",
            "question",
            "prompt",
            True,
            datetime(2024, 1, 1),
            datetime(2024, 1, 9),
            None,
        )
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.lastrowid = 1

        # Act
        self.repository_mock.add(question)

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_add_connection_error(self):
        """Test the call to the repository to add a question
        and raise an error when the connection is not established"""
        # Arrange
        question_expected = Question(
            1,
            "name",
            "question",
            "prompt",
            True,
            datetime(2024, 1, 1),
            datetime(2024, 1, 9),
            None,
        )
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(question_expected)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_add_error(self):
        """Test the call to the repository to add a question
        and raise an error when a MySQL error occurs"""
        # Arrange
        question_expected = Question(
            1,
            "name",
            "question",
            "prompt",
            True,
            datetime(2024, 1, 1),
            datetime(2024, 1, 9),
            None,
        )
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(question_expected)

        self.assertEqual(str(context.exception), "could not create new question")

    def test_remove_success(self):
        """Test the call to the repository to delete a question"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1

        # Act
        self.repository_mock.remove(1)

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_remove_connection_error(self):
        """Test the call to the repository to delete a question
        and raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_remove_not_found_error(self):
        """Test the call to the repository to delete a question
        and raise an error when the question is not found"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        # Act and Assert
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "no question with id=1 was found")

    def test_remove_error(self):
        """Test the call to the repository to delete a question
        and raise an error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "could not remove question")

    def test_update_success(self):
        """Test the call to the repository to update a question"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1

        # Act
        self.repository_mock.update(
            1,
            Question(
                1,
                "name",
                "question",
                "prompt",
                True,
                datetime(2024, 1, 1),
                datetime(2024, 1, 9),
                None,
            ),
        )

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_update_connection_error(self):
        """Test the call to the repository to update a question
        and raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(
                1,
                Question(
                    1,
                    "name",
                    "question",
                    "prompt",
                    True,
                    datetime(2024, 1, 1),
                    datetime(2024, 1, 9),
                    None,
                ),
            )

        self.assertEqual(str(context.exception), "Database connection error")

    def test_update_not_found_error(self):
        """Test the call to the repository to update a question
        and raise an error when the question is not found"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        # Act and Assert
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.update(
                1,
                Question(
                    1,
                    "name",
                    "question",
                    "prompt",
                    True,
                    datetime(2024, 1, 1),
                    datetime(2024, 1, 9),
                    None,
                ),
            )

        self.assertEqual(str(context.exception), "no question with id=1 was found")

    def test_update_error(self):
        """Test the call to the repository to update a question
        and raise an error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(
                1,
                Question(
                    1,
                    "name",
                    "question",
                    "prompt",
                    True,
                    datetime(2024, 1, 1),
                    datetime(2024, 1, 9),
                    None,
                ),
            )

        self.assertEqual(str(context.exception), "could not update question")


if __name__ == "__main__":
    unittest.main()

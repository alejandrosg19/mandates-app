import unittest
from app.domain.question import Question
from app.storage.mysql.question import QuestionRepository
from datetime import datetime
from mysql import connector
from unittest.mock import Mock
from app.storage import repository


class TestQuestionRepository(unittest.TestCase):
    def setUp(self):
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository_mock = QuestionRepository(self.connection_mock)

    def test_find_all_success(self):
        question_expected = [Question(1, "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [(1, "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        question_resulted = self.repository_mock.find_all()
        self.assertEqual(question_expected, question_resulted)

    def test_find_all_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_all_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        self.assertEqual(str(context.exception), "could not fetch questions")

    def test_add_success(self):
        question = Question("id_1", "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = True
        self.repository_mock.add(question)

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_add_connection_error(self):
        question_expected = Question("id_1", "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(question_expected)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_add_error(self):
        question_expected = Question("id_1", "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(question_expected)

        self.assertEqual(str(context.exception), "could not create new question")

    def test_remove_success(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1
        self.repository_mock.remove(1)

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_remove_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_remove_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "no question with id=1 was found")

    def test_remove_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "could not remove question")

    def test_update_success(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1
        self.repository_mock.update(1, Question(1, "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_update_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(
                1, Question(1, "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None)
            )

        self.assertEqual(str(context.exception), "Database connection error")

    def test_update_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.update(
                1, Question(1, "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None)
            )

        self.assertEqual(str(context.exception), "no question with id=1 was found")

    def test_update_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(
                1, Question(1, "name", "question", "prompt", True, datetime(2024, 1, 1), datetime(2024, 1, 9), None)
            )

        self.assertEqual(str(context.exception), "could not update question")


if __name__ == "__main__":
    unittest.main()

# type: ignore[no-untyped-def]
# pylint: disable=W0622,C0103,W0221,R0913
"""Test cases for QuestionBlueprint"""

import unittest
import json
from unittest.mock import patch, Mock
from app import create_app
from app.storage import repository


class TestQuestionBlueprint(unittest.TestCase):
    """Test cases for QuestionBlueprint"""

    @patch('app.config.config.load')
    @patch('app._create_mysql_connection')
    @patch('app.application.question.Service')
    @patch('melitk.secrets.client.SecretClient.get_secret')
    @patch('app._create_drive_client')
    def setUp(self, mock_drive_client, mock_get_secret, mock_service, mock_create_mysql_connection, mock_config_load):
        """setUp for InsightDomainBlueprint"""

        mock_config_load.return_value = Mock()

        mock_connection = Mock()
        mock_create_mysql_connection.return_value = mock_connection

        self.mock_question_service = Mock()
        mock_service.return_value = self.mock_question_service

        mock_get_secret.return_value = "secret-value"
        mock_drive_client.return_value = Mock()

        self.app = create_app()

        self.client = self.app.test_client()
        self.app.testing = True

    def test_list_all_success(self):
        """Test to get all questions successfully"""
        # Arrange
        self.mock_question_service.get_all_questions.return_value = [
            {"id": 1, "name": "Question 1"},
            {"id": 2, "name": "Question 2"},
        ]

        # Act
        response = self.client.get('mandates/questions')

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [
            {"id": 1, "name": "Question 1"},
            {"id": 2, "name": "Question 2"},
        ])

    def test_list_all_not_found(self):
        """Test list_all questions when are not found"""
        # Arrange
        self.mock_question_service.get_all_questions.return_value = []

        # Act
        response = self.client.get('mandates/questions')

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [])

    def test_list_all_server_error(self):
        """Test list_all questions when there is a server error"""
        # Arrange
        self.mock_question_service.get_all_questions.side_effect = repository.RepositoryError

        # Act
        response = self.client.get('mandates/questions')

        # Assert
        self.assertEqual(response.status_code, 500)

    def test_create_success(self):
        """Test to create a new question successfully"""
        # Arrange
        self.mock_question_service.create_question.return_value = 1

        # Act
        response = self.client.post('mandates/questions', json={"name": "Question 1",
                                                                "question": "Question 1",
                                                                "prompt": "Prompt 1",
                                                                "yes_or_no": True})

        # Assert
        self.assertEqual(response.status_code, 201)
        self.assertEqual(json.loads(response.data.decode('utf-8').rstrip('\n')), {"id": 1})

    def test_create_error(self):
        """Test to create a new question when there is an error"""
        # Arrange
        self.mock_question_service.create_question.side_effect = repository.RepositoryError

        # Act
        response = self.client.post('mandates/questions', json={"name": "Question 1",
                                                                "question": "Question 1",
                                                                "prompt": "Prompt 1",
                                                                "yes_or_no": True})

        # Assert
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.data.decode('utf-8'), "")

    def test_remove_success(self):
        """Test to remove an question successfully"""
        # Act
        response = self.client.delete('mandates/questions/1')

        # Assert
        self.assertEqual(response.status_code, 200)

    def test_remove_not_found(self):
        """Test to remove an question when it is not found"""
        # Arrange
        self.mock_question_service.delete_question.side_effect = repository.NotFoundError

        # Act
        response = self.client.delete('mandates/questions/1')

        # Assert
        self.assertEqual(response.status_code, 404)

    def test_remove_server_error(self):
        """Test to remove an question when there is a server error"""
        # Arrange
        self.mock_question_service.delete_question.side_effect = repository.RepositoryError

        # Act
        response = self.client.delete('mandates/questions/1')

        # Assert
        self.assertEqual(response.status_code, 500)


if __name__ == '__main__':
    unittest.main()

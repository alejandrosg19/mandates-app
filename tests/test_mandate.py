# type: ignore[no-untyped-def]
# pylint: disable=W0212
"""Test cases for MandateService"""

import unittest
from unittest.mock import patch
from unittest.mock import Mock, MagicMock

from app.config import config
from app.infra import assistants
from app.application import mandate
from app.domain.question import Question
from app.domain.insight_domain import InsightDomain

class TestMandateService(unittest.TestCase):
    """Test cases for MandateService"""

    def setUp(self):
        assistant_mock = Mock()
        domain_inf_return_value = assistants.Domain([assistants.DomainSource([assistants.DomainExtraData("id", "name")])])
        assistant_mock.get_domain_info = MagicMock(return_value=domain_inf_return_value)
        analysis_service_mock = Mock()
        domain_repository_mock = Mock()
        question_repository_mock = Mock()
        drive_client_mock = Mock()
        llm_config_mock = Mock()
        insight_service_config_mock = config.InsightService(
            url="http://example.com",
            api_client="test_client",
            user_name="test_user",
            read_timeout=3000,
            retry_delay=3000,
            retry_count=2
        )
        self.service_mock = mandate.Service(
            assistant_mock,
            analysis_service_mock,
            domain_repository_mock,
            question_repository_mock,
            drive_client_mock,
            llm_config_mock,
            insight_service_config_mock,
            mandate_folder="mock_mandate_folder"
        )
        self.service_mock.create_conversation = MagicMock(return_value='mock_conversation_id')
        self.service_mock.ask_question = MagicMock(return_value='mock_answer')
        self.service_mock.read_file_from_drive = MagicMock(return_value='mock_file_content \n mock_file_id')

    def test_ask_question(self):
        """Test ask_question"""
        # Arrange
        conversation_id = 'mock_conversation_id'
        question = 'The mandate is mandatory?'
        additional_prompt = 'Please provide a detailed answer.'
        yes_no_prompt = False

        # Act
        answer = self.service_mock.ask_question(conversation_id, question, additional_prompt, yes_no_prompt)

        # Assert
        self.assertEqual(answer, 'mock_answer')

    def test_ask_question_yes_no(self):
        """Test ask_question with yes_no_prompt"""
        # Arrange
        conversation_id = 'mock_conversation_id'
        question = 'The mandate is mandatory?'
        additional_prompt = 'Please provide a yes or no answer.'
        yes_no_prompt = True

        self.service_mock.ask_question = MagicMock(return_value='yes')

        # Act
        answer = self.service_mock.ask_question(conversation_id, question, additional_prompt, yes_no_prompt)

        # Assert
        self.assertEqual(answer, 'yes')

        self.service_mock.ask_question = MagicMock(return_value='no')

        # Act
        answer = self.service_mock.ask_question(conversation_id, question, additional_prompt, yes_no_prompt)

        # Assert
        self.assertEqual(answer, 'no')
        
    def test_analize(self):
        """Test _analize"""
        # Arrange
        domains = [InsightDomain(1, 1, 'mock_name', "visa", None, None, None)]
        questions = [Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', False, None, None, None)]

        # Act
        with patch('app.infra.gdrive.upload_file', return_value=None):
            results = self.service_mock._analize(domains, questions, 1)

        # Assert
        self.assertEqual(
            results,
            {
                "elements": [
                    {
                        'questions': [{
                            'name': 'mock_question',
                            'answer': 'mock_answer'
                        }],
                        'brand': 'visa',
                        'file_name': 'mock_file_content ',
                        'file_url': ' mock_file_id',
                        'assistant_url': 'https://meli-gpt.adminml.com/c/new?provider=MeLi&model=mock_name',
                        'domain_name': 'mock_name'
                    }
                ],
                "share_link": None
            }
        )

    def test_analyze(self):
        """Test analyze"""
        # Arrange
        analyze_id = 'mock_analyze_id'
        releases_id = 1
        self.service_mock._analize = MagicMock(return_value=[{'mock_key': 'mock_value'}])

        # Act
        self.service_mock.analyze(analyze_id, releases_id)

        # Assert
        self.service_mock.analysis_service.create_analysis.assert_called_once_with(analyze_id, releases_id, [])
        self.service_mock.analysis_service.update_analysis.assert_called_once_with(analyze_id, releases_id, "finished", [{'mock_key': 'mock_value'}])

    def test_read_file_from_drive(self):
        """Test read_file_from_drive"""
        # Arrange
        file_id = 'mock_file_id'

        # Act
        content = self.service_mock.read_file_from_drive(file_id)

        # Assert
        self.assertEqual(content, 'mock_file_content \n mock_file_id')
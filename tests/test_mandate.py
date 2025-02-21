# type: ignore[no-untyped-def]
# pylint: disable=W0212
"""Test cases for MandateService"""

import unittest
from unittest.mock import Mock, MagicMock

from app.application import mandate
from app.domain.question import Question
from app.domain.insight_domain import InsightDomain
from app.infra import assistants
from app.config import config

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
        self.service_mock = mandate.Service(assistant_mock,
                                            analysis_service_mock,
                                            domain_repository_mock,
                                            question_repository_mock,
                                            drive_client_mock,
                                            llm_config_mock,
                                            insight_service_config_mock)
        self.service_mock.create_conversation = MagicMock(return_value='mock_conversation_id')
        self.service_mock.ask_question = MagicMock(return_value='mock_answer')
        self.service_mock.read_file_from_drive = MagicMock(return_value='mock_file_content \n mock_file_id')

    def test_get_all_domains(self):
        """Test get_all_domains"""
        # Arrange
        domains = [InsightDomain(1, 1, 'mock_name', "visa", None, None, None)]
        questions = [Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', False, None, None, None)]

        # Act
        results = self.service_mock._analize(domains, questions)

        # Assert
        self.assertEqual(results, [{'questions': [{
            'name': 'mock_question',
            'answer': 'mock_answer'}],
            'brand': 'visa',
            'file_name': 'mock_file_content ',
            'file_url': ' mock_file_id',
            'assistant_url': 'https://meli-gpt.adminml.com/c/new?provider=MeLi&model=mock_name',
            'domain_name': 'mock_name'}])

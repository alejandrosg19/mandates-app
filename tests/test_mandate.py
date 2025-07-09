# type: ignore[no-untyped-def]
# pylint: disable=W0212
"""Test cases for MandateService"""

import unittest
from unittest.mock import patch
from unittest.mock import Mock, MagicMock, ANY

from app.config import config
from app.infra import assistants
from app.application import mandate
from app.application import release
from app.domain.question import Question
from app.domain.insight_domain import InsightDomain

class TestMandateService(unittest.TestCase):
    """Test cases for MandateService"""

    def setUp(self):
        self.assistant_mock = Mock()
        domain_inf_return_value = assistants.Domain([assistants.DomainSource([assistants.DomainExtraData("id", "name")])])
        self.assistant_mock.get_domain_info = MagicMock(return_value=domain_inf_return_value)
        self.assistant_mock.chat = MagicMock(return_value='mock_answer')
        
        self.analysis_service_mock = Mock()
        self.domain_repository_mock = Mock()
        self.question_repository_mock = Mock()
        self.drive_client_mock = Mock()
        self.llm_config_mock = Mock()
        self.insight_service_config_mock = config.InsightService(
            url="http://example.com",
            api_client="test_client",
            user_name="test_user",
            read_timeout=3000,
            retry_delay=3000,
            retry_count=2
        )
        self.release_service_mock = Mock(spec=release.Service)
        self.service_mock = mandate.Service(
            self.assistant_mock,
            self.analysis_service_mock,
            self.domain_repository_mock,
            self.question_repository_mock,
            self.drive_client_mock,
            self.llm_config_mock,
            self.insight_service_config_mock,
            mandate_folder="mock_mandate_folder",
            release_service=self.release_service_mock
        )
        self.service_mock.read_file_from_drive = MagicMock(return_value='mock_file_content \n mock_file_id')
        
        self.service_mock.llm_client = Mock()

    def test_ask_question(self):
        """Test ask_question with LLM approach"""
        # given
        question = 'The mandate is mandatory?'
        additional_prompt = 'Please provide a detailed answer.'
        context = 'This is a sample document for testing.'
        yes_no_prompt = False

        mock_response = {"messages": [{"content": "This is a detailed answer"}]}
        self.service_mock.llm_client.generate_response = MagicMock(return_value=mock_response)

        # when
        answer = self.service_mock.ask_question(
            question=question,
            additional_prompt=additional_prompt,
            context=context,
            yes_no_prompt=yes_no_prompt
        )

        # then
        self.assertEqual(answer, 'This is a detailed answer')
        self.service_mock.llm_client.generate_response.assert_called_once()
        
    def test_ask_question_missing_params(self):
        """Test ask_question with missing required parameters"""
        with self.assertRaises(TypeError):
            self.service_mock.ask_question(additional_prompt="Test prompt", context="Test context")
        
        with self.assertRaises(mandate.MandateAnalysisError) as context:
            self.service_mock.ask_question(question="Test question", additional_prompt="Test prompt")
        self.assertIn("question and context are required", str(context.exception))
    
        mock_response = {"messages": [{"content": "Test answer"}]}
        self.service_mock.llm_client.generate_response = MagicMock(return_value=mock_response)
        
        result = self.service_mock.ask_question(
            question="Test question", 
            additional_prompt="Test prompt", 
            context="Test context"
        )
        self.assertEqual(result, "Test answer")

    def test_ask_question_message_formatting(self):
        """Test ask_question message formatting"""
        # given
        question = 'Is this document relevant?'
        additional_prompt = 'Consider the mandate context.'
        context = 'This is a sample document for testing.'
        
        mock_response = {"messages": [{"content": "Yes, this document is relevant."}]}
        self.service_mock.llm_client.generate_response = MagicMock(return_value=mock_response)
        
        # when
        answer = self.service_mock.ask_question(
            question=question,
            additional_prompt=additional_prompt,
            context=context
        )
        
        # then
        self.assertEqual(answer, "Yes, this document is relevant.")
        
        expected_prompt = self.service_mock._PROMPT % additional_prompt
        expected_messages = [{"role": "user", "content": expected_prompt.format(
            context=context,
            chat_history="",
            question=question
        )}]
        self.service_mock.llm_client.generate_response.assert_called_once_with(expected_messages)

    def test_ask_question_llm_retry(self):
        """Test ask_question LLM retries on failure"""
        # given
        question = 'Test question'
        additional_prompt = 'Test prompt'
        context = 'Test context'
        max_retries = 1
        
        self.service_mock.llm_client.generate_response = MagicMock()
        self.service_mock.llm_client.generate_response.side_effect = [
            Exception("API error"),  # First attempt fails
            {"messages": [{"content": "Success after retry"}]}
        ]
        
        # when
        with patch('time.sleep') as mock_sleep: 
            answer = self.service_mock.ask_question(
                question=question,
                additional_prompt=additional_prompt,
                context=context,
                max_retries=max_retries
            )
        
        # then
        self.assertEqual(answer, "Success after retry")
        self.assertEqual(self.service_mock.llm_client.generate_response.call_count, 2)
        mock_sleep.assert_called_once()
        
    def test_ask_question_llm_all_retries_fail(self):
        """Test ask_question when all LLM retries fail"""
        # given
        question = 'Test question'
        additional_prompt = 'Test prompt'
        context = 'Test context'
        max_retries = 1

        self.service_mock.llm_client.generate_response = MagicMock(side_effect=Exception("API error"))
        
        # when/then
        with patch('time.sleep'):
            with self.assertRaises(mandate.MandateAnalysisError) as context:
                self.service_mock.ask_question(
                    question=question,
                    additional_prompt=additional_prompt,
                    context=context,
                    max_retries=max_retries
                )
        
        self.assertIn("Failed to generate LLM response", str(context.exception))
        self.assertEqual(self.service_mock.llm_client.generate_response.call_count, max_retries + 1)

    def test_ask_question_yes_no_responses(self):
        """Test ask_question with yes_no_prompt for different answers"""
        # given
        question = 'Is the mandate mandatory?'
        additional_prompt = 'Test prompt'
        context = 'Test context'
        
        self.service_mock.llm_client.generate_response = MagicMock(return_value={"messages": [{"content": "Yes, it is mandatory."}]})
        answer = self.service_mock.ask_question(
            question=question,
            additional_prompt=additional_prompt,
            context=context,
            yes_no_prompt=True
        )
        self.assertEqual(answer, "Sí")
        
        self.service_mock.llm_client.generate_response = MagicMock(return_value={"messages": [{"content": "Sí, es obligatorio."}]})
        answer = self.service_mock.ask_question(
            question=question,
            additional_prompt=additional_prompt,
            context=context,
            yes_no_prompt=True
        )
        self.assertEqual(answer, "Sí")
        
        self.service_mock.llm_client.generate_response = MagicMock(return_value={"messages": [{"content": "No, it is not mandatory."}]})
        answer = self.service_mock.ask_question(
            question=question,
            additional_prompt=additional_prompt,
            context=context,
            yes_no_prompt=True
        )
        self.assertEqual(answer, "No")

        self.service_mock.llm_client.generate_response = MagicMock(return_value={"messages": [{"content": "It depends on the circumstances."}]})
        answer = self.service_mock.ask_question(
            question=question,
            additional_prompt=additional_prompt,
            context=context,
            yes_no_prompt=True
        )
        self.assertEqual(answer, "No")

    def test_analize(self):
        """Test _analize"""
        # given
        questions = [Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', False, None, None, None)]
        
        with patch('app.infra.gdrive.find_folder_by_name') as mock_find_folder, \
             patch('app.infra.gdrive.get_files_in_folder') as mock_get_files, \
             patch('app.infra.gdrive.upload_file', return_value='mock_share_link'), \
             patch.object(mandate.Service, 'ask_question', return_value='mock_answer'):
            
            mock_find_folder.side_effect = lambda client, name, parent_id: {
                '1': 'mock_period_folder_id',
                'TXT': 'mock_txt_folder_id',
                'Visa': 'mock_visa_folder_id',
                'Mastercard': 'mock_mastercard_folder_id'
            }.get(name, None)
            
            mock_get_files.return_value = [{'id': 'mock_file_id', 'name': 'mock_mandate_file'}]
            self.service_mock.drive_client.files().get_media().execute().decode.return_value = 'mock_file_content \n mock_file_id'
            
            # when
            results = self.service_mock._analize(questions, "1")

        # then
        self.assertEqual(len(results), 2)
        for result in results:
            self.assertEqual(result['share_link'], 'mock_share_link')
            
        visa_result = next((item for item in results if item['brand'] == 'Visa'), None)
        self.assertIsNotNone(visa_result)
        self.assertEqual(visa_result['domain_name'], 'visa-mock_mandate_file')
        
        visa_questions = visa_result.get('questions', [])
        self.assertTrue(len(visa_questions) > 0)
        if visa_questions:
            self.assertEqual(visa_questions[0]['name'], 'mock_question')
            self.assertEqual(visa_questions[0]['answer'], 'mock_answer')


    def test_analyze(self):
        """Test analyze"""
        # given
        analyze_id = 'mock_analyze_id'
        releases_id = 1
        self.service_mock._analize = MagicMock(return_value=[{'mock_key': 'mock_value'}])

        # when
        self.service_mock.analyze(analyze_id, releases_id)

        # then
        self.service_mock.analysis_service.create_analysis.assert_called_once_with(analyze_id, releases_id, [])
        self.service_mock.analysis_service.update_analysis.assert_called_once_with(analyze_id, releases_id, "finished", [{'mock_key': 'mock_value'}])

    def test_read_file_from_drive(self):
        """Test read_file_from_drive"""
        # given
        file_id = 'mock_file_id'

        # when
        content = self.service_mock.read_file_from_drive(file_id)

        # then
        self.assertEqual(content, 'mock_file_content \n mock_file_id')
        
    def test_process_question(self):
        """Test _process_question method"""
        # given
        question = Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', False, None, None, None)
        file_content = "This is a sample mandate document for testing."
        
        original_ask_question = self.service_mock.ask_question
        self.service_mock.ask_question = MagicMock(return_value="mock_answer")
        
        try:
            # when
            result = self.service_mock._process_question(question, file_content)
            
            # then
            self.assertEqual(result["name"], "mock_question")
            self.assertEqual(result["answer"], "mock_answer")

            self.assertEqual(self.service_mock.ask_question.call_count, 1)
            args, kwargs = self.service_mock.ask_question.call_args
            self.assertEqual(kwargs.get('question'), question.question)
            self.assertEqual(kwargs.get('additional_prompt'), question.prompt)
            self.assertEqual(kwargs.get('yes_no_prompt'), question.yes_or_no)
            self.assertEqual(kwargs.get('context'), file_content)
        finally:
            self.service_mock.ask_question = original_ask_question
        
    def test_process_question_yes_no(self):
        """Test _process_question method with yes/no question"""
        # given
        question = Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', True, None, None, None)
        file_content = "This is a sample mandate document for testing."

        self.service_mock.ask_question = MagicMock(return_value="Yes")
        
        # when
        result = self.service_mock._process_question(question, file_content)
        
        # then
        self.assertEqual(result["name"], "mock_question")
        self.assertEqual(result["answer"], "Yes")
        
        self.assertEqual(self.service_mock.ask_question.call_count, 1)
        args, kwargs = self.service_mock.ask_question.call_args
        self.assertEqual(kwargs.get('question'), question.question)
        self.assertEqual(kwargs.get('additional_prompt'), question.prompt)
        self.assertEqual(kwargs.get('yes_no_prompt'), True)
        self.assertEqual(kwargs.get('context'), file_content)

        self.service_mock.ask_question = MagicMock(return_value="No")
        result = self.service_mock._process_question(question, file_content)
        self.assertEqual(result["answer"], "No")

        self.service_mock.ask_question = MagicMock(return_value="Unclear")
        result = self.service_mock._process_question(question, file_content)
        self.assertEqual(result["answer"], "Unclear")
        
    def test_process_questions_for_mandate(self):
        """Test _process_questions_for_mandate method"""
        # given
        questions = [
            Question(1, "visa", 'question1', 'mock_domain', 'mock_status', False, None, None, None),
            Question(2, "mastercard", 'question2', 'mock_domain', 'mock_status', False, None, None, None),
            Question(3, "visa", 'question3', 'mock_domain', 'mock_status', True, None, None, None)
        ]
        file_content = "This is a sample mandate document for testing."
        brand = "Visa"
        
        self.service_mock._process_question = MagicMock(side_effect=[
            {"name": "question1", "answer": "answer1"},
            {"name": "question3", "answer": "Yes"}
        ])
        
        # when
        results = self.service_mock._process_questions_for_mandate(questions, file_content, brand, "test.txt")
        
        # then
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["name"], "question1")
        self.assertEqual(results[0]["answer"], "answer1")
        self.assertEqual(results[1]["name"], "question3")
        self.assertEqual(results[1]["answer"], "Yes")
        
    def test_extract_metadata_from_file_content(self):
        """Test _extract_metadata_from_file_content method"""
        # given
        file_content = "Title: Test Mandate\nURL: https://example.com/mandate\nOther content"
        file_name = "test_mandate.txt"
        
        # when
        file_name_result, file_url = self.service_mock._extract_metadata_from_file_content(file_content, file_name)
        
        # then
        self.assertEqual(file_name_result, "Test Mandate")
        self.assertEqual(file_url, "https://example.com/mandate")

        file_content = "No metadata here\nJust some text"
        file_name_result, file_url = self.service_mock._extract_metadata_from_file_content(file_content, file_name)
        self.assertEqual(file_name_result, "test_mandate.txt")
        self.assertEqual(file_url, "")
        
    @patch('tempfile.NamedTemporaryFile')
    @patch('os.unlink')
    @patch('app.infra.gdrive.upload_file')
    def test_export_results_to_csv(self, mock_upload_file, mock_unlink, mock_tempfile):
        """Test _export_results_to_csv method"""
        # given
        data = [
            {
                "brand": "Visa",
                "domain_name": "visa-test",
                "file_name": "test.txt",
                "file_url": "https://example.com/test.txt",
                "questions": [{"name": "q1", "answer": "a1"}]
            }
        ]
        release_id = 123
        mock_tempfile.return_value.__enter__.return_value.name = "/tmp/mockfile.csv"
        mock_upload_file.return_value = "https://drive.google.com/shared-link"
        
        # when
        result = self.service_mock._export_results_to_csv(data, release_id)
        
        # then
        self.assertEqual(result, "https://drive.google.com/shared-link")
        mock_upload_file.assert_called_once()
        mock_unlink.assert_called_once_with("/tmp/mockfile.csv")
        
        self.assertEqual(data[0]["share_link"], "https://drive.google.com/shared-link")
        
    def test_analyze_error_handling(self):
        """Test error handling in analyze method"""
        # given
        analyze_id = 'mock_analyze_id'
        releases_id = 1
        release_obj = Mock()
        release_obj.name = "2023Q1"
        self.service_mock.release_service.get_release_by_id = MagicMock(return_value=release_obj)
        self.service_mock._analize = MagicMock(side_effect=mandate.MandateAnalysisError("Analysis failed"))
        
        # when
        with self.assertRaises(mandate.MandateAnalysisError):
            self.service_mock.analyze(analyze_id, releases_id)

        # then
        self.service_mock.analysis_service.update_analysis.assert_called_with(
            analyze_id, releases_id, "failed", []
        )
        
        self.service_mock._analize = MagicMock(side_effect=ValueError("Unexpected error"))
        self.service_mock.analysis_service.update_analysis.reset_mock()
        
        # when
        with self.assertRaises(mandate.MandateAnalysisError):
            self.service_mock.analyze(analyze_id, releases_id)

        # then
        self.service_mock.analysis_service.update_analysis.assert_called_with(
            analyze_id, releases_id, "failed", []
        )
        
    def test_export_analysis_to_csv(self):
        """Test _export_analysis_to_csv method"""
        # given
        data = [
            {
                "brand": "Visa",
                "domain_name": "visa-domain",
                "file_name": "visa_file.txt",
                "file_url": "https://example.com/visa_file.txt",
                "assistant_url": "https://assistant.com/visa",
                "questions": [
                    {"name": "Question1", "answer": "Answer1"},
                    {"name": "Question2", "answer": "Answer2"}
                ]
            },
            {
                "brand": "Mastercard",
                "domain_name": "mastercard-domain",
                "file_name": "mastercard_file.txt",
                "file_url": "https://example.com/mastercard_file.txt",
                "assistant_url": "https://assistant.com/mastercard",
                "questions": [
                    {"name": "Question1", "answer": "Answer3"},
                    {"name": "Question3", "answer": "Answer4"}
                ]
            }
        ]
        csv_path = "/tmp/test.csv"
        mock_file = MagicMock()
        mock_dict_writer = MagicMock()
        
        # when
        with patch('builtins.open', return_value=mock_file) as mock_open, \
             patch('csv.DictWriter', return_value=mock_dict_writer) as mock_csv_dict_writer:
            self.service_mock._export_analysis_to_csv(data, csv_path)
        
        # then
        mock_open.assert_called_once_with(csv_path, "w", newline="", encoding="utf-8")
        mock_csv_dict_writer.assert_called_once()
        mock_dict_writer.writeheader.assert_called_once()
        self.assertEqual(mock_dict_writer.writerow.call_count, len(data))
        
    def test_analize_error_handling(self):
        """Test error handling in _analize method"""
        # given
        questions = [Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', False, None, None, None)]
        
        # when/then
        with self.assertRaises(mandate.MandateAnalysisError) as context:
            self.service_mock._analize(questions)
        
        self.assertIn("Period folder name is required", str(context.exception))
        
        with patch('app.infra.gdrive.find_folder_by_name', return_value=None):
            with self.assertRaises(mandate.MandateAnalysisError) as context:
                self.service_mock._analize(questions, "non_existent_folder")
            
            self.assertIn("Period folder", str(context.exception))
            self.assertIn("not found", str(context.exception))
        
        with patch('app.infra.gdrive.find_folder_by_name') as mock_find_folder:
            mock_find_folder.side_effect = lambda client, name, parent_id: {
                'non_existent_folder': 'mock_period_folder_id',
                'TXT': None
            }.get(name, None)
            
            with self.assertRaises(mandate.MandateAnalysisError) as context:
                self.service_mock._analize(questions, "non_existent_folder")
            
            self.assertIn("TXT folder not found", str(context.exception))
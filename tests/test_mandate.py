# type: ignore[no-untyped-def]
# pylint: disable=W0212
"""Test cases for MandateService"""

import unittest
import datetime as dt
from unittest.mock import patch
from unittest.mock import Mock, MagicMock, ANY

from app.config import config
from app.infra import assistants
from app.application import mandate
from app.application import release
from app.domain.question import Question
from app.domain.mandate import Mandate
from app.domain.insight_domain import InsightDomain

class TestMandateService(unittest.TestCase):
    """Test cases for MandateService"""
    
    @patch('melitk.workqueues.worker.new_workqueue_worker')
    @patch('app.config.config.load')
    def setUp(self, mock_config_load, mock_new_workqueue_worker):
        mock_worker = Mock()
        mock_new_workqueue_worker.return_value = mock_worker
        
        mock_config = Mock()
        mock_config.worker.group = 'test_group'
        mock_config_load.return_value = mock_config

        self.assistant_mock = Mock()
        domain_inf_return_value = assistants.Domain([assistants.DomainSource([assistants.DomainExtraData("id", "name")])])
        self.assistant_mock.get_domain_info = MagicMock(return_value=domain_inf_return_value)
        self.assistant_mock.chat = MagicMock(return_value='mock_answer')
        
        self.analysis_service_mock = Mock()
        self.domain_repository_mock = Mock()
        self.question_repository_mock = Mock()
        self.drive_client_mock = Mock()
        self.llm_config_mock = Mock()
        self.llm_config_mock.__dict__ = {
            'model': 'test-model',
            'temperature': 0.7,
            'max_tokens': 1000
        }
        self.insight_service_config_mock = config.InsightService(
            url="http://example.com",
            api_client="test_client",
            user_name="test_user",
            read_timeout=3000,
            retry_delay=3000,
            retry_count=2
        )
        self.release_service_mock = Mock(spec=release.Service)
        self.mandate_repository_mock = Mock()
        self.ctx_mock = {'user_id': 'test_user', 'session_id': 'test_session'}
        
        self.service_mock = mandate.Service(
            analysis_service=self.analysis_service_mock,
            domain_repository=self.domain_repository_mock,
            question_repository=self.question_repository_mock,
            drive_client=self.drive_client_mock,
            llm_config=self.llm_config_mock,
            insight_service_config=self.insight_service_config_mock,
            mandate_folder="mock_mandate_folder",
            release_service=self.release_service_mock,
            conversation_service=None,
            mandate_repository=self.mandate_repository_mock,
            ctx=self.ctx_mock
        )
        self.service_mock.read_file_from_drive = MagicMock(return_value='mock_file_content \n mock_file_id')
        
        self.service_mock.llm_client = Mock()
        self.service_mock.ctx = self.ctx_mock

    def test_ask_question(self):
        """Test ask_question with LLM approach"""
        # Arrange
        question = 'The mandate is mandatory?'
        additional_prompt = 'Please provide a detailed answer.'
        context = 'This is a sample document for testing.'
        yes_no_prompt = False

        mock_response = {"messages": [{"content": "This is a detailed answer"}]}
        self.service_mock.llm_client.generate_response = MagicMock(return_value=mock_response)

        # Act
        answer = self.service_mock.ask_question(
            question=question,
            additional_prompt=additional_prompt,
            context=context,
            yes_no_prompt=yes_no_prompt
        )

        # Assert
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
        # Arrange
        question = 'Is this document relevant?'
        additional_prompt = 'Consider the mandate context.'
        context = 'This is a sample document for testing.'
        
        mock_response = {"messages": [{"content": "Yes, this document is relevant."}]}
        self.service_mock.llm_client.generate_response = MagicMock(return_value=mock_response)
        
        # Act
        answer = self.service_mock.ask_question(
            question=question,
            additional_prompt=additional_prompt,
            context=context
        )
        
        # Assert
        self.assertEqual(answer, "Yes, this document is relevant.")
        
        expected_prompt = self.service_mock._PROMPT % additional_prompt
        expected_messages = [{"role": "user", "content": expected_prompt.format(
            context=context,
            chat_history="",
            question=question
        )}]
        self.service_mock.llm_client.generate_response.assert_called_once_with(expected_messages, self.ctx_mock)

    def test_ask_question_llm_retry(self):
        """Test ask_question LLM retries on failure"""
        # Arrange
        question = 'Test question'
        additional_prompt = 'Test prompt'
        context = 'Test context'
        max_retries = 1
        
        self.service_mock.llm_client.generate_response = MagicMock()
        self.service_mock.llm_client.generate_response.side_effect = [
            Exception("API error"),  # First attempt fails
            {"messages": [{"content": "Success after retry"}]}
        ]
        
        # Act
        with patch('time.sleep') as mock_sleep: 
            answer = self.service_mock.ask_question(
                question=question,
                additional_prompt=additional_prompt,
                context=context,
                max_retries=max_retries
            )
        
        # Assert
        self.assertEqual(answer, "Success after retry")
        self.assertEqual(self.service_mock.llm_client.generate_response.call_count, 2)
        mock_sleep.assert_called_once()
        
    def test_ask_question_llm_all_retries_fail(self):
        """Test ask_question when all LLM retries fail"""
        # Arrange
        question = 'Test question'
        additional_prompt = 'Test prompt'
        context = 'Test context'
        max_retries = 1

        self.service_mock.llm_client.generate_response = MagicMock(side_effect=Exception("API error"))
        
        # Act & Assert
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
        # Arrange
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
        # Arrange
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
            
            # Act
            results = self.service_mock._analize(questions, "1")

        # Assert
        self.assertEqual(len(results), 2)
        for result in results:
            self.assertEqual(result['share_link'], 'mock_share_link')
            
        visa_result = next((item for item in results if item['brand'] == 'Visa'), None)
        self.assertIsNotNone(visa_result)
        self.assertIsNotNone(visa_result['mandate_id'])
        self.assertTrue(len(visa_result['mandate_id']) > 0)
        self.assertTrue(all(c in '0123456789abcdef' for c in visa_result['mandate_id']))
        
        visa_questions = visa_result.get('questions', [])
        self.assertTrue(len(visa_questions) > 0)
        if visa_questions:
            self.assertEqual(visa_questions[0]['name'], 'mock_question')
            self.assertEqual(visa_questions[0]['answer'], 'mock_answer')


    def test_analyze(self):
        """Test analyze"""
        # Arrange
        analyze_id = 'mock_analyze_id'
        releases_id = 1
        self.service_mock._analize = MagicMock(return_value=[{'mock_key': 'mock_value'}])

        # Act
        self.service_mock.analyze(analyze_id, releases_id, self.ctx_mock)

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
        
    def test_process_question(self):
        """Test _process_question method"""
        # Arrange
        question = Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', False, None, None, None)
        file_content = "This is a sample mandate document for testing."
        
        original_ask_question = self.service_mock.ask_question
        self.service_mock.ask_question = MagicMock(return_value="mock_answer")
        
        try:
            # Act
            result = self.service_mock._process_question(question, file_content)
            
            # Assert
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
        # Arrange
        question = Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', True, None, None, None)
        file_content = "This is a sample mandate document for testing."

        self.service_mock.ask_question = MagicMock(return_value="Yes")
        
        # Act
        result = self.service_mock._process_question(question, file_content)
        
        # Assert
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
        # Arrange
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
        
        # Act
        results = self.service_mock._process_questions_for_mandate(questions, file_content, brand, "test.txt")
        
        # Assert
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["name"], "question1")
        self.assertEqual(results[0]["answer"], "answer1")
        self.assertEqual(results[1]["name"], "question3")
        self.assertEqual(results[1]["answer"], "Yes")
        
    def test_extract_metadata_from_file_content(self):
        """Test _extract_metadata_from_file_content method"""
        # Arrange
        file_content = "Title: Test Mandate\nURL: https://example.com/mandate\nOther content"
        file_name = "test_mandate.txt"
        
        # Act
        file_name_result, file_url = self.service_mock._extract_metadata_from_file_content(file_content, file_name)
        
        # Assert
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
        # Arrange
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
        
        # Act
        result = self.service_mock._export_results_to_csv(data, release_id)
        
        # Assert
        self.assertEqual(result, "https://drive.google.com/shared-link")
        mock_upload_file.assert_called_once()
        mock_unlink.assert_called_once_with("/tmp/mockfile.csv")
        
        self.assertEqual(data[0]["share_link"], "https://drive.google.com/shared-link")
        
    def test_analyze_error_handling(self):
        """Test error handling in analyze method"""
        # Arrange
        analyze_id = 'mock_analyze_id'
        releases_id = 1
        release_obj = Mock()
        release_obj.name = "2023Q1"
        self.service_mock.release_service.get_release_by_id = MagicMock(return_value=release_obj)
        self.service_mock._analize = MagicMock(side_effect=mandate.MandateAnalysisError("Analysis failed"))
        
        # Act
        with self.assertRaises(mandate.MandateAnalysisError):
            self.service_mock.analyze(analyze_id, releases_id, self.ctx_mock)

        # Assert
        self.service_mock.analysis_service.update_analysis.assert_called_with(
            analyze_id, releases_id, "failed", []
        )
        
        self.service_mock._analize = MagicMock(side_effect=ValueError("Unexpected error"))
        self.service_mock.analysis_service.update_analysis.reset_mock()
        
        # Act
        with self.assertRaises(mandate.MandateAnalysisError):
            self.service_mock.analyze(analyze_id, releases_id, self.ctx_mock)

        # Assert
        self.service_mock.analysis_service.update_analysis.assert_called_with(
            analyze_id, releases_id, "failed", []
        )
        
    def test_export_analysis_to_csv(self):
        """Test _export_analysis_to_csv method"""
        # Arrange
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
        
        # Act
        with patch('builtins.open', return_value=mock_file) as mock_open, \
             patch('csv.DictWriter', return_value=mock_dict_writer) as mock_csv_dict_writer:
            self.service_mock._export_analysis_to_csv(data, csv_path)
        
        # Assert
        mock_open.assert_called_once_with(csv_path, "w", newline="", encoding="utf-8")
        mock_csv_dict_writer.assert_called_once()
        mock_dict_writer.writeheader.assert_called_once()
        self.assertEqual(mock_dict_writer.writerow.call_count, len(data))
        
    def test_analize_error_handling(self):
        """Test error handling in _analize method"""
        # Arrange
        questions = [Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', False, None, None, None)]
        release_id = 123
        
        # Act & Assert - Missing period folder name
        with self.assertRaises(mandate.MandateAnalysisError) as context:
            self.service_mock._analize(questions)
        
        self.assertIn("Period folder name is required", str(context.exception))
        
        # Act & Assert - Period folder not found
        with patch('app.infra.gdrive.find_folder_by_name', return_value=None):
            with self.assertRaises(mandate.MandateAnalysisError) as context:
                self.service_mock._analize(questions, "non_existent_folder", release_id)
            
            self.assertIn("Period folder", str(context.exception))
            self.assertIn("not found", str(context.exception))
        
        # Act & Assert - TXT folder not found
        with patch('app.infra.gdrive.find_folder_by_name') as mock_find_folder:
            mock_find_folder.side_effect = lambda client, name, parent_id: {
                'non_existent_folder': 'mock_period_folder_id',
                'TXT': None
            }.get(name, None)
            
            with self.assertRaises(mandate.MandateAnalysisError) as context:
                self.service_mock._analize(questions, "non_existent_folder", release_id)
            
            self.assertIn("TXT folder not found", str(context.exception))
            
    def test_mandate_repository_interactions(self):
        """Test mandate repository interactions in _analize method"""
        # Arrange
        questions = [Question(1, "visa", 'mock_question', 'mock_domain', 'mock_status', False, None, None, None)]
        release_id = 123
        file_content = "Title: Test Mandate\nURL: https://example.com/mandate\nContent text"

        with patch('app.infra.gdrive.find_folder_by_name') as mock_find_folder, \
             patch('app.infra.gdrive.get_files_in_folder') as mock_get_files, \
             patch('app.infra.gdrive.upload_file', return_value='mock_share_link'), \
             patch.object(mandate.Service, '_process_questions_for_mandate', return_value=[{"name": "question", "answer": "answer"}]), \
             patch.object(mandate.Service, '_export_results_to_csv', return_value="share_link"):
            
            mock_find_folder.side_effect = lambda client, name, parent_id: {
                'period_folder': 'mock_period_folder_id',
                'TXT': 'mock_txt_folder_id',
                'Visa': 'mock_visa_folder_id',
                'Mastercard': 'mock_mastercard_folder_id'
            }.get(name, None)
            
            mock_get_files.return_value = [{'id': 'mock_file_id', 'name': 'mock_mandate_file.txt'}]
            get_media_mock = MagicMock()
            get_media_mock.execute.return_value = file_content.encode('utf-8')
            self.service_mock.drive_client.files().get_media.return_value = get_media_mock
            
            now = dt.datetime.now(dt.timezone.utc)
            
            with patch.object(self.mandate_repository_mock, 'add') as mock_add, \
                 patch.object(self.mandate_repository_mock, 'update') as mock_update, \
                 patch.object(self.mandate_repository_mock, 'find_by_id') as mock_find_by_id, \
                 patch('datetime.datetime') as mock_dt:
                
                mock_dt.now.return_value = now
                
                mock_find_by_id.return_value = None
                
                self.service_mock._analize(questions, "period_folder", release_id)
                
                self.assertEqual(mock_add.call_count, 2)
                
                mandates_added = [call_args[0][0] for call_args in mock_add.call_args_list]
                
                visa_mandate = next((m for m in mandates_added if m.brand == "Visa"), None)
                self.assertIsNotNone(visa_mandate)
                self.assertEqual(visa_mandate.file_name, "Test Mandate")
                self.assertEqual(visa_mandate.file_url, "https://example.com/mandate")
                self.assertEqual(visa_mandate.file_content, file_content)
                self.assertEqual(visa_mandate.release_id, release_id)
                
                mc_mandate = next((m for m in mandates_added if m.brand == "Mastercard"), None)
                self.assertIsNotNone(mc_mandate)
                self.assertEqual(mc_mandate.file_name, "Test Mandate")
                self.assertEqual(mc_mandate.file_url, "https://example.com/mandate")
                self.assertEqual(mc_mandate.file_content, file_content)
                self.assertEqual(mc_mandate.release_id, release_id)
                
                mock_add.reset_mock()
                mock_update.reset_mock()
                mock_find_by_id.reset_mock()
                
                existing_mandate = Mandate(
                    id="existing-id",
                    brand="Visa",
                    file_name="Old Name",
                    file_url="https://old.url",
                    file_content="Old content",
                    created_at=now,
                    updated_at=now,
                    last_analyzed_at=now,
                    release_id=100
                )
                
                mock_find_by_id.return_value = existing_mandate
                
                # Act
                self.service_mock._analize(questions, "period_folder", release_id)
                
                # Assert
                self.assertEqual(mock_update.call_count, 2)
                self.assertEqual(existing_mandate.file_content, file_content)
                self.assertEqual(existing_mandate.file_url, "https://example.com/mandate")
                self.assertEqual(existing_mandate.updated_at, now)
                self.assertEqual(existing_mandate.last_analyzed_at, now)
    
    def test_export_results_to_csv_failure(self):
        """Test failure scenarios in _export_results_to_csv method"""
        # Arrange
        data = [{"brand": "Visa", "file_name": "test.txt"}]
        release_id = 123
        
        # Act
        result = self.service_mock._export_results_to_csv([], release_id)
        
        # Assert
        self.assertIsNone(result)
        
        # Case 2: No mandate folder provided
        # Arrange
        original_folder = self.service_mock.mandate_folder
        self.service_mock.mandate_folder = None
        
        # Act
        result = self.service_mock._export_results_to_csv(data, release_id)
        
        # Assert
        self.assertIsNone(result)

        self.service_mock.mandate_folder = original_folder
        
        # Case 3: Exception during export
        # Arrange
        with patch('tempfile.NamedTemporaryFile') as mock_tempfile:
            mock_tempfile.side_effect = Exception("Mock export error")
            
            # Act
            result = self.service_mock._export_results_to_csv(data, release_id)
            
            # Assert
            self.assertIsNone(result)
    
    def test_export_analysis_to_csv_edge_cases(self):
        """Test edge cases in _export_analysis_to_csv method"""
        # Arrange
        # Case 1: Empty questions list
        data_empty_questions = [
            {
                "brand": "Visa",
                "file_name": "test.txt",
                "file_url": "https://example.com/test.txt",
                "assistant_url": "https://assistant.com/test",
                "domain_name": "visa-domain",
                "questions": []
            }
        ]
        csv_path = "/tmp/test_empty.csv"
        
        # Act
        with patch('builtins.open', create=True) as mock_open, \
             patch('csv.DictWriter', create=True) as mock_csv_dict_writer:

            mock_file = MagicMock()
            mock_open.return_value.__enter__.return_value = mock_file
            mock_dict_writer = MagicMock()
            mock_csv_dict_writer.return_value = mock_dict_writer
            self.service_mock._export_analysis_to_csv(data_empty_questions, csv_path)
        
            # Assert
            mock_open.assert_called_once_with(csv_path, "w", newline="", encoding="utf-8")
            fieldnames = ["Bandera", "Mandate", "Domain", "Assistance"]
            mock_csv_dict_writer.assert_called_once_with(mock_file, fieldnames=fieldnames)
            mock_dict_writer.writeheader.assert_called_once()

        data_special_chars = [
            {
                "brand": "Visa",
                "file_name": "test\"quote.txt",
                "file_url": "https://example.com/test\"quote.txt",
                "assistant_url": "https://assistant.com/test\"quote",
                "domain_name": "visa-domain",
                "questions": [{"name": "q1", "answer": "a1"}]
            }
        ]
        
        # Act
        with patch('builtins.open', create=True) as mock_open, \
             patch('csv.DictWriter', create=True) as mock_csv_dict_writer:
            mock_file = MagicMock()
            mock_open.return_value.__enter__.return_value = mock_file
            mock_dict_writer = MagicMock()
            mock_csv_dict_writer.return_value = mock_dict_writer

            self.service_mock._export_analysis_to_csv(data_special_chars, csv_path)
            
            # Assert
            mock_open.assert_called_once()
            mock_dict_writer.writerow.assert_called_once()
            row_data = mock_dict_writer.writerow.call_args[0][0]

            self.assertIn('=HYPERLINK(', row_data["Mandate"])
            self.assertIn('test""quote.txt', row_data["Mandate"])
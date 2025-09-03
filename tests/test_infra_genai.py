# type: ignore[no-untyped-def]
# pylint: disable=W0212
"""Test cases for GenAIClient"""

import unittest
from unittest.mock import Mock, patch
from typing import Dict, List

from app.infra.genai import GenAIClient


class TestGenAIClient(unittest.TestCase):
    """Test cases for GenAIClient"""

    def setUp(self):
        """Set up test fixtures"""
        self.llm_config = {
            "model": "GPT_4O",
            "temperature": 0.7,
            "top_p": 1.0,
            "max_tokens": 4000
        }
        self.client = GenAIClient(self.llm_config)
        self.ctx_mock = {
            'x-trace-id': 'test-trace-123',
            'x-user-id': 'test-user-456'
        }

    @patch('app.infra.genai.ChatCompletion')
    @patch('app.infra.genai.getattr')
    def test_initialize_client_without_ctx(self, mock_getattr, mock_chat_completion):
        """Test initialize_client method without context"""
        # Arrange
        mock_model = Mock()
        mock_getattr.return_value = mock_model
        mock_chat_instance = Mock()
        mock_chat_completion.return_value = mock_chat_instance

        # Act
        result = self.client.initialize_client()

        # Assert
        self.assertEqual(result, mock_chat_instance)
        mock_chat_completion.assert_called_once_with(
            model=mock_model,
            model_params={
                "temperature": 0.7,
                "top_p": 1.0,
                "max_tokens": 4000
            }
        )

    @patch('app.infra.genai.ChatCompletion')
    @patch('app.infra.genai.getattr')
    def test_initialize_client_with_ctx(self, mock_getattr, mock_chat_completion):
        """Test initialize_client method with context"""
        # Arrange
        mock_model = Mock()
        mock_getattr.return_value = mock_model
        mock_chat_instance = Mock()
        mock_chat_completion.return_value = mock_chat_instance

        # Act
        result = self.client.initialize_client(self.ctx_mock)

        # Assert
        self.assertEqual(result, mock_chat_instance)
        mock_chat_completion.assert_called_once_with(
            model=mock_model,
            model_params={
                "temperature": 0.7,
                "top_p": 1.0,
                "max_tokens": 4000
            },
            extra_headers=self.ctx_mock
        )

    @patch('app.infra.genai.ChatCompletion')
    @patch('app.infra.genai.getattr')
    def test_initialize_client_with_custom_model(self, mock_getattr, mock_chat_completion):
        """Test initialize_client with custom model configuration"""
        # Arrange
        custom_config = {
            "model": "GPT-3.5-TURBO",
            "temperature": 0.5,
            "top_p": 0.8,
            "max_tokens": 2000
        }
        client = GenAIClient(custom_config)
        mock_model = Mock()
        mock_getattr.return_value = mock_model
        mock_chat_instance = Mock()
        mock_chat_completion.return_value = mock_chat_instance

        # Act
        result = client.initialize_client()

        # Assert
        self.assertEqual(result, mock_chat_instance)
        mock_chat_completion.assert_called_once_with(
            model=mock_model,
            model_params={
                "temperature": 0.5,
                "top_p": 0.8,
                "max_tokens": 2000
            }
        )

    @patch('app.infra.genai.ChatCompletion')
    @patch('app.infra.genai.getattr')
    def test_initialize_client_with_invalid_model_fallback(self, mock_getattr, mock_chat_completion):
        """Test initialize_client falls back to GPT_4O for invalid model names"""
        # Arrange
        custom_config = {
            "model": "INVALID_MODEL",
            "temperature": 0.7,
            "top_p": 1.0,
            "max_tokens": 4000
        }
        client = GenAIClient(custom_config)
        mock_default_model = Mock()
        mock_getattr.return_value = mock_default_model
        mock_chat_instance = Mock()
        mock_chat_completion.return_value = mock_chat_instance
        
        # Act
        result = client.initialize_client()

        # Assert
        self.assertEqual(result, mock_chat_instance)
        mock_chat_completion.assert_called_once_with(
            model=mock_default_model,
            model_params={
                "temperature": 0.7,
                "top_p": 1.0,
                "max_tokens": 4000
            }
        )

    @patch('app.infra.genai.ChatCompletion')
    @patch('app.infra.genai.getattr')
    def test_initialize_client_with_default_values(self, mock_getattr, mock_chat_completion):
        """Test initialize_client uses default values when config is incomplete"""
        # Arrange
        minimal_config = {}
        client = GenAIClient(minimal_config)
        mock_model = Mock()
        mock_getattr.return_value = mock_model
        mock_chat_instance = Mock()
        mock_chat_completion.return_value = mock_chat_instance

        # Act
        result = client.initialize_client()

        # Assert
        self.assertEqual(result, mock_chat_instance)
        mock_chat_completion.assert_called_once_with(
            model=mock_model,
            model_params={
                "temperature": 0.7,
                "top_p": 1,          
                "max_tokens": 4000   
            }
        )

    def test_generate_response_without_ctx(self):
        """Test generate_response method without context"""
        # Arrange
        messages = [{"role": "user", "content": "Test message"}]
        expected_response = {"messages": [{"content": "Test response"}]}
        
        mock_chat_completion = Mock()
        mock_chat_completion.generate.return_value = expected_response
        
        with patch.object(self.client, 'initialize_client', return_value=mock_chat_completion) as mock_init:
            # Act
            result = self.client.generate_response(messages)

            # Assert
            self.assertEqual(result, expected_response)
            mock_init.assert_called_once_with(None)
            mock_chat_completion.generate.assert_called_once_with(messages)

    def test_generate_response_with_ctx(self):
        """Test generate_response method with context"""
        # Arrange
        messages = [{"role": "user", "content": "Test message"}]
        expected_response = {"messages": [{"content": "Test response"}]}
        
        mock_chat_completion = Mock()
        mock_chat_completion.generate.return_value = expected_response
        
        with patch.object(self.client, 'initialize_client', return_value=mock_chat_completion) as mock_init:
            # Act
            result = self.client.generate_response(messages, self.ctx_mock)

            # Assert
            self.assertEqual(result, expected_response)
            mock_init.assert_called_once_with(self.ctx_mock)
            mock_chat_completion.generate.assert_called_once_with(messages)

    def test_generate_response_with_api_error(self):
        """Test generate_response method handles API errors properly"""
        # Arrange
        messages = [{"role": "user", "content": "Test message"}]
        api_error = Exception("API Error: Rate limit exceeded")
        
        mock_chat_completion = Mock()
        mock_chat_completion.generate.side_effect = api_error
        
        with patch.object(self.client, 'initialize_client', return_value=mock_chat_completion):
            # Act & Assert
            with self.assertRaises(Exception) as context:
                self.client.generate_response(messages)
            
            self.assertEqual(str(context.exception), "API Error: Rate limit exceeded")

    def test_generate_response_with_empty_messages(self):
        """Test generate_response method with empty messages list"""
        # Arrange
        messages = []
        expected_response = {"messages": []}
        
        mock_chat_completion = Mock()
        mock_chat_completion.generate.return_value = expected_response
        
        with patch.object(self.client, 'initialize_client', return_value=mock_chat_completion) as mock_init:
            # Act
            result = self.client.generate_response(messages)

            # Assert
            self.assertEqual(result, expected_response)
            mock_init.assert_called_once_with(None)
            mock_chat_completion.generate.assert_called_once_with(messages)

    @patch('app.infra.genai.logger')
    def test_initialize_client_logging_with_ctx(self, mock_logger):
        """Test that logging works correctly when context is provided"""
        # Arrange
        with patch('app.infra.genai.ChatCompletion') as mock_chat_completion, \
             patch('app.infra.genai.getattr') as mock_getattr:
            
            mock_model = Mock()
            mock_getattr.return_value = mock_model
            mock_chat_instance = Mock()
            mock_chat_completion.return_value = mock_chat_instance

            # Act
            self.client.initialize_client(self.ctx_mock)

            # Assert
            mock_logger.debug.assert_called_with(
                "Using provided traceability headers for threading scenario",
                extra={"tags": {"ctx": self.ctx_mock}}
            )

    @patch('app.infra.genai.logger')
    def test_initialize_client_logging_without_ctx(self, mock_logger):
        """Test that logging works correctly when no context is provided"""
        # Arrange
        with patch('app.infra.genai.ChatCompletion') as mock_chat_completion, \
             patch('app.infra.genai.getattr') as mock_getattr:
            
            mock_model = Mock()
            mock_getattr.return_value = mock_model
            mock_chat_instance = Mock()
            mock_chat_completion.return_value = mock_chat_instance

            # Act
            self.client.initialize_client()

            # Assert
            mock_logger.debug.assert_called_with(
                "No context provided, framework will handle traceability automatically",
                extra={"tags": {"ctx": None}}
            )

    def test_client_initialization_with_config(self):
        """Test that GenAIClient properly stores configuration"""
        # Arrange
        config = {
            "model": "GPT_4O",
            "temperature": 0.8,
            "custom_param": "test_value"
        }

        # Act
        client = GenAIClient(config)

        # Assert
        self.assertEqual(client._llm_config, config)
        self.assertEqual(client._llm_config.get("model"), "GPT_4O")
        self.assertEqual(client._llm_config.get("temperature"), 0.8)
        self.assertEqual(client._llm_config.get("custom_param"), "test_value")

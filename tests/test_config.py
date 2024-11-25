# type: ignore[attr-defined]
# type: ignore[no-untyped-def]

"""Test the configuration module."""
import unittest
from unittest import mock
import json
from app import config


class TestConfig(unittest.TestCase):
    """Test the configuration module"""

    def test_from_dict_configuration(self):
        """Test the from_dict method"""
        # Arrange
        data = {
            "worker": {
                "queue": "queue_name",
                "group": "group_name"
            },
            "storage": {
                "mysql": {
                    "cluster": "cluster_name",
                    "schema": "schema_name"
                }
            },
            "insight_service": {
                "url": "url",
                "api_client": "api_client",
                "user_name": "user_name",
                "read_timeout": 1,
                "retry_delay": 1,
                "retry_count": 1
            },
            "llm": {
                "type": "chat-open-ai",
                "model": "gpt-4o-mini",
                "temperature": 0,
                "top_p": 1,
                "frequency_penalty": 0,
                "presence_penalty": 0,
                "max_tokens": 4000
            }
        }
        expected_response = config.Configuration(
            config.Worker("queue_name", "group_name"),
            config.Storage(config.MySQL("cluster_name", "schema_name")),
            config.InsightService(
                "url",
                "api_client",
                "user_name",
                1,
                1,
                1),
            config.LLM(
                "chat-open-ai",
                "gpt-4o-mini",
                0,
                1,
                0,
                0,
                4000,
            ))

        # Act
        mysql = config.Configuration.from_dict(data)

        # Assert
        self.assertEqual(mysql, expected_response)

    @mock.patch("melitk.config.Config")
    def test_load_configuration_success(self, mock_config):
        """Test the load_configuration method"""
        # Arrange
        expected_response = config.Configuration(
            config.Worker("queue_name", "group_name"),
            config.Storage(config.MySQL("cluster_name", "schema_name")),
            config.InsightService("url",
                                  "api_client",
                                  "user_name",
                                  1,
                                  1,
                                  1),
            config.LLM(
                "chat-open-ai",
                "gpt-4o-mini",
                0,
                1,
                0,
                0,
                4000,
            ))
        mock_reader = mock_config.return_value
        mock_reader.read.return_value = json.dumps({
            "worker": {
                "queue": "queue_name",
                "group": "group_name"
            },
            "storage": {
                "mysql": {
                    "cluster": "cluster_name",
                    "schema": "schema_name"
                }
            },
            "insight_service": {
                "url": "url",
                "api_client": "api_client",
                "user_name": "user_name",
                "read_timeout": 1,
                "retry_delay": 1,
                "retry_count": 1
            },
            "llm": {
                "type": "chat-open-ai",
                "model": "gpt-4o-mini",
                "temperature": 0,
                "top_p": 1,
                "frequency_penalty": 0,
                "presence_penalty": 0,
                "max_tokens": 4000
            }
        })

        # Act
        app_config = config.load()

        # Assert
        self.assertEqual(app_config, expected_response)

    @mock.patch("melitk.config.Config")
    def test_load_configuration_error(self, mock_config):
        """Test the load_configuration method"""
        # Arrange
        mock_reader = mock_config.return_value
        mock_reader.read.return_value = json.dumps("")

        # Act
        with self.assertRaises(ValueError) as context:
            config.load()

        # Assert
        self.assertEqual(str(context.exception), "Configuration file is empty")

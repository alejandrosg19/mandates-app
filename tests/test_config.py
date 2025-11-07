# type: ignore[attr-defined]
# type: ignore[no-untyped-def]

"""Test the configuration module."""
import pytest
from unittest import mock
import json
from app import config


_configuration = {
    "worker": {"queue": "queue_name", "group": "group_name"},
    "storage": {"mysql": {"cluster": "cluster_name", "schema": "schema_name"}},
    "insight_service": {
        "url": "url",
        "api_client": "api_client",
        "user_name": "user_name",
        "read_timeout": 1,
        "retry_delay": 1,
        "retry_count": 1,
    },
    "llm": {
        "type": "chat-open-ai",
        "model": "gpt-4o-mini",
        "temperature": 0,
        "top_p": 1,
        "frequency_penalty": 0,
        "presence_penalty": 0,
        "max_tokens": 4000,
    },
    "mandate_folder": {
        "visa": "",
        "mastercard": "",
        "analyse": "",
    },
}


def test_from_dict_configuration():
    """Test the from_dict method"""
    # Arrange
    expected_response = config.Configuration(
        config.Worker("queue_name", "group_name"),
        config.Storage(config.MySQL("cluster_name", "schema_name")),
        config.InsightService("url", "api_client", "user_name", 1, 1, 1),
        config.LLM(
            "chat-open-ai",
            "gpt-4o-mini",
            0,
            1,
            0,
            0,
            4000,
            60000,
        ),
        config.MandateFolder("", "", ""),
    )

    # Act
    mysql = config.Configuration.from_dict(_configuration)

    # Assert
    assert mysql == expected_response


@mock.patch("melitk.config.Config")
def test_load_configuration_success(mock_config):
    """Test the load_configuration method"""
    # Arrange
    expected_response = config.Configuration(
        config.Worker("queue_name", "group_name"),
        config.Storage(config.MySQL("cluster_name", "schema_name")),
        config.InsightService("url", "api_client", "user_name", 1, 1, 1),
        config.LLM(
            "chat-open-ai",
            "gpt-4o-mini",
            0,
            1,
            0,
            0,
            4000,
            60000,
        ),
        config.MandateFolder("", "", ""),
    )
    mock_reader = mock_config.return_value
    mock_reader.read.return_value = json.dumps(_configuration)

    # Act
    app_config = config.load()

    # Assert
    assert app_config == expected_response


@mock.patch("melitk.config.Config")
def test_load_configuration_error(mock_config):
    """Test the load_configuration method"""
    # Arrange
    mock_reader = mock_config.return_value
    mock_reader.read.return_value = json.dumps("")

    # Act
    with pytest.raises(ValueError) as context:
        config.load()

    # Assert
    assert str(context.value) == "Configuration file is empty"

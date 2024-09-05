import pytest
from unittest.mock import MagicMock
from unittest import mock
from app import create_app
from app.config.config import Configuration, Storage, MySQL


@pytest.fixture
def client():
    # Create app instance for testing
    app = create_app()
    app.testing = True  # Setting the application in testing mode
    with app.test_client() as client:
        yield client  # Set a client to use in the tests


@mock.patch("app.config.config.load")
@mock.patch("mysql.connector.MySQLConnection")
@mock.patch("app.infra.assistants.AIAssistant")
def test_create_app(mock_load, mock_mysql_connection, mock_ai_assistant):
    """Test the creation of the Flask app."""

    # Set up the mocks
    mock_load.return_value = Configuration(None, Storage(MySQL("cluster", "schema")), None)
    mock_mysql_connection.return_value = MagicMock()
    mock_ai_assistant.return_value = MagicMock()

    # Execute create_app() funtion
    app = create_app()

    # Verify that app is created correctly
    assert app is not None

    # Verify if blueprints are registered
    assert "/ping" in [url_rule.rule for url_rule in app.url_map.iter_rules()]
    assert "/mandates/releases/" in [url_rule.rule for url_rule in app.url_map.iter_rules()]
    assert "/mandates/questions/" in [url_rule.rule for url_rule in app.url_map.iter_rules()]

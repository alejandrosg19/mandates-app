# type: ignore[no-untyped-def]
# pylint: disable=R0913
"""Test the Flask application."""

from unittest import mock
from unittest.mock import MagicMock
import pytest

from app import create_app
from app.config.config import Configuration, MySQL, Storage


@pytest.fixture
def client():
    """ "Create a test client for the Flask application."""
    # Create app instance for testing
    app = create_app()
    app.testing = True  # Setting the application in testing mode
    with app.test_client() as test_client:
        yield test_client  # Set a client to use in the tests


@mock.patch("app.config.config.load")
@mock.patch("mysql.connector.MySQLConnection")
@mock.patch("app.infra.assistants.AIAssistant")
@mock.patch("base64.b64decode")
@mock.patch("json.loads")
@mock.patch("google.oauth2.service_account.Credentials")
@mock.patch("googleapiclient.discovery.build")
@mock.patch("melitk.secrets.client.SecretClient.get_secret")
def test_create_app(mock_load,
                    mock_mysql_connection,
                    mock_ai_assistant,
                    mock_base64,
                    mock_json_loads,
                    mock_credentials,
                    mock_googleapiclient,
                    mock_secret_client):
    """Test the creation of the Flask app."""

    # Arrange
    mock_load.return_value = MagicMock()
    mock_mysql_connection.return_value = MagicMock()
    mock_ai_assistant.return_value = MagicMock()

    mock_base64.return_value = MagicMock()
    mock_json_loads.return_value = MagicMock()
    mock_credentials.from_service_account_info.return_value = MagicMock()
    mock_googleapiclient.return_value = MagicMock()
    mock_secret_client.return_value = MagicMock()

    # Act
    app = create_app()

    # Asserts
    assert app is not None
    # Verify if blueprints are registered
    assert "/ping" in [url_rule.rule for url_rule in app.url_map.iter_rules()]
    assert "/mandates/releases/" in [
        url_rule.rule for url_rule in app.url_map.iter_rules()
    ]
    assert "/mandates/questions/" in [
        url_rule.rule for url_rule in app.url_map.iter_rules()
    ]
    assert "/mandates/<mandate_id>/conversations" in [
        url_rule.rule for url_rule in app.url_map.iter_rules()
    ]
    assert "/mandates/conversations/<conversation_id>" in [
        url_rule.rule for url_rule in app.url_map.iter_rules()
    ]
    assert "/mandates/conversations/<conversation_id>/messages" in [
        url_rule.rule for url_rule in app.url_map.iter_rules()
    ]

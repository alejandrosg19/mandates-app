# pylint: disable=W0621
# type: ignore[attr-defined]

"""Tests for the AIAssistant class."""
import unittest.mock
import flask
import pytest
from app.infra import assistants
from app.infra.assistants import AIAssistant, AIAssistantError

_app = flask.Flask(__name__)

@pytest.fixture
def ai_assistant():
    """Fixture for the AIAssistant class."""
    route = "app.infra.assistants.restclient.new_restclient"

    with unittest.mock.patch(route) as mock_new_restclient:
        mock_rest_client = unittest.mock.MagicMock()
        mock_new_restclient.return_value = mock_rest_client
        ai_assistant_instance = AIAssistant(
            base_url="http://test-url",
            user_name="test_user",
            api_client="test_client",
            retry_delay=1,
            retry_count=3,
            read_timeout=10,
        )
        yield ai_assistant_instance, mock_rest_client


def test_chat_success(ai_assistant):
    """Test the chat method with a successful response."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"answer": "This is a test answer"}
    mock_rest_client.post.return_value = mock_response

    # Act
    response = ai_assistant_instance.chat(
        conversation_id="test_id", question="El mandate afecta al emisor?"
    )

    # Assert
    assert response == "This is a test answer"
    mock_rest_client.post.assert_called_once()


def test_chat_404_error(ai_assistant):
    """Test the chat method with a 404 error."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 404
    mock_response.json.return_value = {"detail": "Conversation not found"}
    mock_rest_client.post.return_value = mock_response

    # Act and Assert
    with pytest.raises(AIAssistantError, match="Conversation not found"):
        ai_assistant_instance.chat(conversation_id="test_id", question="El mandate afecta al emisor?")


def test_chat_server_error(ai_assistant):
    """Test the chat method with a non-200/404 error status."""
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 500
    mock_response.json.return_value = {
        "title": "Internal Server Error",
        "detail": "An unexpected error occurred"
    }
    mock_rest_client.post.return_value = mock_response

    with pytest.raises(AIAssistantError, match="Internal Server Error: An unexpected error occurred"):
        ai_assistant_instance.chat(conversation_id="test_id", question="El mandate afecta al emisor?")


def test_chat_with_request_context(ai_assistant):
    """Test the chat method within a Flask request context."""
    with _app.test_request_context('/accept-task'):
        ai_assistant_instance, mock_rest_client = ai_assistant
        mock_response = unittest.mock.MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"answer": "Answer within context"}
        mock_rest_client.post.return_value = mock_response

        response = ai_assistant_instance.chat(
            conversation_id="test_id", question="El mandate afecta al emisor?",
            req_context=flask.request
        )

        assert response == "Answer within context"
        mock_rest_client.post.assert_called_once()


def test_chat_handles_exception(ai_assistant):
    """Test the chat method to ensure it handles exceptions and logs them."""
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_rest_client.post.side_effect = Exception("Test exception")

    with unittest.mock.patch("app.infra.assistants.logger") as mock_logger:
        with pytest.raises(Exception, match="Test exception"):
            ai_assistant_instance.chat(conversation_id="test_id", question="El mandate afecta al emisor?")

        mock_logger.error.assert_called_once_with(
            "Error chatting: Test exception", extra={"tags": {"method": "chat"}}
        )


def test_create_conversation_success(ai_assistant):
    """Test the create conversation method with a successful response."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 201
    mock_response.json.return_value = {"id": "test_conversation_id"}
    mock_rest_client.post.return_value = mock_response

    # Act
    response = ai_assistant_instance.create_conversation(
        domain_name="test_domain", use_history=True, prompt="Please provide a detailed answer.", llm={}
    )

    # Assert
    assert response == "test_conversation_id"
    mock_rest_client.post.assert_called_once()


def test_create_conversation_error(ai_assistant):
    """Test the create conversation method with an error response."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 400
    mock_response.json.return_value = {"title": "Bad Request", "detail": "Invalid data"}
    mock_rest_client.post.return_value = mock_response

    # Act and Assert
    with pytest.raises(AIAssistantError, match="Bad Request: Invalid data"):
        ai_assistant_instance.create_conversation(
            domain_name="test_domain", use_history=True, prompt="Please provide a detailed answer.", llm={}
        )


def test_create_conversation_404_error(ai_assistant):
    """Test the create conversation method with a 404 error response."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 404
    mock_response.json.return_value = {"detail": "Domain not found"}
    mock_rest_client.post.return_value = mock_response

    # Act and Assert
    with pytest.raises(AIAssistantError, match="Domain not found"):
        ai_assistant_instance.create_conversation(
            domain_name="test_domain", use_history=True, prompt="Please provide a detailed answer.", llm={}
        )


def test_create_conversation_with_request_context(ai_assistant):
    """Test the create conversation method with a request context."""
    # Arrange
    with _app.test_request_context('/accept-task'):
        ai_assistant_instance, mock_rest_client = ai_assistant
        mock_response = unittest.mock.MagicMock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"id": "test_conversation_id"}
        mock_rest_client.post.return_value = mock_response

        # Act
        response = ai_assistant_instance.create_conversation(
            domain_name="test_domain", use_history=True, prompt="Please provide a detailed answer.", llm={},
            req_context=flask.request
        )

        # Assert
        assert response == "test_conversation_id"
        mock_rest_client.post.assert_called_once()


def test_create_conversation_handles_exception(ai_assistant):
    """Test the create conversation method to ensure it handles exceptions and logs them."""
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_rest_client.post.side_effect = Exception("Test exception")

    with unittest.mock.patch("app.infra.assistants.logger") as mock_logger:
        with pytest.raises(Exception, match="Test exception"):
            ai_assistant_instance.create_conversation(
                domain_name="test_domain", use_history=True, prompt="Please provide a detailed answer.", llm={}
            )

        mock_logger.error.assert_called_once_with(
            "Error creating conversation: Test exception", extra={"tags": {"method": "create_conversation"}}
        )


def test_create_domain_success(ai_assistant):
    """Test the create domain method with a successful response."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 200
    mock_rest_client.post.return_value = mock_response

    # Act
    ai_assistant_instance.create_domain(domain_name="test_domain")

    # Assert
    mock_rest_client.post.assert_called_once()


def test_create_domain_error(ai_assistant):
    """Test the create domain method with an error response."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 400
    mock_response.json.return_value = {
        "title": "Bad Request",
        "detail": "Invalid domain",
    }
    mock_rest_client.post.return_value = mock_response

    # Act and Assert
    with pytest.raises(AIAssistantError, match="Bad Request: Invalid domain"):
        ai_assistant_instance.create_domain(domain_name="test_domain")


def test_get_domain_info_success(ai_assistant):
    """Test the get domain info method with a successful response."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "sources": [{"extra_data": [{"doc_id": "123", "doc_name": "test"}]}]
    }
    mock_rest_client.get.return_value = mock_response

    # Act
    response = ai_assistant_instance.get_domain_info(domain_name="test_domain")

    # Assert
    assert response == assistants.Domain(
        [assistants.DomainSource([assistants.DomainExtraData("123", "test")])]
    )
    mock_rest_client.get.assert_called_once()


def test_get_domain_info_error(ai_assistant):
    """Test the get domain info method with an error response."""
    # Arrange
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = unittest.mock.MagicMock()
    mock_response.status_code = 404
    mock_response.json.return_value = {
        "title": "Not Found",
        "detail": "Domain not found",
    }
    mock_rest_client.get.return_value = mock_response

    # Act and Assert
    with pytest.raises(AIAssistantError, match="Not Found: Domain not found"):
        ai_assistant_instance.get_domain_info(domain_name="test_domain")


def test_get_domain_info_with_request_context(ai_assistant):
    """Test the get domain info method with a request context."""
    # Arrange
    with _app.test_request_context('/accept-task'):
        ai_assistant_instance, mock_rest_client = ai_assistant
        mock_response = unittest.mock.MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "sources": [{"extra_data": [{"doc_id": "123", "doc_name": "test"}]}]
        }
        mock_rest_client.get.return_value = mock_response

        # Act
        response = ai_assistant_instance.get_domain_info(
            domain_name="test_domain",
            req_context=flask.request
        )

        # Assert
        assert response == assistants.Domain(
            [assistants.DomainSource([assistants.DomainExtraData("123", "test")])]
        )
        mock_rest_client.get.assert_called_once()


def test_get_domain_info_handles_exception(ai_assistant):
    """Test the get domain info method to ensure it handles exceptions and logs them."""
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_rest_client.get.side_effect = Exception("Test exception")

    with unittest.mock.patch("app.infra.assistants.logger") as mock_logger:
        with pytest.raises(Exception, match="Test exception"):
            ai_assistant_instance.get_domain_info(domain_name="test_domain")

        mock_logger.error.assert_called_once_with(
            "Error getting domain info: Test exception", extra={"tags": {"method": "get_domain_info"}}
        )

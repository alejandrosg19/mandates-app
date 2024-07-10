import pytest
from unittest.mock import MagicMock, patch
from app.mandates.assistants import AIAssistant, AIAssistantError

@pytest.fixture
def ai_assistant():
    with patch('app.mandates.assistants.restclient.new_restclient') as mock_new_restclient:
        mock_rest_client = MagicMock()
        mock_new_restclient.return_value = mock_rest_client
        ai_assistant_instance = AIAssistant(
            base_url='http://test-url',
            user_name='test_user',
            api_client='test_client'
        )
        yield ai_assistant_instance, mock_rest_client

def test_chat_success(ai_assistant):
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {'answer': 'This is a test answer'}
    mock_rest_client.post.return_value = mock_response

    response = ai_assistant_instance.chat(conversation_id='test_id', question='What is AI?')

    assert response == {'answer': 'This is a test answer'}
    mock_rest_client.post.assert_called_once()

def test_chat_404_error(ai_assistant):
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_response.json.return_value = {'detail': 'Conversation not found'}
    mock_rest_client.post.return_value = mock_response

    with pytest.raises(AIAssistantError, match='Conversation not found'):
        ai_assistant_instance.chat(conversation_id='test_id', question='What is AI?')

def test_create_conversation_success(ai_assistant):
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = MagicMock()
    mock_response.status_code = 201
    mock_response.json.return_value = {'conversation_id': 'test_conversation_id'}
    mock_rest_client.post.return_value = mock_response

    response = ai_assistant_instance.create_conversation(
        domain_name='test_domain', use_history=True, prompt='Hello', llm={}
    )

    assert response == {'conversation_id': 'test_conversation_id'}
    mock_rest_client.post.assert_called_once()

def test_create_conversation_error(ai_assistant):
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.json.return_value = {'title': 'Bad Request', 'detail': 'Invalid data'}
    mock_rest_client.post.return_value = mock_response

    with pytest.raises(AIAssistantError, match='Bad Request: Invalid data'):
        ai_assistant_instance.create_conversation(
            domain_name='test_domain', use_history=True, prompt='Hello', llm={}
        )

def test_create_domain_success(ai_assistant):
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_rest_client.post.return_value = mock_response

    ai_assistant_instance.create_domain(domain_name='test_domain')

    mock_rest_client.post.assert_called_once()

def test_create_domain_error(ai_assistant):
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.json.return_value = {'title': 'Bad Request', 'detail': 'Invalid domain'}
    mock_rest_client.post.return_value = mock_response

    with pytest.raises(AIAssistantError, match='Bad Request: Invalid domain'):
        ai_assistant_instance.create_domain(domain_name='test_domain')

def test_get_domain_info_success(ai_assistant):
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {'domain': 'test_domain'}
    mock_rest_client.get.return_value = mock_response

    response = ai_assistant_instance.get_domain_info(domain_name='test_domain')

    assert response == {'domain': 'test_domain'}
    mock_rest_client.get.assert_called_once()

def test_get_domain_info_error(ai_assistant):
    ai_assistant_instance, mock_rest_client = ai_assistant
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_response.json.return_value = {'title': 'Not Found', 'detail': 'Domain not found'}
    mock_rest_client.get.return_value = mock_response

    with pytest.raises(AIAssistantError, match='Not Found: Domain not found'):
        ai_assistant_instance.get_domain_info(domain_name='test_domain')

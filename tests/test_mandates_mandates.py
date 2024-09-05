import pytest
from unittest.mock import Mock, patch
from app.mandates.mandates import MandatesService
from melitk.kvsclient import Item
from app.infra.assistants import AIAssistantError


@pytest.fixture
def mock_db_client():
    return Mock()


@pytest.fixture
def mock_assistant():
    with patch("app.mandates.mandates.assistants.AIAssistant") as mock:
        yield mock.return_value


@pytest.fixture
def mandates_instance(mock_db_client, mock_assistant):
    config = {
        "base_url": "http://test.com",
        "user_name": "testuser",
        "api_client": "testclient",
    }
    return MandatesService(config, "test_task_id", mock_db_client)


def test_init(mandates_instance):
    assert mandates_instance.task_id == "test_task_id"
    assert mandates_instance.configuration == {
        "base_url": "http://test.com",
        "user_name": "testuser",
        "api_client": "testclient",
    }


def test_chat_with_prompt(mandates_instance, mock_assistant):
    mock_assistant.chat.return_value = {"answer": "Test answer"}
    result = mandates_instance._chat_with_prompt("conv_id", "question", "additional_prompt")
    assert result == "Test answer"
    mock_assistant.chat.assert_called_once()


def test_create_conversation(mandates_instance, mock_assistant):
    mock_assistant.create_conversation.return_value = {"id": "new_conv_id"}
    result = mandates_instance._create_conversation("domain_name", {"llm": "config"})
    assert result == "new_conv_id"
    mock_assistant.create_conversation.assert_called_once()


def test_get_domain_file(mandates_instance, mock_assistant):
    mock_assistant.get_domain_info.return_value = {"sources": [{"extra_data": [{"name": "test.txt", "url": "https://google.com"}]}]}
    result = mandates_instance._get_domain_file("test_domain")
    assert result == {"name": "test.txt", "url": "https://google.com"}


@pytest.mark.parametrize(
    "question,additional_prompt,yes_no_prompt,expected",
    [
        ("question", "prompt", True, "Sí"),
        ("question", "prompt", True, "No"),
        ("question", "prompt", False, "Some answer"),
    ],
)
def test_ask_question(mandates_instance, question, additional_prompt, yes_no_prompt, expected):
    with patch.object(mandates_instance, "_chat_with_prompt") as mock_chat:
        if expected in ["Sí", "No"]:
            mock_chat.return_value = "Yes" if expected == "Sí" else "No"
        else:
            mock_chat.return_value = expected
        result = mandates_instance._ask_question("conv_id", question, additional_prompt, yes_no_prompt)
        assert result == expected


def test_run(mandates_instance, mock_db_client, mock_assistant):
    domains = [{"domain_name": "test_domain", "date": "2024-04-01"}]
    questions = [
        {"field": "Q1", "text": "Question 1", "prompt": "Prompt 1", "yesOrNo": True},
        {"field": "Q2", "text": "Question 2", "prompt": "Prompt 2", "yesOrNo": False},
    ]

    mock_db_client.get.return_value = Item("test_task_id", {"status": "queued", "progress": 0})
    mock_assistant.get_domain_info.return_value = {
        "name": "test.txt",
        "url": "https://test.com",
    }

    with patch.object(mandates_instance, "_create_conversation", return_value="conv_id"), patch.object(
        mandates_instance, "_ask_question", side_effect=["Sí", "Answer 2"]
    ), patch.object(
        mandates_instance,
        "_get_domain_file",
        return_value={"name": "test.txt", "url": "https://test.com"},
    ):

        result = mandates_instance.run(domains, questions)

    assert len(result) == 1
    assert result[0]["Q1"] == "Sí"
    assert result[0]["Q2"] == "Answer 2"
    assert result[0]["brand"] == "visa"
    assert result[0]["file_name"] == "test.txt"
    assert result[0]["file_url"] == "https://test.com"
    assert result[0]["date"] == "2024-04-01"

    mock_db_client.update.assert_called()
    final_call = mock_db_client.update.call_args_list[-1]
    assert final_call[0][0].value["status"] == "finished"
    assert "result" in final_call[0][0].value


def test_run_error_handling(mandates_instance, mock_db_client):
    domains = [{"domain_name": "test_domain", "date": "2024-04-01"}]
    questions = [{"field": "Q1", "text": "Question 1", "prompt": "Prompt 1", "yesOrNo": True}]

    mock_db_client.get.return_value = Item("test_task_id", {"status": "queued", "progress": 0})

    with patch.object(
        mandates_instance,
        "_create_conversation",
        side_effect=AIAssistantError("Test error"),
    ):
        with pytest.raises(Exception):
            mandates_instance.run(domains, questions)

    mock_db_client.update.assert_called()
    final_call = mock_db_client.update.call_args_list[-1]
    assert final_call[0][0].value["status"] == "failed"


def test_analize(mandates_instance, mock_assistant):
    mock_assistant.chat.return_value = {"answer": "Test answer"}
    result = mandates_instance._chat_with_prompt("conv_id", "question", "additional_prompt")
    assert result == "Test answer"
    mock_assistant.chat.assert_called_once()

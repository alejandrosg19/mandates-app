import pytest
from unittest.mock import MagicMock, patch, mock_open
from app.mandates.database import (
    get_database_client,
    add_to_lastest_generations,
    get_latest_generations,
)
from app.storage.infile import mandates
from melitk.kvsclient import Item
from melitk.kvsclient.exceptions import KeyNotFoundError
import os


@pytest.fixture
def db_client():
    with patch("app.mandates.database.environ.get") as mock_environ_get:
        mock_environ_get.return_value = "local"
        return get_database_client()


def test_get_database_client_local():
    with patch("app.mandates.database.environ.get") as mock_environ_get:
        mock_environ_get.return_value = "local"
        db_client = get_database_client()
        assert isinstance(db_client, mandates.MandatesRepository)


def test_get_database_client_kvs():
    with patch("app.mandates.database.environ.get") as mock_environ_get:
        mock_environ_get.return_value = "production"
        with patch("app.mandates.database.KVSDataBase") as mock_kvs_database:
            db_client = get_database_client()
            mock_kvs_database.assert_called_once()


def test_add_to_latest_generations(db_client):
    db_client.get = MagicMock(return_value=Item("latest_tasks", []))
    db_client.update = MagicMock()

    add_to_lastest_generations(db_client, "task_id_1")

    db_client.get.assert_called_once_with("latest_tasks")
    db_client.update.assert_called_once()
    assert "task_id_1" in db_client.get("latest_tasks").value


def test_add_to_latest_generations_with_existing_tasks(db_client):
    db_client.get = MagicMock(return_value=Item("latest_tasks", ["task_id_1", "task_id_2"]))
    db_client.update = MagicMock()

    add_to_lastest_generations(db_client, "task_id_3")

    db_client.get.assert_called_once_with("latest_tasks")
    db_client.update.assert_called_once()
    assert "task_id_3" in db_client.get("latest_tasks").value


def test_get_latest_generations(db_client):
    db_client.get = MagicMock(return_value=Item("latest_tasks", ["task_id_1", "task_id_2"]))
    db_client.bulk_get = MagicMock()

    get_latest_generations(db_client)

    db_client.get.assert_called_once_with("latest_tasks")
    db_client.bulk_get.assert_called_once_with(["task_id_1", "task_id_2"])


def test_infiledatabase_get_existing_key():
    db = mandates.MandatesRepository()
    with patch("app.storage.infile.mandates.os.path.exists") as mock_exists, patch(
        "builtins.open", mock_open(read_data='{"key": "value"}')
    ):
        mock_exists.return_value = True
        item = db.get("test_key")
        assert item.key == "test_key"
        assert item.value == {"key": "value"}


def test_infiledatabase_get_non_existing_key():
    db = mandates.MandatesRepository()
    with patch("app.storage.infile.mandates.os.path.exists") as mock_exists:
        mock_exists.return_value = False
        with pytest.raises(KeyNotFoundError, match="key not found: test_key"):
            db.get("test_key")


def test_infiledatabase_save():
    db = mandates.MandatesRepository()
    with patch("builtins.open", mock_open()) as mock_file:
        db.save(Item("test_key", {"key": "value"}))
        mock_file.assert_called_once_with(
            os.path.join(os.path.dirname(mandates.__file__), "data", "test_key.json"),
            "w",
        )


def test_infiledatabase_update():
    db = mandates.MandatesRepository()
    with patch("app.storage.infile.mandates.MandatesRepository.save") as mock_save:
        db.update(Item("test_key", {"key": "value"}))
        mock_save.assert_called_once_with(Item("test_key", {"key": "value"}))

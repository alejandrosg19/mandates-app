# type: ignore[no-untyped-def]
# pylint: disable=W0621
"""Test cases for the database module."""

import os
import unittest.mock

import pytest
from melitk.kvsclient import Item
from melitk.kvsclient.exceptions import KeyNotFoundError
from app.mandates.database import (
    add_to_lastest_analysis,
    get_database_client,
    get_latest_analysis,
)
from app.storage.infile import mandates


@pytest.fixture
def db_client():
    """Fixture for the database client."""
    with unittest.mock.patch("app.mandates.database.environ.get") as mock_environ_get:
        mock_environ_get.return_value = "local"
        return get_database_client()


def test_get_database_client_local():
    """Test get_database_client with local environment."""

    with unittest.mock.patch("app.mandates.database.environ.get") as mock_environ_get:
        # Arrange
        mock_environ_get.return_value = "local"

        # Act
        db_client = get_database_client()

        # Assert
        assert isinstance(db_client, mandates.MandatesRepository)


def test_get_database_client_kvs():
    """Test get_database_client with kvs environment."""

    with unittest.mock.patch("app.mandates.database.environ.get") as mock_environ_get:
        # Arrange
        mock_environ_get.return_value = "production"
        with unittest.mock.patch(
            "app.mandates.database.KVSDataBase"
        ) as mock_kvs_database:
            # Act
            get_database_client()

            # Assert
            mock_kvs_database.assert_called_once()


def test_add_to_latest_analysis(db_client):
    """Test add_to_latest_analysis method."""
    # Arrange
    db_client.get = unittest.mock.MagicMock(return_value=Item("latest_tasks", []))
    db_client.update = unittest.mock.MagicMock()

    # Act
    add_to_lastest_analysis(db_client, "task_id_1")

    # Assert
    db_client.get.assert_called_once_with("latest_tasks")
    db_client.update.assert_called_once()
    assert "task_id_1" in db_client.get("latest_tasks").value


def test_add_to_latest_analysis_with_existing_tasks(db_client):
    """Test add_to_latest_analysis method with existing tasks."""
    # Arrange
    db_client.get = unittest.mock.MagicMock(
        return_value=Item("latest_tasks", ["task_id_1", "task_id_2"])
    )
    db_client.update = unittest.mock.MagicMock()

    # Act
    add_to_lastest_analysis(db_client, "task_id_3")

    # Assert
    db_client.get.assert_called_once_with("latest_tasks")
    db_client.update.assert_called_once()
    assert "task_id_3" in db_client.get("latest_tasks").value


def test_get_latest_analysis(db_client):
    """Test get_latest_analysis method."""
    # Arrange
    db_client.get = unittest.mock.MagicMock(
        return_value=Item("latest_tasks", ["task_id_1", "task_id_2"])
    )
    db_client.bulk_get = unittest.mock.MagicMock()

    # Act
    get_latest_analysis(db_client)

    # Assert
    db_client.get.assert_called_once_with("latest_tasks")
    db_client.bulk_get.assert_called_once_with(["task_id_1", "task_id_2"])


def test_infiledatabase_get_existing_key():
    """Test get method with existing key."""
    # Arrange
    db_repository = mandates.MandatesRepository()
    route = "app.storage.infile.mandates.os.path.exists"

    # Act
    with unittest.mock.patch(route) as mock_exists, unittest.mock.patch(
        "builtins.open", unittest.mock.mock_open(read_data='{"key": "value"}')
    ):
        mock_exists.return_value = True
        item = db_repository.get("test_key")

        # Assert
        assert item.key == "test_key"
        assert item.value == {"key": "value"}


def test_infiledatabase_get_non_existing_key():
    """Test get method with non-existing key."""
    # Arrange
    db_repository = mandates.MandatesRepository()
    with unittest.mock.patch(
        "app.storage.infile.mandates.os.path.exists"
    ) as mock_exists:
        mock_exists.return_value = False

        # Act
        with pytest.raises(
            KeyNotFoundError, match="key not found: test_key"
        ) as exc_info:
            db_repository.get("test_key")

            # Assert
            assert str(exc_info.value) == "key not found: test_key"


def test_infiledatabase_save():
    """Test save method."""
    # Arrange
    db_repository = mandates.MandatesRepository()

    # Act
    with unittest.mock.patch("builtins.open", unittest.mock.mock_open()) as mock_file:
        db_repository.save(Item("test_key", {"key": "value"}))

        # Assert
        mock_file.assert_called_once_with(
            os.path.join(os.path.dirname(mandates.__file__), "data", "test_key.json"),
            "w",
            encoding="utf-8",
        )


def test_infiledatabase_update():
    """Test update method."""
    # Arrange
    db_repository = mandates.MandatesRepository()

    # Act
    with unittest.mock.patch(
        "app.storage.infile.mandates.MandatesRepository.save"
    ) as mock_save:
        db_repository.update(Item("test_key", {"key": "value"}))

        # Assert
        mock_save.assert_called_once_with(Item("test_key", {"key": "value"}))

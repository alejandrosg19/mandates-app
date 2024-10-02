import unittest
from app.domain.release import Release
from app.storage.mysql.release import ReleaseRepository
from datetime import datetime
from mysql import connector
from unittest.mock import Mock
from app.storage import repository


class TestReleaseRepository(unittest.TestCase):
    def setUp(self):
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository_mock = ReleaseRepository(self.connection_mock)

    def test_find_all_success(self):
        release_expected = [Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        release_resulted = self.repository_mock.find_all()
        self.assertEqual(release_expected, release_resulted)

    def test_find_all_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_all_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        self.assertEqual(str(context.exception), "could not fetch releases")

    def test_find_by_id_success(self):
        release_expected = Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchone.return_value = (1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        release_resulted = self.repository_mock.find_by_id(1)
        self.assertEqual(release_expected, release_resulted)

    def test_find_by_id_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_by_id(1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_by_id_not_founr_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchone.return_value = None
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.find_by_id(1)

        self.assertEqual(str(context.exception), "could not find the release with id=1")

    def test_find_by_id_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_by_id(1)

        self.assertEqual(str(context.exception), "could not fetch releases")

    def test_add_success(self):
        release = Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = True
        self.repository_mock.add(release)

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_add_connection_error(self):
        release = Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(release)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_add_error(self):
        release_expected = Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(release_expected)

        self.assertEqual(str(context.exception), "could not create new release")

    def test_remove_success(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1
        self.repository_mock.remove(1)

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_remove_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_remove_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "no releases with id=1 was found")

    def test_remove_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "could not remove release")

    def test_update_success(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1
        self.repository_mock.update(1, Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_update_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(1, Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.assertEqual(str(context.exception), "Database connection error")

    def test_update_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.update(1, Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.assertEqual(str(context.exception), "no release with id=1 was found")

    def test_update_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(1, Release(1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.assertEqual(str(context.exception), "could not update release")


if __name__ == "__main__":
    unittest.main()

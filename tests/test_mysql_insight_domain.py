import unittest
from app.domain.insight_domain import InsightDomain
from app.storage.mysql.insight_domain import InsightDomainRepository
from datetime import datetime
from mysql import connector
from unittest.mock import Mock
from app.storage import repository


class TestInsightDomainRepository(unittest.TestCase):
    def setUp(self):
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository_mock = InsightDomainRepository(self.connection_mock)

    def test_find_all_success(self):
        insight_domain_expected = [InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        insight_domain_resulted = self.repository_mock.find_all()

        self.assertEqual(insight_domain_expected, insight_domain_resulted)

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

        self.assertEqual(str(context.exception), "could not fetch insight domains")

    def test_find_all_by_release_id_success(self):
        insight_domain_expected = [InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        insight_domain_resulted = self.repository_mock.find_all_by_release_id("id_1")

        self.assertEqual(insight_domain_expected, insight_domain_resulted)

    def test_find_all_by_release_id_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all_by_release_id("id_1")

        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_all_by_release_id_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all_by_release_id("id_1")

        self.assertEqual(str(context.exception), "could not fetch insight domains")

    def test_add_success(self):
        insight_domain = InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = True
        self.repository_mock.add(insight_domain)

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_add_connection_error(self):
        insight_domain_expected = InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(insight_domain_expected)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_add_error(self):
        insight_domain_expected = InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None)

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(insight_domain_expected)

        self.assertEqual(str(context.exception), "could not create a new insight domains")

    def test_remove_success(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1
        self.repository_mock.remove("id_1", 1)

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_remove_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove("id_1", 1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_remove_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.remove("id_1", 1)

        self.assertEqual(str(context.exception), "no insight domain with id=id_1 was found")

    def test_remove_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove("id_1", 1)

        self.assertEqual(str(context.exception), "could not remove insight domain")

    def test_update_success(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1
        self.repository_mock.update("id_1", 1, InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_update_connection_error(self):
        self.connection_mock.is_connected.return_value = False

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update("id_1", 1, InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.assertEqual(str(context.exception), "Database connection error")

    def test_update_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.update("id_1", 1, InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.assertEqual(str(context.exception), "no insight domain with id=id_1 was found")

    def test_update_error(self):
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update("id_1", 1, InsightDomain("id_1", 1, "name", datetime(2024, 1, 1), datetime(2024, 1, 9), None))

        self.assertEqual(str(context.exception), "could not update insight domain")


if __name__ == "__main__":
    unittest.main()

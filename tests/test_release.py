import unittest
from unittest.mock import Mock
from app.application.release import ReleaseService
from app.domain.release import Release

class TestReleaseService(unittest.TestCase):
    def setUp(self):
        self.repository_mock = Mock()
        self.service_mock = ReleaseService(self.repository_mock)

    def test_get_all_releases(self):
        data = [
            {
                "release_id": 1,
                "name": "release_1",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
            {
                "release_id": 2,
                "name": "release_1",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
            {
                "release_id": 3,
                "name": "release_1",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
        ]
        expected_releases = [Release.from_dict(data[0]), Release.from_dict(data[1]), Release.from_dict(data[2])]

        self.repository_mock.find_all.return_value = expected_releases
        releases = self.service_mock.get_all_releases()

        self.assertEqual(releases, expected_releases)

    def test_create_release(self):
        expected_release_to_add = Release(
            release_id=0,
            name="release_3",
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        self.service_mock.create_release("release_3")
        self.repository_mock.add.assert_called_once_with(expected_release_to_add)

    def test_delete_release(self):
        self.service_mock.delete_release(1)
        self.repository_mock.remove.assert_called_once_with(1)

    def test_update_release(self):
        expected_release_to_update = Release(
            release_id=4,
            name="release_3",
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        self.service_mock.update_release(4, "release_3")
        self.repository_mock.update.assert_called_once_with(4, expected_release_to_update)

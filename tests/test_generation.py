import unittest
from unittest.mock import Mock
from app.application.generation import GenerationService
from app.domain.generation import Generation
from datetime import datetime

from typing import List


class TestGenerationService(unittest.TestCase):
    def setUp(self):
        self.mock_repository = Mock()
        self.service = GenerationService(self.mock_repository)

    def test_get_all_generations(self):
        data = [
            {
                "generation_id": "id_1",
                "releases_id": 1,
                "status": "active",
                "results": [{"key": "value"}],
                "created_at": "2023-10-01T10:00:00",
                "updated_at": "2023-10-01T12:00:00",
                "deleted_at": None,
            },
            {
                "generation_id": "id_2",
                "releases_id": 1,
                "status": "active",
                "results": [{"key": "value"}],
                "created_at": "2023-10-01T10:00:00",
                "updated_at": "2023-10-01T12:00:00",
                "deleted_at": None,
            },
            {
                "generation_id": "id_1",
                "releases_id": 1,
                "status": "active",
                "results": [{"key": "value"}],
                "created_at": "2023-10-01T10:00:00",
                "updated_at": "2023-10-01T12:00:00",
                "deleted_at": None,
            },
        ]

        mock_generations = [Generation.from_dict(data[0]), Generation.from_dict(data[1]), Generation.from_dict(data[2])]

        self.mock_repository.find_all_by_release_id.return_value = mock_generations

        generations = self.service.get_all_generations(1)

        self.mock_repository.find_all_by_release_id.assert_called_once_with(1)

        self.assertEqual(generations, mock_generations)

    def test_get_generation_by_id_and_release_id(self) -> List[Generation]:
        mock_generation = Generation(
            generation_id="id_1",
            releases_id=1,
            status="active",
            results=[],
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 9),
            deleted_at=datetime(2024, 2, 1),
        )

        self.mock_repository.find_by_id_and_release_id.return_value = mock_generation
        generation = self.service.get_generation_by_id_and_release_id("id_1", 1)

        self.assertEqual(generation, mock_generation)

    def test_create_generation(self):
        expected_generation = Generation(
            generation_id="id_1", releases_id=1, status="started", results=[], created_at=None, updated_at=None, deleted_at=None
        )

        self.service.create_generation("id_1", 1, [])

        self.mock_repository.add.assert_called_once_with(expected_generation)

    def test_delete_generation(self):
        self.service.delete_generation("id_1", 1)
        self.mock_repository.remove.assert_called_once_with("id_1", 1)

    def test_update_generation(self):
        expected_generation = Generation(
            generation_id="id_1", releases_id=1, status="started", results=[], created_at=None, updated_at=None, deleted_at=None
        )

        self.service.update_generation("id_1", 1, "started", [])
        self.mock_repository.update.assert_called_once_with("id_1", 1, expected_generation)


if __name__ == "__main__":
    unittest.main()

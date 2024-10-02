import unittest
from unittest.mock import Mock
from app.storage.mysql.generation import GenerationRepository
from app.domain.generation import Generation
from datetime import datetime
from mysql import connector
from app.storage import repository


class TestGenerationRepository(unittest.TestCase):
    def setUp(self):
        # Crea un mock para la conexión
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository = GenerationRepository(self.connection_mock)

    def test_find_all_by_release_id_success(self):
        # Datos esperados
        generation_expected = [Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        # Configura el mock para simular una conexión activa
        self.connection_mock.is_connected.return_value = True

        # Configura el comportamiento del cursor mock
        self.cursor_mock.fetchall.return_value = [("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        # Llama al método que se está probando
        generation_resulted = self.repository.find_all_by_release_id(1)

        # Verifica que el resultado sea el esperado
        self.assertEqual(generation_expected, generation_resulted)

    def test_find_all_by_release_id_no_connection(self):
        # Simula falta de conexión
        self.connection_mock.is_connected.return_value = False

        self.connection_mock.cursor.close.return_value = Mock()

        # Espera que se lance un RepositoryError
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.find_all_by_release_id(1)  # Aquí debería ser un entero, no un string

        # Verifica que el mensaje de excepción sea correcto
        self.assertEqual(str(context.exception), "could not fetch insight domains")  # Asegúrate de verificar el mensaje correcto

    def test_find_by_id_and_release_id_success(self):
        # Datos esperados
        generation_expected = [Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        # Configura el mock para simular una conexión activa
        self.connection_mock.is_connected.return_value = True

        # Configura el comportamiento del cursor mock
        self.cursor_mock.fetchall.return_value = [("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), None)]

        # Llama al método que se está probando
        generation_resulted = self.repository.find_by_id_and_release_id("id_1", 1)

        # Verifica que el resultado sea el esperado
        self.assertEqual(generation_expected, generation_resulted)

    def test_find_by_id_and_release_id_no_connection(self):
        # Simula falta de conexión
        self.connection_mock.is_connected.return_value = False

        self.connection_mock.cursor.close.return_value = Mock()

        # Espera que se lance un RepositoryError
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.find_by_id_and_release_id("id", 1)  # Aquí debería ser un entero, no un string

        # Verifica que el mensaje de excepción sea correcto
        self.assertEqual(str(context.exception), "could not fetch insight domains")  # Asegúrate de verificar el mensaje correcto

    def test_add_success(self):
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository.add(Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), datetime(2024, 1, 9)))
        self.cursor_mock.close.assert_called_once()

    def test_add_connection_error(self):
        self.connection_mock.is_connected.return_value = False
        # Espera que se lance un RepositoryError
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.add(
                Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), datetime(2024, 1, 9))
            )  # Aquí debería ser un entero, no un string

        # Verifica que el mensaje de excepción sea correcto
        self.assertEqual(str(context.exception), "Database connection error")  # Asegúrate de verificar el mensaje correcto

    def test_add_mysql_error(self):
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 1  # Simulate one row has been updated

        # Simulate a MySQL error
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        generation = Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), datetime(2024, 1, 9))

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.add(generation)

        self.assertEqual(str(context.exception), "could not create a new generation")

    def test_remove_success(self):
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 1
        self.repository.remove("id_1", 1)
        self.cursor_mock.close.assert_called_once()

    def test_remove_connection_error(self):
        self.connection_mock.is_connected.return_value = False
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.remove("id_1", 1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_remove_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 0

        with self.assertRaises(repository.NotFoundError) as context:
            self.repository.remove("id_1", 1)

        self.assertEqual(str(context.exception), "no analisis generation with id=id_1 and release_id=1 was found")

    def test_remove_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 1  # Simulate one row has been updated

        # Simulate a MySQL error
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.remove("id_1", 1)

        self.assertEqual(str(context.exception), "could not remove insight domain")

    def test_update_success(self):
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository.update(
            "id_1", 1, Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), datetime(2024, 1, 9))
        )
        self.cursor_mock.close.assert_called_once()

    def test_update_connection_error(self):
        self.connection_mock.is_connected.return_value = False
        # Espera que se lance un RepositoryError
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.update(
                "id_1", 1, Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), datetime(2024, 1, 9))
            )  # Aquí debería ser un entero, no un string

        # Verifica que el mensaje de excepción sea correcto
        self.assertEqual(str(context.exception), "Database connection error")  # Asegúrate de verificar el mensaje correcto

    def test_update_not_found_error(self):
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 0
        # Espera que se lance un RepositoryError
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository.update(
                "id_1", 1, Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), datetime(2024, 1, 9))
            )  # Aquí debería ser un entero, no un string

        # Verifica que el mensaje de excepción sea correcto
        self.assertEqual(
            str(context.exception), "no analisis generation with id=id_1 and release_id=1 was found"
        )  # Asegúrate de verificar el mensaje correcto

    def test_update_mysql_error(self):
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 1  # Simulate one row has been updated

        # Simulate a MySQL error
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        generation = Generation("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), datetime(2024, 1, 9))

        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.update("id_1", 1, generation)

        self.assertEqual(str(context.exception), "could not update generation")


if __name__ == "__main__":
    unittest.main()

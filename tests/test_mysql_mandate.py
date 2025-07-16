# type: ignore[no-untyped-def]
# pylint: disable=R0801
"""Tests for the MySQL mandate repository implementation"""

import unittest
import datetime as dt
from unittest.mock import Mock
from mysql.connector import Error as MySQLError

from app.domain.mandate import Mandate
from app.storage.mysql.mandate import MandateRepository
from app.storage.repository import RepositoryError  

class TestMySQLMandateRepository(unittest.TestCase):
    """Tests for the MySQL mandate repository implementation"""

    def setUp(self):
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.connection_mock.is_connected.return_value = True
        
        self.repository = MandateRepository(self.connection_mock)
        
        self.mandate_id = "mastercard-test-mandate-123"
        self.brand = "Mastercard"
        self.file_name = "Test Mandate"
        self.file_url = "https://example.com/mandates/test.pdf"
        self.file_content = "This is the content of the test mandate document."
        self.created_at = dt.datetime.now(dt.timezone.utc)
        self.updated_at = dt.datetime.now(dt.timezone.utc)
        self.last_analyzed_at = dt.datetime.now(dt.timezone.utc)
        self.release_id = "1"
        
        self.mandate = Mandate(
            id=self.mandate_id,
            brand=self.brand,
            file_name=self.file_name,
            file_url=self.file_url,
            file_content=self.file_content,
            created_at=self.created_at,
            updated_at=self.updated_at,
            last_analyzed_at=self.last_analyzed_at,
            release_id=self.release_id
        )

    def test_add(self):
        """Test adding a new mandate"""
        # Arrange
        self.cursor_mock.execute.return_value = None
        
        # Act
        result = self.repository.add(self.mandate)
        
        # Assert
        self.cursor_mock.execute.assert_called()
        args = self.cursor_mock.execute.call_args[0]
        query = args[0].replace(" ", "").replace("\n", "")
        self.assertIn("INSERTINTOmandates", query)
        self.assertEqual(args[1][0], self.mandate_id)
        self.connection_mock.commit.assert_called_once()
        self.assertEqual(result, self.mandate_id)
        
    def test_add_with_connection_error(self):
        """Test handling connection error when adding a mandate"""
        # Arrange
        error_message = "Connection error"
        self.connection_mock.is_connected.return_value = False
        self.connection_mock.connect.side_effect = MySQLError(error_message)
        
        # Act & Assert
        with self.assertRaises(RepositoryError) as context:
            self.repository.add(self.mandate)
        
        self.assertIn(error_message, str(context.exception))
        self.connection_mock.connect.assert_called_once()
        self.connection_mock.commit.assert_not_called()
    
    def test_add_with_cursor_error(self):
        """Test handling cursor error when adding a mandate"""
        # Arrange
        error_message = "Cursor error"
        self.cursor_mock.execute.side_effect = MySQLError(error_message)
        
        # Act & Assert
        with self.assertRaises(RepositoryError) as context:
            self.repository.add(self.mandate)
        
        self.assertIn(error_message, str(context.exception))
        self.cursor_mock.execute.assert_called_once()
        self.connection_mock.rollback.assert_called_once()
        self.connection_mock.commit.assert_not_called()

    def test_update(self):
        """Test updating a mandate"""
        # Arrange
        
        # Act
        self.repository.update(self.mandate)
        
        # Assert
        self.cursor_mock.execute.assert_called()
        args = self.cursor_mock.execute.call_args[0]
        query = args[0].replace(" ", "").replace("\n", "")
        self.assertIn("UPDATEmandates", query)
        self.assertEqual(args[1][-1], self.mandate_id)
        self.connection_mock.commit.assert_called_once()
    

    def test_update_with_connection_error(self):
        """Test handling connection error when updating a mandate"""
        # Arrange
        error_message = "Connection error"
        self.connection_mock.is_connected.return_value = False
        self.connection_mock.connect.side_effect = MySQLError(error_message)
        
        # Act & Assert
        with self.assertRaises(RepositoryError) as context:
            self.repository.update(self.mandate)
        
        self.assertIn(error_message, str(context.exception))
        self.connection_mock.connect.assert_called_once()
        self.connection_mock.commit.assert_not_called()
    

    
    def test_find_by_id_found(self):
        """Test finding a mandate by ID when it exists"""
        # Arrange
        self.cursor_mock.fetchone.return_value = (
            self.mandate_id, self.brand, self.file_name, self.file_url, 
            self.file_content, self.created_at, self.updated_at, 
            self.last_analyzed_at, self.release_id
        )
        
        # Act
        result = self.repository.find_by_id(self.mandate_id)
        
        # Assert
        self.cursor_mock.execute.assert_called()
        args = self.cursor_mock.execute.call_args[0]
        query = args[0].replace(" ", "").replace("\n", "")
        self.assertIn("SELECTid,brand,file_name,file_url,file_content,created_at,updated_at,last_analyzed_at,release_idFROMmandatesWHEREid=%s", query)
        self.assertEqual(args[1][0], self.mandate_id)
        
        self.assertEqual(result.id, self.mandate_id)
        self.assertEqual(result.brand, self.brand)
        self.assertEqual(result.file_name, self.file_name)
        self.assertEqual(result.file_url, self.file_url)
        self.assertEqual(result.file_content, self.file_content)
        self.assertEqual(result.created_at, self.created_at)
        self.assertEqual(result.updated_at, self.updated_at)
        self.assertEqual(result.last_analyzed_at, self.last_analyzed_at)
        self.assertEqual(result.release_id, self.release_id)
    
    def test_find_by_id_not_found(self):
        """Test finding a mandate by ID when it doesn't exist"""
        # Arrange
        self.cursor_mock.fetchone.return_value = None
        
        # Act
        result = self.repository.find_by_id(self.mandate_id)
        
        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.assertIsNone(result)
    
    def test_find_by_id_with_error(self):
        """Test handling error when finding a mandate by ID"""
        # Arrange
        error_message = "Database error"
        self.cursor_mock.execute.side_effect = MySQLError(error_message)
        
        # Act & Assert
        with self.assertRaises(RepositoryError) as context:
            self.repository.find_by_id(self.mandate_id)
        
        self.assertIn(error_message, str(context.exception))
        self.cursor_mock.execute.assert_called_once()
    
    def test_find_by_release_id(self):
        """Test finding mandates by release ID"""
        # Arrange
        mock_rows = [
            (
                self.mandate_id,
                self.brand,
                self.file_name,
                self.file_url,
                self.file_content,
                self.created_at,
                self.updated_at,
                self.last_analyzed_at,
                self.release_id
            )
        ]
        self.cursor_mock.fetchall.return_value = mock_rows
        
        # Act
        results = self.repository.find_by_release_id(str(self.release_id))
        
        # Assert
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].id, self.mandate_id)
        self.assertEqual(results[0].brand, self.brand)
        
        self.cursor_mock.execute.assert_called()
        args = self.cursor_mock.execute.call_args[0]
        query = args[0].replace(" ", "").replace("\n", "")
        self.assertIn("SELECTid,brand,file_name,file_url,file_content,created_at,updated_at,last_analyzed_at,release_idFROMmandatesWHERErelease_id=%s", query)
        self.assertEqual(args[1][0], str(self.release_id))
    
    def test_find_by_release_id_with_error(self):
        """Test handling error when finding mandates by release ID"""
        # Arrange
        error_message = "Database error"
        self.cursor_mock.execute.side_effect = MySQLError(error_message)
        
        # Act & Assert
        with self.assertRaises(RepositoryError) as context:
            self.repository.find_by_release_id(self.release_id)
        
        self.assertIn(error_message, str(context.exception))
        self.cursor_mock.execute.assert_called_once()


if __name__ == "__main__":
    unittest.main()

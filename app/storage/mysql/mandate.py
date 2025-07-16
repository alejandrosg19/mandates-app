"""AbstractMandateRepository implementation for MySQL repository"""

from mysql import connector
from typing import List
from app.storage import repository
from typing_extensions import override
from typing import Optional
import datetime as dt

from app.domain.mandate import Mandate
from app.storage.mandate import AbstractMandateRepository

class MandateRepository(AbstractMandateRepository):
    """Implements MySQLConnectionAbstract to manipulate mandates in a MySQL database"""
    
    def __init__(self, connection: connector.MySQLConnection):
        """Creates a new MandateRepository for MySQL database"""
        self.connection = connection
    
    @override
    def add(self, mandate: Mandate) -> int:
        """Add a new mandate to the repository"""
        cursor = None
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """INSERT INTO mandates 
                      (id, brand, file_name, file_url, file_content, created_at, updated_at, last_analyzed_at, release_id)
                      VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(
                query,
                (
                    mandate.id,
                    mandate.brand,
                    mandate.file_name,
                    mandate.file_url,
                    mandate.file_content,
                    mandate.created_at,
                    mandate.updated_at,
                    mandate.last_analyzed_at,
                    mandate.release_id
                )
            )
            
            self.connection.commit()
            
            return mandate.id
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                f"Could not create mandate: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
    
    @override
    def update(self, mandate: Mandate) -> None:
        """Update an existing mandate"""
        cursor = None
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """UPDATE mandates
                      SET brand = %s, file_name = %s, file_url = %s, file_content = %s, 
                      updated_at = %s, last_analyzed_at = %s, release_id = %s
                      WHERE id = %s"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    mandate.brand,
                    mandate.file_name,
                    mandate.file_url,
                    mandate.file_content,
                    now,
                    mandate.last_analyzed_at,
                    mandate.release_id,
                    mandate.id
                )
            )
            
            self.connection.commit()
            
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                f"Could not update mandate: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
    
    @override
    def find_by_id(self, mandate_id: str) -> Optional[Mandate]:
        """Find a mandate by ID"""
        cursor = None
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """SELECT id, brand, file_name, file_url, file_content, 
                      created_at, updated_at, last_analyzed_at, release_id
                      FROM mandates
                      WHERE id = %s"""
            cursor.execute(query, (mandate_id,))
            
            row = cursor.fetchone()
            
            if not row:
                return None
            
            mandate = Mandate(
                id=row[0],
                brand=row[1],
                file_name=row[2],
                file_url=row[3],
                file_content=row[4],
                created_at=row[5],
                updated_at=row[6],
                last_analyzed_at=row[7],
                release_id=row[8]
            )
            
            return mandate
            
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                f"Could not find mandate: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
    
    @override
    def find_by_release_id(self, release_id: str) -> List[Mandate]:
        """Find mandates by release ID"""
        cursor = None
        mandates = []
        
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """SELECT id, brand, file_name, file_url, file_content, 
                      created_at, updated_at, last_analyzed_at, release_id
                      FROM mandates
                      WHERE release_id = %s
                      ORDER BY brand ASC, file_name ASC"""
            cursor.execute(query, (release_id,))

            all_rows = cursor.fetchall()
            
            mandates = [
                Mandate(
                    id,
                    brand,
                    file_name,
                    file_url,
                    file_content,
                    created_at,
                    updated_at,
                    last_analyzed_at,
                    release_id
                ) for id, brand, file_name, file_url, file_content, created_at, updated_at, last_analyzed_at, release_id in all_rows
            ]
            
            return mandates
            
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                f"Could not find mandates by release: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

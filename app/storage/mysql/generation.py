"""AbstractQuestionRepository implementation for MySQL repository"""

import json
import datetime as dt
from typing import List
from typing_extensions import override
from mysql import connector
from app.storage.generation import AbstractGenerationRepository
from app.domain.generation import Generation
from app.storage import repository


class GenerationRepository(AbstractGenerationRepository):
    """Implements AbstractGenerationRepository to manipulate mandate
    analisis generations in a MySQL database"""

    def __init__(self, connection: connector.MySQLConnection):
        """Creates a new ReleaseRepository to manipulate mandate analisis
        generations in a MySQL database"""
        self.connection = connection

    @override
    def find_all_by_release_id(self, release_id: int) -> List[Generation]:
        cursor = None
        try:
            if not self.connection.is_connected():
                raise repository.RepositoryError()

            cursor = self.connection.cursor()
            query = """SELECT id, releases_id, status, results, created_at, updated_at, deleted_at
                        FROM generations
                        WHERE releases_id = %s AND deleted_at IS NULL"""
            cursor.execute(query, (release_id,))
            all_rows = cursor.fetchall()
            generations = [
                Generation(
                    generation_id,
                    releases_id,
                    status,
                    results,
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for generation_id, releases_id, status, results, created_at, updated_at, deleted_at in all_rows
            ]
            return generations
        except Exception as mysql_error:
            raise repository.RepositoryError("could not fetch insight domains") from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

    @override
    def find_by_id_and_release_id(self, generation_id: str, release_id: int) -> List[Generation]:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError()

            cursor = self.connection.cursor()
            query = """SELECT id, releases_id, status, results, created_at, updated_at, deleted_at
                        FROM generations
                        WHERE id=%s AND releases_id = %s AND deleted_at IS NULL"""

            cursor.execute(query, (generation_id, release_id))

            all_rows = cursor.fetchall()
            generations = [
                Generation(
                    generation_id,
                    releases_id,
                    status,
                    results,
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for generation_id, releases_id, status, results, created_at, updated_at, deleted_at in all_rows
            ]

            return generations
        except Exception as mysql_error:
            raise repository.RepositoryError("could not fetch insight domains") from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

    @override
    def add(self, generation: Generation) -> None:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """INSERT INTO generations (id, releases_id, status, results, created_at)
            VALUES (%s, %s, %s, %s, %s)"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    generation.generation_id,
                    generation.releases_id,
                    generation.status,
                    generation.results,
                    now,
                ),
            )
            self.connection.commit()
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError("could not create a new generation") from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

    @override
    def remove(self, generation_id: str, release_id: int) -> None:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE generations
                          SET deleted_at = %s
                        WHERE id = %s AND release_id = %s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(query, (now, generation_id, release_id))
            if cursor.rowcount == 0:
                raise repository.NotFoundError(f"no analisis generation with id={generation_id} and release_id={release_id} was found")

            self.connection.commit()
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError("could not remove insight domain") from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def update(self, generation_id: str, release_id: int, generation: Generation) -> None:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE generations
                          SET status=%s, results=%s, updated_at=%s
                        WHERE id=%s AND releases_id=%s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            results = None
            if generation.results is not None:
                results = json.dumps(generation.results)

            cursor.execute(
                query,
                (
                    generation.status,
                    results,
                    now,
                    generation_id,
                    release_id,
                ),
            )
            if cursor.rowcount == 0:
                raise repository.NotFoundError(f"no analisis generation with id={generation_id} and release_id={release_id} was found")

            self.connection.commit()
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError("could not update generation") from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

# type: ignore[attr-defined]
# pylint: disable=C0103, W0622

"""AbstractQuestionRepository implementation for MySQL repository"""

import datetime as dt
import json

from mysql import connector
from typing_extensions import override

import app.domain.analysis as domain
from app.storage import repository
from app.storage.analysis import AbstractAnalysisRepository


class AnalysisRepository(AbstractAnalysisRepository):
    """Implements AbstractAnalysisRepository to manipulate mandate
    analisis analysis in a MySQL database"""

    def __init__(self, connection: connector.MySQLConnection):
        """Creates a new ReleaseRepository to manipulate mandate analisis
        analysis in a MySQL database"""
        self.connection = connection

    @override
    def find_all_by_releases_id(self, releases_id: int) -> list[domain.Analysis]:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """SELECT id, releases_id, status, results, created_at, updated_at, deleted_at
                        FROM analyses
                        WHERE releases_id=%s AND deleted_at IS NULL AND status='finished'
                        ORDER BY created_at DESC"""
            cursor.execute(query, (releases_id,))
            all_rows = cursor.fetchall()

            if not all_rows:
                return []

            analysis = [
                domain.Analysis(
                    id,
                    releases_id,
                    status,
                    results,
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for id, releases_id, status, results, created_at, updated_at, deleted_at in all_rows
            ]
            return analysis

        except (repository.NotFoundError, repository.RepositoryError) as error_to_raise:
            raise error_to_raise
        except Exception as mysql_error:
            raise repository.RepositoryError(
                "could not fetch analysis"
            ) from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

    @override
    def find_by_id_and_releases_id(self, id: str, releases_id: int) -> domain.Analysis:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError()

            cursor = self.connection.cursor()
            query = """SELECT id, releases_id, status, results, created_at, updated_at, deleted_at
                        FROM analyses
                        WHERE id=%s AND releases_id=%s AND deleted_at IS NULL"""

            cursor.execute(query, (id, releases_id))

            row = cursor.fetchone()
            if row is None:
                raise repository.NotFoundError("analysis not found")

            return domain.Analysis(
                id=row[0],
                releases_id=row[1],
                status=row[2],
                results=row[3],
                created_at=row[4],
                updated_at=row[5],
                deleted_at=row[6],
            )

        except repository.NotFoundError:
            raise
        except Exception as mysql_error:
            raise repository.RepositoryError(
                "could not fetch analysis"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def add(self, analysis: domain.Analysis) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """INSERT INTO analyses (id, releases_id, status, results, created_at)
            VALUES (%s, %s, %s, %s, %s)"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    analysis.id,
                    analysis.releases_id,
                    analysis.status,
                    json.dumps(analysis.results),
                    now,
                ),
            )
            self.connection.commit()
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not create a new analysis"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def remove(self, id: str, releases_id: int) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE analyses
                          SET deleted_at=%s
                        WHERE id=%s AND releases_id=%s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(query, (now, id, releases_id))
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no analisis analysis with id={id} "
                    f"and releases_id={releases_id} was found"
                )

            self.connection.commit()

        except (repository.NotFoundError, repository.RepositoryError) as error_to_raise:
            raise error_to_raise
        except Exception as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not remove analysis"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def update(self, id: str, releases_id: int, analysis: domain.Analysis) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE analyses
                          SET status=%s, results=%s, updated_at=%s
                        WHERE id=%s AND releases_id=%s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            results = None
            if analysis.results is not None:
                results = json.dumps(analysis.results)

            cursor.execute(
                query,
                (
                    analysis.status,
                    results,
                    now,
                    id,
                    releases_id,
                ),
            )
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no analisis analysis with "
                    f"id={id} and releases_id={releases_id} was found"
                )

            self.connection.commit()

        except repository.NotFoundError:
            raise
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not update analysis"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

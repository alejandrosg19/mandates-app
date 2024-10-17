# type: ignore[attr-defined]
"""AbstractQuestionRepository implementation for MySQL repository"""

import datetime as dt
import typing

from mysql import connector
from typing_extensions import override

import app.domain.release as domain
from app.storage import repository
from app.storage.release import AbstractReleaseRepository


class ReleaseRepository(AbstractReleaseRepository):
    """Implements AbstractReleaseRepository to manipulate mandate releases in a MySQL database"""

    def __init__(self, connection: connector.MySQLConnection):
        """Creates a new ReleaseRepository to manipulate mandate releases in a MySQL database"""
        self.connection = connection

    @override
    def find_all(self) -> typing.List[domain.Release]:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """SELECT id, name, brand, created_at, updated_at, deleted_at
                        FROM releases
                        WHERE deleted_at IS NULL"""

            cursor.execute(query)

            all_rows = cursor.fetchall()

            if all_rows is None:
                return []

            releases = [
                domain.Release(
                    id,
                    name,
                    brand,
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for id, name, brand, created_at, updated_at, deleted_at in all_rows
            ]
            return releases

        except (repository.NotFoundError, repository.RepositoryError) as error_to_raise:
            raise error_to_raise
        except Exception as mysql_error:
            raise repository.RepositoryError(
                "could not fetch releases"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def find_by_id(self, releases_id: int) -> domain.Release:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """SELECT id, name, brand, created_at, updated_at, deleted_at
                        FROM releases
                        WHERE id=%s AND deleted_at IS NULL"""

            cursor.execute(query, (releases_id,))

            row = cursor.fetchone()
            if row is None:
                raise repository.NotFoundError(
                    f"could not find the releases with id={releases_id}"
                )

            releases = domain.Release(
                id=row[0],
                name=row[1],
                brand=row[2],
                created_at=row[3],
                updated_at=row[4],
                deleted_at=row[5],
            )

            return releases
        except repository.NotFoundError:
            raise
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                "could not fetch releases"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def add(self, releases: domain.Release) -> int:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = "INSERT INTO releases (name, brand, created_at) VALUES (%s, %s, %s)"
            now = dt.datetime.now(dt.timezone.utc)

            cursor.execute(query, (releases.name, releases.brand, now))
            self.connection.commit()

            return cursor.lastrowid
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not create new releases"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def remove(self, releases_id: int) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE releases
                          SET deleted_at=%s
                        WHERE id=%s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(query, (now, releases_id))
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no releases with id={releases_id} was found"
                )

            self.connection.commit()
        except repository.NotFoundError:
            raise
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not remove releases"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def update(self, releases_id: int, releases: domain.Release) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE releases
                          SET name=%s, brand=%s, updated_at=%s
                        WHERE id=%d
                          AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    releases.name,
                    releases.brand,
                    now,
                    releases_id,
                ),
            )
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no releases with id={releases_id} was found"
                )

            self.connection.commit()

        except repository.NotFoundError:
            raise
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not update releases"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

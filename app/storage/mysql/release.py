"""AbstractQuestionRepository implementation for MySQL repository"""

import datetime as dt
import typing
from typing_extensions import override
from mysql import connector
from app.storage.release import AbstractReleaseRepository
from app.domain.release import Release
from app.storage import repository


class ReleaseRepository(AbstractReleaseRepository):
    """Implements AbstractReleaseRepository to manipulate mandate releases in a MySQL database"""

    def __init__(self, connection: connector.MySQLConnection):
        """Creates a new ReleaseRepository to manipulate mandate releases in a MySQL database"""
        self.connection = connection

    @override
    def find_all(self) -> typing.List[Release]:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """SELECT id, name, created_at, updated_at, deleted_at
                        FROM releases
                        WHERE deleted_at IS NULL"""

            cursor.execute(query)

            all_rows = cursor.fetchall()
            releases = [
                Release(
                    id,
                    name,
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for id, name, created_at, updated_at, deleted_at in all_rows
            ]
            return releases
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                "could not fetch releases"
            ) from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

    @override
    def find_by_id(self, release_id: int) -> Release:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """SELECT id, name, created_at, updated_at, deleted_at
                        FROM releases
                        WHERE id=%s AND deleted_at IS NULL"""

            cursor.execute(query, (release_id,))

            row = cursor.fetchone()
            if row is None:
                raise repository.NotFoundError(
                    f"could not find the release with id={release_id}"
                )

            release = Release(
                release_id=row[0],
                name=row[1],
                created_at=row[2],
                updated_at=row[3],
                deleted_at=row[4],
            )

            return release
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                "could not fetch releases"
            ) from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

    @override
    def add(self, release: Release) -> None:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = "INSERT INTO releases (name, created_at) VALUES (%s, %s)"
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                release.name,
                now,
            )
            self.connection.commit()
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not create new release"
            ) from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

    @override
    def remove(self, release_id: int) -> None:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE releases
                          SET deleted_at=%s
                        WHERE id=%s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(query, (now, release_id))
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no releases with id={release_id} was found"
                )

            self.connection.commit()
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not remove release"
            ) from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

    @override
    def update(self, release_id: int, release: Release) -> None:
        cursor = None
        try:
            if self.connection.is_connected() is False:
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE releases
                          SET name=%s, updated_at=%s
                        WHERE id=%d
                          AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    release.name,
                    now,
                    release_id,
                ),
            )
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no release with id={release_id} was found"
                )

            self.connection.commit()
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not update release"
            ) from mysql_error
        finally:
            if cursor is not None:
                cursor.close()

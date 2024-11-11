# type: ignore[attr-defined]
"""AbstractQuestionRepository implementation for MySQL repository"""

import datetime as dt

from mysql import connector
from typing_extensions import override

import app.domain.insight_domain as domain
from app.storage import repository
from app.storage.insight_domain import AbstractInsightDomainRepository


class InsightDomainRepository(AbstractInsightDomainRepository):
    """Implements AbstractInsightRepository to manipulate insight domains in a MySQL database"""

    def __init__(self, connection: connector.MySQLConnection):
        """Creates a new ReleaseRepository to manipulate mandate releases in a MySQL database"""
        self.connection = connection

    @override
    def find_all(self) -> list[domain.InsightDomain]:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """SELECT id, releases_id, name, brand, created_at, updated_at, deleted_at
                        FROM domains
                        WHERE deleted_at IS NULL"""

            cursor.execute(query)

            all_rows = cursor.fetchall()

            if not all_rows:
                return []

            insight_domains = [
                domain.InsightDomain(
                    id,
                    releases_id,
                    name,
                    brand,
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for id, releases_id, name, brand, created_at, updated_at, deleted_at in all_rows
            ]
            return insight_domains

        except (repository.NotFoundError, repository.RepositoryError) as error_to_raise:
            raise error_to_raise
        except Exception as mysql_error:
            raise repository.RepositoryError(
                "could not fetch insight domains"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def find_all_by_releases_id(self, releases_id: int) -> list[domain.InsightDomain]:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """SELECT id, releases_id, name, brand, created_at, updated_at, deleted_at
                        FROM domains
                        WHERE releases_id=%s AND deleted_at IS NULL"""

            cursor.execute(query, (releases_id,))

            all_rows = cursor.fetchall()
            if not all_rows:
                return []

            insight_domains = [
                domain.InsightDomain(
                    id,
                    releases_id,
                    name,
                    brand,
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for id, releases_id, name, brand, created_at, updated_at, deleted_at in all_rows
            ]
            return insight_domains
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                "could not fetch insight domains"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def add(self, insight_domain: domain.InsightDomain) -> int:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = "INSERT INTO domains (releases_id, name, brand, created_at) VALUES (%s, %s, %s, %s)"
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    insight_domain.releases_id,
                    insight_domain.name,
                    insight_domain.brand,
                    now,
                ),
            )
            self.connection.commit()

            return cursor.lastrowid
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not create a new insight domains"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def remove(self, insight_domain_id: int, releases_id: int) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE domains
                          SET deleted_at=%s
                        WHERE id=%s AND releases_id=%s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(query, (now, insight_domain_id, releases_id))
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no insight domain with id={insight_domain_id} was found"
                )

            self.connection.commit()

        except repository.NotFoundError:
            raise
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not remove insight domain"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def update(
        self,
        insight_domain_id: int,
        releases_id: int,
        insight_domain: domain.InsightDomain,
    ) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE domain
                          SET name=%s, brand=%s, updated_at=%s
                        WHERE id=%s
                          AND releases_id=%s
                          AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    insight_domain.name,
                    insight_domain.brand,
                    now,
                    insight_domain_id,
                    releases_id,
                ),
            )
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no insight domain with id={insight_domain_id} was found"
                )

            self.connection.commit()

        except repository.NotFoundError:
            raise
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not update insight domain"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

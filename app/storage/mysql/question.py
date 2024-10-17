# pylint: disable=C0103, W0622
"""AbstractQuestionRepository implementation for MySQL repository"""

import datetime as dt
import typing

from mysql import connector
from typing_extensions import override  # type: ignore[attr-defined]

from app.domain.question import Question
from app.storage import repository
from app.storage.question import AbstractQuestionRepository


class QuestionRepository(AbstractQuestionRepository):
    """Implements MySQLConnectionAbstract to manipulate questions in a MySQL database"""

    def __init__(self, connection: connector.MySQLConnection):
        """Creates a new QuestionRepository to save questions in a MySQL database"""
        self.connection = connection

    @override
    def find_all(self) -> typing.List[Question]:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """SELECT id, name, question, prompt, yes_or_no,
                              created_at, updated_at, deleted_at
                        FROM questions
                        WHERE deleted_at IS NULL"""

            cursor.execute(query)

            all_rows = cursor.fetchall()

            if all_rows is None:
                return []

            questions = [
                Question(
                    id,
                    name,
                    question,
                    prompt,
                    bool(yes_or_no),
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for id, name, question, prompt, yes_or_no, created_at, updated_at, deleted_at in all_rows
            ]
            return questions

        except (repository.NotFoundError, repository.RepositoryError) as error_to_raise:
            raise error_to_raise
        except Exception as mysql_error:
            raise repository.RepositoryError(
                "could not fetch questions"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def add(self, question: Question) -> int:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """INSERT INTO questions (name, question, prompt, yes_or_no, created_at)
                            VALUES (%s, %s, %s, %s, %s)"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    question.name,
                    question.question,
                    question.prompt,
                    question.yes_or_no,
                    now,
                ),
            )
            self.connection.commit()

            return int(cursor.lastrowid) if cursor.lastrowid else 0
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not create new question"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def remove(self, id: int) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE questions
                        SET deleted_at=%s
                        WHERE id=%s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(query, (now, id))
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no question with id={id} was found"
                )

            self.connection.commit()

        except repository.NotFoundError as not_found_error:
            raise not_found_error
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not remove question"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

    @override
    def update(self, id: int, question: Question) -> None:
        cursor = None
        try:
            self.connection.connect()
            if not self.connection.is_connected():
                raise repository.RepositoryError("Database connection error")

            cursor = self.connection.cursor()
            query = """UPDATE questions
                          SET name=%s, question=%s, prompt=%s, yes_or_no=%s, updated_at=%s
                        WHERE id=%s
                          AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    question.name,
                    question.question,
                    question.prompt,
                    question.yes_or_no,
                    now,
                    id,
                ),
            )
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no question with id={id} was found"
                )

            self.connection.commit()

        except repository.NotFoundError as not_found_error:
            raise not_found_error
        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not update question"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

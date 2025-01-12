# type: ignore[misc]
# pylint: disable=C0103, W0622
# bandit: skip B608
"""AbstractQuestionRepository implementation for MySQL repository"""

import datetime as dt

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
    def find_all(self, brand: str=None) -> list[Question]:
        cursor = None
        try:
            if not self.connection.is_connected():
                self.connection.connect()

            cursor = self.connection.cursor()

            query_brand_part = ""
            params = None
            if brand is not None:
                query_brand_part = "AND brand=%s"
                params = [brand]

            query = """SELECT id, brand, name, question, prompt, yes_or_no,
                              created_at, updated_at, deleted_at
                        FROM questions
                        WHERE deleted_at IS NULL
                        """ + query_brand_part

            cursor.execute(query, params)

            all_rows = cursor.fetchall()

            if all_rows is None:
                return []

            questions = [
                Question(
                    id,
                    brand,
                    name,
                    question,
                    prompt,
                    bool(yes_or_no),
                    created_at,
                    updated_at,
                    deleted_at,
                )
                for id, brand, name, question, prompt, yes_or_no, created_at, updated_at, deleted_at in all_rows
            ]
            return questions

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
            if not self.connection.is_connected():
                self.connection.connect()

            cursor = self.connection.cursor()
            query = """INSERT INTO questions (brand, name, question, prompt, yes_or_no, created_at)
                            VALUES (%s, %s, %s, %s, %s, %s)"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    question.brand,
                    question.name,
                    question.question,
                    question.prompt,
                    question.yes_or_no,
                    now,
                ),
            )
            self.connection.commit()

            return int(cursor.lastrowid)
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
            if not self.connection.is_connected():
                self.connection.connect()

            cursor = self.connection.cursor()
            query = """UPDATE questions
                        SET deleted_at=%s
                        WHERE id=%s AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(query, (now, id))
            if cursor.rowcount == 0:
                raise repository.NotFoundError(f"no question with id={id} was found")

            self.connection.commit()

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
            if not self.connection.is_connected():
                self.connection.connect()

            cursor = self.connection.cursor()
            query = """UPDATE questions
                          SET brand=%s, name=%s, question=%s, prompt=%s, yes_or_no=%s, updated_at=%s
                        WHERE id=%s
                          AND deleted_at IS NULL"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    question.brand,
                    question.name,
                    question.question,
                    question.prompt,
                    question.yes_or_no,
                    now,
                    id,
                ),
            )
            if cursor.rowcount == 0:
                raise repository.NotFoundError(f"no question with id={id} was found")

            self.connection.commit()

        except connector.Error as mysql_error:
            self.connection.rollback()
            raise repository.RepositoryError(
                "could not update question"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()

# type: ignore[no-untyped-def]
# pylint: disable=C0103, W0622
"""This module contains the blueprint for the question handlers"""

from flask import Blueprint, request, current_app
from melitk import logging

from app.application import question
from app.storage import repository


logger = logging.getLogger(__name__)


class QuestionBlueprint:
    """Blueprint for question handlers"""

    def __init__(self, question_service: question.Service):
        self.question_service = question_service
        # Crear el Blueprint
        self.blueprint = Blueprint("questions", __name__)
        # Llamar al método para registrar las rutas
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.blueprint.route("/", methods=["GET"])
        def list_all():
            """Lists all questions."""
            brand = request.args.get("brand")
            if brand is not None and brand not in ("visa", "mastercard"):
                return '{"message": "brand parameter is not valid"}', 400

            try:
                questions = self.question_service.get_all_questions(brand)
            except repository.RepositoryError as repository_error:
                current_app.logger.error(
                    "could not list questions",
                    extra={
                        "tags": {"brand": brand, "error": repository_error}
                    },
                    exc_info=True,
                )
                return "", 500

            return questions, 200

        @self.blueprint.route("/", methods=["POST"])
        def create():
            """Create endpoint, used to create a new question."""
            data = request.json
            try:
                new_question_id = self.question_service.create_question(
                    data["brand"], data["name"], data["question"], data["prompt"], data["yes_or_no"])
            except repository.RepositoryError as repository_error:
                current_app.logger.error(
                    "could not create question",
                    extra={
                        "tags": {"data": data, "error": repository_error}
                    },
                    exc_info=True,
                )
                return "", 500

            return {"id": new_question_id}, 201

        @self.blueprint.route("/<id>", methods=["PUT"])
        def update(id: int):
            """Create endpoint, used to create a new question."""
            data = request.json
            try:
                self.question_service.update_question(
                    id,
                    data["brand"],
                    data["name"],
                    data["question"],
                    data["prompt"],
                    data["yes_or_no"])
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError as repository_error:
                current_app.logger.error(
                    "could not update question",
                    extra={
                        "tags": {"id": id, "data": data, "error": repository_error}
                    },
                    exc_info=True,
                )
                return "", 500

            return "", 200

        @self.blueprint.route("/<id>", methods=["DELETE"])
        def remove(id: int):
            """Remove endpoint, used to remove a question."""
            try:
                self.question_service.delete_question(id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError as repository_error:
                current_app.logger.error(
                    "could not remove question",
                    extra={
                        "tags": {"id": id, "error": repository_error}
                    },
                    exc_info=True,
                )
                return "", 500

            return "", 200

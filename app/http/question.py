# type: ignore[no-untyped-def]
# pylint: disable=C0103, W0622
"""This module contains the blueprint for the question handlers"""

from flask import Blueprint, request

from app.application import question
from app.storage import repository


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
            try:
                questions = self.question_service.get_all_questions()
            except repository.RepositoryError:
                return "", 500

            return questions, 200

        @self.blueprint.route("/", methods=["POST"])
        def create():
            """Create endpoint, used to create a new question."""
            data = request.json
            try:
                new_question_id = self.question_service.create_question(
                    data["name"], data["question"], data["prompt"], data["yes_or_no"])
            except repository.RepositoryError:
                return "", 500

            return {"id": new_question_id}, 201

        @self.blueprint.route("/<id>", methods=["PUT"])
        def update(id: int):
            """Create endpoint, used to create a new question."""
            data = request.json
            try:
                self.question_service.update_question(
                    id,
                    data["name"],
                    data["question"],
                    data["prompt"],
                    data["yes_or_no"])
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

        @self.blueprint.route("/<id>", methods=["DELETE"])
        def remove(id: int):
            """Remove endpoint, used to remove a question."""
            try:
                self.question_service.delete_question(id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

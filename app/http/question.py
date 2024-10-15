# type: ignore[no-untyped-def]
"""This module contains the blueprint for the question handlers"""

from flask import Blueprint, request

from app.application.question import QuestionService
from app.storage import repository


class QuestionBlueprint:
    """Blueprint for question handlers"""

    def __init__(self, question_service: QuestionService):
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
            questions = self.question_service.get_all_questions()
            return questions, 200

        @self.blueprint.route("/", methods=["POST"])
        def create():
            """Create endpoint, used to create a new question."""
            data = request.json
            self.question_service.create_question(
                data["name"], data["question"], data["prompt"], data["yes_or_no"]
            )
            return "", 201

        @self.blueprint.route("/<question_id>", methods=["DELETE"])
        def remove(question_id: int):
            """Remove endpoint, used to remove a question."""
            try:
                self.question_service.delete_question(question_id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

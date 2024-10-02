"""This module defines the generation blueprint"""
import flask
from app.application.generation import GenerationService
from app.storage import repository

class GenerationBlueprint:
    """Blueprint for generation handlers"""

    def __init__(self, generation_service: GenerationService, release_blueprint: flask.Blueprint):
        self.generation_service = generation_service
        self.release_blueprint = release_blueprint
        # Crear el Blueprint
        self.blueprint = flask.Blueprint("generation", __name__)
        # Llamar al método para registrar las rutas
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.release_blueprint.route("/<int:release_id>/generations", methods=["GET"])
        @self.blueprint.route("/", methods=["GET"])
        def list_all_generations(release_id: int):
            """Lists all mandate analisis generations"""
            generations = self.generation_service.get_all_generations(release_id)
            return generations, 200

        @self.release_blueprint.route("/<int:release_id>/generations", methods=["GET"])
        @self.blueprint.route("/<id>", methods=["GET"])
        def get(generation_id: str, release_id: int):
            """Remove endpoint, used to remove a mandate analisis generation"""
            try:
                generation = self.generation_service.get_generation_by_id_and_release_id(generation_id, release_id)
                return generation
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

        @self.release_blueprint.route("/<int:release_id>/generations", methods=["DELETE"])
        @self.blueprint.route("/<id>", methods=["DELETE"])
        def remove_generation(generation_id: str, release_id: int):
            """Remove endpoint, used to remove a mandate analisis generation"""
            try:
                self.generation_service.delete_generation(generation_id, release_id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

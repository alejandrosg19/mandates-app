# type: ignore[no-untyped-def]
"""This module defines the analysis blueprint"""

import flask

from app.application.analysis import AnalysisService
from app.storage import repository


class AnalysisBlueprint:
    """Blueprint for analysis handlers"""

    def __init__(
        self, analysis_service: AnalysisService, release_blueprint: flask.Blueprint
    ):
        self.analysis_service = analysis_service
        self.release_blueprint = release_blueprint
        # Create Blueprint
        self.blueprint = flask.Blueprint("analysis", __name__)
        # Call method to register routes
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.release_blueprint.route("/<int:releases_id>/analysis", methods=["GET"])
        @self.blueprint.route("/", methods=["GET"])
        def list_all_analysis(releases_id: int):
            """Lists all mandate analisis analysis"""
            analysis = self.analysis_service.get_all_analysis(releases_id)
            return analysis, 200

        @self.release_blueprint.route(
            "/<int:releases_id>/analysis/<int:analysis_id>", methods=["GET"]
        )
        @self.blueprint.route("/", methods=["GET"])
        def get(analysis_id: str, releases_id: int):
            """Remove endpoint, used to remove a mandate analisis analysis"""
            try:
                analysis = self.analysis_service.get_analysis_by_id_and_releases_id(
                    analysis_id, releases_id
                )
                return analysis
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

        @self.release_blueprint.route(
            "/<int:releases_id>/analysis/<int:analysis_id>", methods=["DELETE"]
        )
        @self.blueprint.route("/", methods=["DELETE"])
        def remove_analysis(analysis_id: str, releases_id: int):
            """Remove endpoint, used to remove a mandate analisis analysis"""
            try:
                self.analysis_service.delete_analysis(analysis_id, releases_id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

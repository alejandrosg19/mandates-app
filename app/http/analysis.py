# type: ignore[no-untyped-def]
# pylint: disable=C0103, W0622
"""This module defines the analysis blueprint"""

import flask

import app.application.analysis as app_analysis
from app.storage import repository


class AnalysisBlueprint:
    """Blueprint for analysis handlers"""

    def __init__(self, analysis_service: app_analysis.Service):
        self.analysis_service = analysis_service
        # Create Blueprint
        self.blueprint = flask.Blueprint("analysis", __name__)
        # Call method to register routes
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.blueprint.route("/<int:releases_id>/analyses", methods=["GET"])
        def list_all_analyses(releases_id: int):
            """Lists all mandate analisis analysis"""
            try:
                return self.analysis_service.get_all_analysis(releases_id), 200
            except repository.RepositoryError:
                return "", 500

        @self.blueprint.route("/<int:releases_id>/analyses/latest", methods=["GET"])
        def get_last_analysis(releases_id: int):
            """Lists all mandate analisis analysis"""
            try:
                return self.analysis_service.get_last_analysis(releases_id), 200
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

        @self.blueprint.route("/<int:releases_id>/analyses/<int:id>", methods=["GET"])
        def get(id: str, releases_id: int):
            """Remove endpoint, used to remove a mandate analisis analysis"""
            try:
                analysis = self.analysis_service.get_analysis_by_id_and_releases_id(
                    id, releases_id
                )
                return analysis
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

        @self.blueprint.route(
            "/<int:releases_id>/analyses/<int:id>", methods=["DELETE"]
        )
        def remove_analysis(id: str, releases_id: int):
            """Remove endpoint, used to remove a mandate analisis analysis"""
            try:
                self.analysis_service.delete_analysis(id, releases_id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

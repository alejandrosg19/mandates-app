# type: ignore[no-untyped-def]
"""This module contains the blueprint for the insight domain handlers"""

import flask

from app.application.insight_domain import InsightDomainService
from app.storage import repository


class InsightDomainBlueprint:
    """Blueprint for insight domain handlers"""

    def __init__(
        self,
        insight_domain_service: InsightDomainService,
        release_blueprint: flask.Blueprint,
    ):
        self.insight_domain_service = insight_domain_service
        self.release_blueprint = release_blueprint

        # Create the Blueprint
        self.blueprint = flask.Blueprint("insight_domain", __name__)

        # Call the method to register the routes
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.release_blueprint.route("/<int:releases_id>/domains", methods=["GET"])
        @self.blueprint.route("/", methods=["GET"])
        def list_all(releases_id: int):
            """Lists all insight domains"""
            insight_domains = self.insight_domain_service.get_all_domains(releases_id)
            return insight_domains, 200

        @self.release_blueprint.route("/<int:releases_id>/domains", methods=["POST"])
        @self.blueprint.route("/", methods=["POST"])
        def create(releases_id: int):
            """Create endpoint, used to create a new insight domain"""
            data = flask.request.json
            self.insight_domain_service.create_domain(releases_id, data["name"])
            return "", 201

        @self.release_blueprint.route(
            "/<int:releases_id>/domains/<int:insight_domain_id>", methods=["DELETE"]
        )
        @self.blueprint.route("/", methods=["DELETE"])
        def remove(insight_domain_id: int, releases_id: int):
            """Remove endpoint, used to remove an insight domain."""
            try:
                self.insight_domain_service.delete_domain(
                    insight_domain_id, releases_id
                )
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

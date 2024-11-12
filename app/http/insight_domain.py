# type: ignore[no-untyped-def]
# pylint: disable=W0703, W0622
"""This module contains the blueprint for the insight domain handlers"""

import flask

from app.application import insight_domain
from app.storage import repository


class InsightDomainBlueprint:
    """Blueprint for insight domain handlers"""

    def __init__(
        self,
        insight_domain_service: insight_domain.Service,
        releases_blueprint: flask.Blueprint,
    ):
        self.insight_domain_service = insight_domain_service
        self.releases_blueprint = releases_blueprint

        # Create the Blueprint
        self.blueprint = flask.Blueprint("insight_domain", __name__)

        # Call the method to register the routes
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.releases_blueprint.route("/<int:releases_id>/domains", methods=["GET"])
        @self.blueprint.route("/", methods=["GET"])
        def list_all(releases_id: int):
            """Lists all insight domains"""
            try:
                insight_domains = self.insight_domain_service.get_all_domains(releases_id)
            except repository.RepositoryError:
                return "", 500
            return insight_domains, 200

        @self.releases_blueprint.route("/<int:releases_id>/domains", methods=["POST"])
        @self.blueprint.route("/", methods=["POST"])
        def create(releases_id: int):
            """Create endpoint, used to create a new insight domain"""
            data = flask.request.json
            try:
                new_insight_domain_id = self.insight_domain_service.create_domain(releases_id, data["name"], data["brand"])
            except Exception:
                return "", 500
            return {"id": new_insight_domain_id}, 201

        @self.releases_blueprint.route(
            "/<int:releases_id>/domains/<int:id>", methods=["DELETE"]
        )
        @self.blueprint.route("/", methods=["DELETE"])
        def remove(id: int, releases_id: int):
            """Remove endpoint, used to remove an insight domain."""
            try:
                self.insight_domain_service.delete_domain(
                    id, releases_id
                )
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

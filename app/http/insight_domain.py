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

        @self.release_blueprint.route("/<int:release_id>/domains", methods=["GET"])
        @self.blueprint.route("/", methods=["GET"])
        def list_all(release_id: int):
            """Lists all insight domains"""
            insight_domains = self.insight_domain_service.get_all_domains(release_id)
            return insight_domains, 200

        @self.release_blueprint.route("/<int:release_id>/domains", methods=["POST"])
        @self.blueprint.route("/", methods=["POST"])
        def create(release_id: int):
            """Create endpoint, used to create a new insight domain"""
            data = flask.request.json
            self.insight_domain_service.create_domain(release_id, data["name"])
            return "", 201

        @self.release_blueprint.route("/<int:release_id>/domains", methods=["DELETE"])
        @self.blueprint.route("/<int:id>", methods=["DELETE"])
        def remove(insight_domain_id: int, release_id: int):
            """Remove endpoint, used to remove an insight domain."""
            try:
                self.insight_domain_service.delete_domain(insight_domain_id, release_id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

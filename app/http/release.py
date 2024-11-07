# type: ignore[no-untyped-def]
# pylint: disable=W0703, W0622, C0103
"""Release handlers"""

import flask
from melitk.workqueues import (
    StandardProduceResponse,
    WQStandardProducer,
    new_workqueue_standard_producer,
)

import app.application.mandate as mandate
import app.application.release as app_releases
from app.config import config
from app.storage import repository


class ReleaseBlueprint:
    """Blueprint for insight domain handlers"""

    def __init__(
        self,
        releases_service: app_releases.Service,
        mandate_service: mandate.Service,
        worker_config: config.Worker,
    ):
        self.releases_service = releases_service
        self.mandate_service = mandate_service
        self.worker_config = worker_config
        # Crear el Blueprint
        self.blueprint = flask.Blueprint("releases", __name__)
        # Llamar al método para registrar las rutas
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.blueprint.route("/", methods=["GET"])
        def list_all_releases():
            """Lists all releases."""
            try:
                releases = self.releases_service.get_all_releases()
            except repository.RepositoryError:
                return "", 500

            return releases, 200

        @self.blueprint.route("/", methods=["POST"])
        def create_releases():
            """Create endpoint, used to create a new releases."""
            data = flask.request.json
            try:
                new_release_id = self.releases_service.create_releases(data["name"], data["brand"])
            except repository.RepositoryError:
                return "", 500

            return {"id": new_release_id}, 201

        @self.blueprint.route("/<int:releases_id>/analyze", methods=["POST"])
        def analyze_releases(releases_id: int):
            """Analyze endpoint, used to initiate an analisis for all docs
            containing the entire releases"""
            try:
                producer: WQStandardProducer = new_workqueue_standard_producer(
                    self.worker_config.queue
                )
                analysis_task = {
                    "releases_id": releases_id,
                }
                response: StandardProduceResponse = producer.produce(analysis_task)
                analysis_task["queue_task_id"] = response.task_id

                return flask.jsonify(analysis_task), 204
            except Exception as generic_error:
                flask.current_app.logger.error(
                    "could not analize mandate.",
                    extra={
                        "tags": {"releases_id": releases_id, "error": generic_error}
                    },
                    exc_info=True,
                )
                return (
                    flask.jsonify(
                        {
                            "code": "internal_server_error",
                            "message": """is not possible to analyze the releases mandates at this moment""",
                        }
                    ),
                    500,
                )

        @self.blueprint.route("/<int:id>", methods=["DELETE"])
        def remove_releases(id: int):
            """Remove endpoint, used to remove a releases."""
            try:
                self.releases_service.delete_releases(id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

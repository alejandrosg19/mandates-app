# type: ignore[no-untyped-def]
# pylint: disable=W0703
"""Release handlers"""

import flask
from melitk.workqueues import (
    StandardProduceResponse,
    WQStandardProducer,
    new_workqueue_standard_producer,
)

import app.application.mandate as mandate
import app.application.release as app_release
from app.config import config
from app.storage import repository


class ReleaseBlueprint:
    """Blueprint for insight domain handlers"""

    def __init__(
        self,
        release_service: app_release.Service,
        mandate_service: mandate.Service,
        worker_config: config.Worker,
    ):
        self.release_service = release_service
        self.mandate_service = mandate_service
        self.worker_config = worker_config
        # Crear el Blueprint
        self.blueprint = flask.Blueprint("release", __name__)
        # Llamar al método para registrar las rutas
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.blueprint.route("/", methods=["GET"])
        def list_all_releases():
            """Lists all releases."""
            releases = self.release_service.get_all_releases()
            return releases, 200

        @self.blueprint.route("/", methods=["POST"])
        def create_release():
            """Create endpoint, used to create a new release."""
            data = flask.request.json
            self.release_service.create_release(data["name"], data["brand"])
            return "", 201

        @self.blueprint.route("/<int:releases_id>/analyze", methods=["POST"])
        def analyze_release(releases_id: int):
            """Analyze endpoint, used to initiate an analisis for all docs
            containing the entire release"""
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
                            "message": """is not possible to analyze the release mandates at this moment""",
                        }
                    ),
                    500,
                )

        @self.blueprint.route("/<int:releases_id>", methods=["DELETE"])
        def remove_release(releases_id: int):
            """Remove endpoint, used to remove a release."""
            try:
                self.release_service.delete_release(releases_id)
            except repository.NotFoundError:
                return "", 404
            except repository.RepositoryError:
                return "", 500

            return "", 200

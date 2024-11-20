# pylint: disable=W0703, C0103, W0622
# type: ignore[no-untyped-def]
# type: ignore[name-defined]

"""Module with mandates endpoints."""

import threading
import uuid
from http import HTTPStatus
from melitk import logging

import flask
from melitk.workqueues import WQWorker, new_workqueue_worker

from app.application import mandate
from app.config import config

logger = logging.getLogger(__name__)

class TaskBlueprint:
    """Blueprint for analysis handlers"""

    def __init__(self, worker_config: config.Worker, mandate_service: mandate.Service):
        self.worker_config = worker_config
        self.mandate_service = mandate_service
        # Crear el Blueprint
        self.blueprint = flask.Blueprint(
            "task",
            __name__,
        )
        # Llamar al método para registrar las rutas
        self.register_routes()

    # Worker
    def generate_mandates(self, task_token: str, releases_id: int) -> None:
        """Generate the analisis of mandates"""
        worker: WQWorker = new_workqueue_worker(self.worker_config.group)
        try:
            id = str(uuid.uuid4())
            self.mandate_service.analyze(id, releases_id)
            worker.send_success_task_result(task_token)
        except Exception as generic_error:
            error_details = str(generic_error.__dict__)
            worker.send_error_task_result(task_token, error_details)
            logger.error("error while analyzing: %s", error_details)

    def register_routes(self) -> None:
        """Registers all routes"""

        @self.blueprint.route("/accept-task", methods=["POST"])
        def accept_task():
            payload = flask.request.get_json()
            releases_id = payload["input"]["releases_id"]
            try:
                payload = flask.request.get_json()
                task_token = payload["task_token"]
                background_task = threading.Thread(
                    target=self.generate_mandates, args=[task_token, releases_id]
                )
                background_task.start()
                return flask.Response(
                    WQWorker.build_accept_task_assignment(),
                    status=HTTPStatus.OK,
                    mimetype="application/json",
                )
            except Exception as generic_error:
                flask.current_app.logger.error(
                    "could not accept task for mandates analisis",
                    extra={
                        "tags": {"releases_id": releases_id, "error": generic_error}
                    },
                    exc_info=True,
                )
                return flask.Response(
                    response={
                        "code": "bad_request",
                        "message": "no se puede inicializar la tarea de análisis de mandates",
                    },
                    status=HTTPStatus.BAD_REQUEST,
                )

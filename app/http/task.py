"""Module with mandates endpoints."""

import threading
import uuid
from http import HTTPStatus
import flask
from melitk.workqueues import (
    WQWorker,
    new_workqueue_worker,
)

from app.config import config
from app.application.mandate import MandateService


class TaskBlueprint:
    """Blueprint for analysis handlers"""

    def __init__(self, worker_config: config.Worker, mandate_service: MandateService):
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
    def generate_mandates(self, task_token: str, release_id: int) -> None:
        """Generate the analisis of mandates"""
        print(self.worker_config.group)
        worker: WQWorker = new_workqueue_worker(self.worker_config.group)
        try:
            analysis_id = str(uuid.uuid4())
            self.mandate_service.analyze(analysis_id, release_id)
            worker.send_success_task_result(task_token)
        except Exception as generic_error:
            worker.send_error_task_result(task_token, str(generic_error))

    def register_routes(self) -> None:
        """Registers all routes"""

        @self.blueprint.route("/accept-task", methods=["POST"])
        def accept_task():
            payload = flask.request.get_json()
            release_id = payload["input"]["release_id"]
            try:
                payload = flask.request.get_json()
                task_token = payload["task_token"]
                background_task = threading.Thread(
                    target=self.generate_mandates, args=[task_token, release_id]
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
                    extra={"tags": {"release_id": id, "error": generic_error}},
                    exc_info=True,
                )
                return flask.Response(
                    response={
                        "code": "bad_request",
                        "message": "no se puede inicializar la tarea de análisis de mandates",
                    },
                    status=HTTPStatus.BAD_REQUEST,
                )

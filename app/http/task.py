# pylint: disable=W0703, C0103, W0622, R0913
# type: ignore[no-untyped-def]
# type: ignore[name-defined]

"""Module with mandates endpoints."""

import uuid
import datetime
import threading
from http import HTTPStatus

import flask
from googleapiclient import discovery
from dateutil.relativedelta import relativedelta

from melitk import logging
from melitk.workqueues import WQWorker, new_workqueue_worker

from app.infra import visa
from app.config import config
from app.infra import mastercard
from app.application import mandate
from flask.globals import _request_ctx_stack

logger = logging.getLogger(__name__)


class TaskBlueprint:
    """Blueprint for analysis handlers"""

    def __init__(
        self,
        worker_config: config.Worker,
        mandate_service: mandate.Service,
        drive_client: discovery.Resource,
        credentials: dict,
        upload_folder: config.MandateFolder,
    ):
        self.worker_config = worker_config
        self.mandate_service = mandate_service
        self.drive_client = drive_client
        self.credentials = credentials
        self.upload_folder = upload_folder
        # Crear el Blueprint
        self.blueprint = flask.Blueprint(
            "task",
            __name__,
        )
        # Llamar al método para registrar las rutas
        self.register_routes()

    # Worker
    def _analyze_mandates(self, task_token: str, releases_id: int, ctx: dict) -> None:
        """Generate the analisis of mandates"""
        worker: WQWorker = new_workqueue_worker(self.worker_config.group)
        try:
            id = str(uuid.uuid4())
            self.mandate_service.analyze(id, releases_id, ctx)
            worker.send_success_task_result(task_token)
        except Exception as generic_error:
            error_details = str(generic_error.__dict__)
            worker.send_error_task_result(task_token, error_details)
            logger.error("error while analyzing: %s", error_details)

    def register_routes(self) -> None:
        """Registers all routes"""

        @self.blueprint.route("/accept-task", methods=["POST"])
        def accept_task():
            """Enpoint to process tasks initiated by a workqueue to analize mandates"""
            payload = flask.request.get_json()
            releases_id = payload["input"]["releases_id"]
            try:
                payload = flask.request.get_json()
                task_token = payload["task_token"]
                traceability_headers = {}
                if flask.has_request_context():
                    request_headers = flask.request.headers
                    traceability_headers = {
                        key: value for key, value in request_headers.items()
                        if key.lower().startswith("x-")
                    }
                background_task = threading.Thread(
                    target=self._analyze_mandates, args=[task_token, releases_id, traceability_headers]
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

        @self.blueprint.route("/download-files", methods=["POST"])
        def download_files():
            """Downloads mastercard files in the folder specified for de card network (card-network-name parameter).
            If no folder is provided it downloads the last month before the actual month.

            Example request: /download-files?card-network-name=mastercard&folder=2024-12"""
            folder = flask.request.args.get("folder")  # must be in format YYYY-MM
            from_date = None
            if folder:
                from_date = datetime.datetime.strptime(f"{folder}-01", "%Y-%m-%d").date()
            else:
                last_month = datetime.datetime.now(datetime.timezone.utc).date() - relativedelta(months=1)
                folder = last_month.strftime("%Y-%m")
                from_date = datetime.datetime.strptime(f"{folder}-01", "%Y-%m-%d").date()

            to_date = from_date + relativedelta(months=1) - relativedelta(days=1)
            card_network_name = flask.request.args.get("card-network-name")
            logger.info(
                "downloading %s files",
                card_network_name,
                extra={"tags": {"from": from_date, "to": to_date}},
            )
            # upload funcs have same signature, if it changes then refactor this code.
            upload_func = mastercard.upload_files
            upload_folder = self.upload_folder.mastercard
            creds = self.credentials[card_network_name]
            if card_network_name == "visa":
                upload_func = visa.upload_files
                upload_folder = self.upload_folder.visa

            try:
                upload_func(
                    self.drive_client,
                    creds["user"], creds["password"],
                    folder,
                    from_date,
                    to_date,
                    upload_folder,
                )
            except Exception as exception:
                logger.error(
                    "an unexpected error has occurred",
                    extra={"tags": {"folder": folder, "error": exception}},
                )
                return flask.Response(status=HTTPStatus.INTERNAL_SERVER_ERROR)

            return flask.Response(status=HTTPStatus.NO_CONTENT)

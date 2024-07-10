"""Module with mandates endpoints."""
from app.mandates.database import add_to_lastest_generations, get_database_client, get_latest_generations
from app.mandates.mandates import Mandates
from flask import Blueprint, render_template, jsonify, request, Response, current_app
from melitk.kvsclient import Item
from melitk.kvsclient.exceptions import KeyNotFoundError
from melitk.workqueues import new_workqueue_standard_producer, WQStandardProducer, StandardProduceResponse
from http import HTTPStatus
import threading
from melitk.workqueues import WQWorker, new_workqueue_worker
import uuid
from datetime import datetime
from melitk import logging

logger = logging.getLogger(__name__)
mandates_app = Blueprint(
    "mandates", 
    __name__,
    static_url_path='',
    static_folder='../../frontend/dist/mandates',
    template_folder='../../frontend/dist'
)


@mandates_app.route('/', defaults={'path': ''})
@mandates_app.route("/<string:path>")
@mandates_app.route("/<string:path>/<string:path2>")
@mandates_app.route('/<path:path>')
def index(path, path2 = 2):
    if path.endswith('.js') or path.endswith('.css'):
        return mandates_app.send_static_file(path)
    return render_template('index.html')

@mandates_app.route("/start-task", methods=["POST"])
def start_task():
    dbClient = get_database_client()

    config = dbClient.get('config')
    generationTask = {
        'id': str(uuid.uuid4()),
        'config': config.value,
        'status': 'queued',
        'queued_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'progress': 0
    }

    producer: WQStandardProducer = new_workqueue_standard_producer("mandates-queue")
    response: StandardProduceResponse = producer.produce(generationTask)
    generationTask['queue_task_id'] = response.task_id


    item = Item(generationTask['id'], generationTask)
    dbClient.save(item)

    add_to_lastest_generations(dbClient, generationTask['id'])
    return jsonify(generationTask), 201

@mandates_app.route("/get_task/<task_id>", methods=["get"])
def get_task(task_id):
    dbClient = get_database_client()
    try:
        item = dbClient.get(task_id)
        return jsonify(item.value), 200
    except KeyNotFoundError:
        return Response(status=HTTPStatus.NOT_FOUND)

@mandates_app.route("/config", methods=["GET", "POST"])
def config():
    dbClient = get_database_client()
    if request.method == 'POST':
        newConfig = request.get_json()
        item = Item('config', newConfig)
        dbClient.update(item)
        return jsonify(newConfig), 200

    config = None
    try:
        item = dbClient.get('config')
        config = item.value
    except KeyNotFoundError:
        defaultConfig = {
            'questions': [
                {
                    "text": "¿Necesita el emisor modificar su implementación debido a las nuevas regulaciones?",
                    "field": "Para Emisores",
                    "prompt": "You must respond with 'yes' or 'not' in spanish.",
                    "yesOrNo": True,
                },
                {
                    "text": "¿Estos cambios afectan a los emisores en algún país de Latinoamérica?",
                    "field": "Para Latinoamérica",
                    "prompt": "You must respond with 'yes' or 'not' in spanish.",
                    "yesOrNo": True,
                },
                {
                    "text": "¿Me puedes hacer un breve resumen resaltando lo más importante?",
                    "field": "Detalles de Campos",
                    "prompt": "You must answer with 100 words or less.",
                    "yesOrNo": False,
                },
            ],
            'domains': [
                {"domain_name": "mastercard-m-an8303-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an8425-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9036-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9089-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9186-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9302-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9333-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9341-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9385-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9410-es-la", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an9428-en-us", "date": "Abril 2024"},
                {"domain_name": "test-file-AI14030", "date": "Abril 2024"},
                {"domain_name": "test-file-AI14062", "date": "Abril 2024"},
                {"domain_name": "test-file-AI14031", "date": "Abril 2024"},
                {"domain_name": "test-file-AI3953", "date": "Abril 2024"},
                {"domain_name": "test-file-AI13851", "date": "Abril 2024"},
                {"domain_name": "test-file-AI13842", "date": "Abril 2024"},
                {"domain_name": "mastercard-m-an8420-en-us", "date": "Mayo 2024"}
            ]
        }

        item = Item('config', defaultConfig)
        dbClient.save(item)
        config = defaultConfig


    return jsonify(config), 200

@mandates_app.route('/latest_tasks')
def latest_tasks():
    dbClient = get_database_client()
    tasks = get_latest_generations(dbClient)
    return jsonify(tasks), 200


# Worker
def generate_mandates(payload):
    worker: WQWorker = new_workqueue_worker('mandates-worker-group')

    dbClient = get_database_client()
    task_input = payload['input']
    try:
        mandates = Mandates({
            "user_name": "cescobedo",
            "api_client": "app",
            "base_url": "http://insights-service.melisystems.com/v1"
        }, task_input['id'], dbClient)

        mandates.run(task_input['config']['domains'], task_input['config']['questions'])
        worker.send_success_task_result(payload['task_token'])
    except Exception as e:
        task = dbClient.get(task_input['id'])
        task.value['status'] = 'failed'
        dbClient.update(task)
        logger.exception(e)
        worker.send_error_task_result(payload['task_token'])

def start_background_generation(payload):
    th = threading.Thread(target=generate_mandates, args=[payload])
    th.start()

@mandates_app.route("/accept_task", methods=['POST'])
def post():
    try:
        payload = request.get_json()
        start_background_generation(payload)
        return Response(WQWorker.build_accept_task_assignment(), status=HTTPStatus.OK, mimetype = 'application/json')
    except Exception as e:
        return Response(status=HTTPStatus.BAD_REQUEST)

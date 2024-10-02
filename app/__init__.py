"""Flask app creation."""

import os
import logging
from flask import Flask
from mysql import connector
from melitk import logging as meli_logging
from melitk import melipass
from app.http.ping import ping
from app.http import question
from app.http import insight_domain
from app.http import release
from app.http import generation
from app.http import task
from app.application.mandate import MandateService
from app.application.question import QuestionService
from app.application.insight_domain import InsightDomainService
from app.application.release import ReleaseService
from app.application.generation import GenerationService
from app.storage.mysql.question import QuestionRepository
from app.storage.mysql.insight_domain import InsightDomainRepository
from app.storage.mysql.release import ReleaseRepository
from app.storage.mysql.generation import GenerationRepository
from app.config import config
from app.infra import assistants

logger = meli_logging.getLogger(__name__)


def _create_mysql_connection(
    mysql_config: config.MySQL,
) -> connector.MySQLConnection:
    """Establishes a new connection to a MySQL database"""
    cluster = mysql_config.cluster.upper()
    schema = mysql_config.schema.upper()
    db_endpoint_env = f"DB_MYSQL_{cluster}_{schema}_{schema}_ENDPOINT"
    db_endpoint = os.getenv(db_endpoint_env, default="localhost:3306")
    db_user_env = f"DB_MYSQL_{cluster}_{schema}_{schema}_WPROD_USER"
    db_user = os.getenv(db_user_env, default="root")
    db_pass_env = f"DB_MYSQL_{cluster}_{schema}_{schema}_WPROD"
    db_pass = melipass.get_env(db_pass_env, default="toor")

    db_host, db_port = db_endpoint.split(":")
    connection = connector.MySQLConnection(
        host=db_host,
        port=int(db_port),
        user=db_user,
        password=db_pass,
        database=mysql_config.schema,
    )

    return connection


def create_app():
    """Create Flask app."""
    app = Flask(__name__)

    app.logger.addHandler(meli_logging.handler)
    app.logger.setLevel(logging.INFO)

    # accepts both /endpoint and /endpoint/ as valid URLs
    app.url_map.strict_slashes = False
    # load app configurations
    configuration = config.load()

    # create mysql connection
    mysql_connection = _create_mysql_connection(configuration.storage.mysql)

    # create AI assistant
    ai_assistant = assistants.AIAssistant(
        base_url=configuration.insight_service.url,
        api_client=configuration.insight_service.api_client,
        user_name=configuration.insight_service.user_name,
    )

    # configure blueprints
    question_repository = QuestionRepository(mysql_connection)
    question_service = QuestionService(question_repository)
    question_blueprint = question.QuestionBlueprint(question_service=question_service)

    generation_repository = GenerationRepository(mysql_connection)
    generation_service = GenerationService(generation_repository)

    insight_domain_repository = InsightDomainRepository(mysql_connection)
    insight_domain_service = InsightDomainService(insight_domain_repository)

    release_repository = ReleaseRepository(mysql_connection)
    release_service = ReleaseService(release_repository)

    mandate_service = MandateService(
        ai_assistant,
        generation_service,
        release_repository,
        insight_domain_repository,
        question_repository,
    )

    release_blueprint = release.ReleaseBlueprint(release_service, mandate_service, configuration.worker)

    insight_domain_blueprint = insight_domain.InsightDomainBlueprint(insight_domain_service, release_blueprint.blueprint)
    generation_blueprint = generation.GenerationBlueprint(generation_service, release_blueprint.blueprint)

    task_blueprint = task.TaskBlueprint(configuration.worker, mandate_service)

    # Active endpoints:
    app.register_blueprint(ping, url_prefix="/")
    app.register_blueprint(release_blueprint.blueprint, url_prefix="/mandates/releases")
    app.register_blueprint(insight_domain_blueprint.blueprint)
    app.register_blueprint(generation_blueprint.blueprint)
    app.register_blueprint(question_blueprint.blueprint, url_prefix="/mandates/questions")
    app.register_blueprint(task_blueprint.blueprint)

    return app

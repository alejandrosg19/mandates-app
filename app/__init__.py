# type: ignore[attr-defined]
# pylint: disable=W0703
"""Flask app creation."""

import logging
import os
import base64
import json

from flask import Flask
from melitk import logging as meli_logging
from melitk import melipass
from melitk.secrets import SecretClient
from mysql import connector
from google.oauth2 import service_account
from googleapiclient import discovery
import app.application.analysis as app_analysis
import app.application.insight_domain as app_insight_domain
import app.application.mandate as mandate
import app.application.question as app_question
import app.application.release as app_releases
import app.application.conversation as app_conversation

from app.config import config
from app.http import analysis, insight_domain, question, release, task, chat
from app.http.ping import ping
from app.infra import assistants
from app.storage.mysql.analysis import AnalysisRepository
from app.storage.mysql.insight_domain import InsightDomainRepository
from app.storage.mysql.question import QuestionRepository
from app.storage.mysql.release import ReleaseRepository

from app.storage.mysql.conversation import ConversationRepository
from app.storage.mysql.mandate import MandateRepository
from app.http.conversation import ConversationBlueprint
from app.infra.genai import GenAIClient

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


def _create_drive_client(gcp_credentials: str) -> discovery.Resource:
    json_credentials = base64.b64decode(gcp_credentials)
    creds = service_account.Credentials.from_service_account_info(json.loads(json_credentials))
    return discovery.build('drive', 'v3', credentials=creds)

# pylint: disable=R0914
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
        retry_delay=configuration.insight_service.retry_delay,
        retry_count=configuration.insight_service.retry_count,
        read_timeout=configuration.insight_service.read_timeout,
    )

    # configure blueprints
    question_repository = QuestionRepository(mysql_connection)
    question_service = app_question.Service(question_repository)
    question_bp = question.QuestionBlueprint(question_service=question_service)

    releases_repository = ReleaseRepository(mysql_connection)
    releases_service = app_releases.Service(releases_repository)

    analysis_repository = AnalysisRepository(mysql_connection)
    analysis_service = app_analysis.Service(analysis_repository, releases_repository)

    insight_domain_repository = InsightDomainRepository(mysql_connection)
    insight_domain_service = app_insight_domain.Service(insight_domain_repository)

    secrets_client: SecretClient = None
    try:
        secrets_client = SecretClient()
        gcp_credentials = secrets_client.get_secret("GOOGLE_CREDENTIALS")
        mastercard_user = secrets_client.get_secret("MASTERCARD_USER")
        mastercard_pwd = secrets_client.get_secret("MASTERCARD_PASSWORD")
        visa_user = secrets_client.get_secret("VISA_USER")
        visa_pwd = secrets_client.get_secret("VISA_PASSWORD")
    except Exception as secret_error:
        logger.error("Error getting secret", extra={
            "tags": {"error": secret_error}})
        raise

    drive_client = _create_drive_client(gcp_credentials)

    mandate_service = mandate.Service(
        analysis_service,
        insight_domain_repository,
        question_repository,
        drive_client,
        configuration.llm,
        configuration.insight_service,
        configuration.mandate_folder.analyse,
        release_service=releases_service,
    )

    releases_bp = release.ReleaseBlueprint(
        releases_service, mandate_service, configuration.worker
    )

    insight_dom_bp = insight_domain.InsightDomainBlueprint(insight_domain_service)
    analysis_bp = analysis.AnalysisBlueprint(analysis_service)
    chat_bp = chat.ChatBlueprint(ai_assistant, configuration.llm)

    credentials = {
        "mastercard": {
            "user": mastercard_user,
            "password": mastercard_pwd,
        },
        "visa": {
            "user": visa_user,
            "password": visa_pwd,
        }
    }
    task_bp = task.TaskBlueprint(
        configuration.worker,
        mandate_service,
        drive_client,
        credentials,
        configuration.mandate_folder,
    )

    # Initialize conversation and mandate components
    genai_client = GenAIClient(configuration.llm.__dict__)
    mandate_repository = MandateRepository(mysql_connection)
    conversation_repository = ConversationRepository(mysql_connection)

    conversation_service = app_conversation.Service(
        conversation_repository=conversation_repository,
        mandate_repository=mandate_repository,
        genai_client=genai_client
    )
    
    mandate_service.conversation_service = conversation_service
    mandate_service.mandate_repository = mandate_repository
    conversation_bp = ConversationBlueprint(conversation_service)
    
    # Register blueprints
    app.register_blueprint(ping)
    app.register_blueprint(releases_bp.blueprint, url_prefix="/mandates/releases")
    app.register_blueprint(insight_dom_bp.blueprint, url_prefix="/mandates/releases")
    app.register_blueprint(analysis_bp.blueprint, url_prefix="/mandates/releases")
    app.register_blueprint(question_bp.blueprint, url_prefix="/mandates/questions")
    app.register_blueprint(chat_bp.blueprint, url_prefix="/mandates/conversations")
    app.register_blueprint(conversation_bp.blueprint, url_prefix="/mandates")
    app.register_blueprint(task_bp.blueprint)

    return app

# type: ignore[no-untyped-def]
# pylint: disable=C0103, W0622, W0703
"""This module defines the chat blueprint"""

import flask

from app.infra.assistants import AIAssistant
from app.config import config


class ChatBlueprint:
    """Blueprint for chat handlers"""

    def __init__(self, ai_assistant: AIAssistant, llm_config: config.LLM):
        self._ai_assistant = ai_assistant
        self._llm_config = llm_config
        # Create Blueprint
        self.blueprint = flask.Blueprint("chat", __name__)
        # Call method to register routes
        self.register_routes()

    def register_routes(self):
        """Registers all routes"""

        @self.blueprint.route("/<conversation_id>/chat", methods=["POST"])
        def chat(conversation_id: str):
            """Send a message through a chat"""
            message = flask.request.json["message"]
            try:
                response = self._ai_assistant.chat(conversation_id, question=message)
                return {"message": response}, 200
            except Exception as generic_error:
                flask.current_app.logger.error(
                    "could not chat to file",
                    extra={
                        "tags": {
                            "message": message,
                            "conversation_id": conversation_id,
                            "error": generic_error}
                    },
                    exc_info=True,
                )
                return "", 500

        @self.blueprint.route("/", methods=["POST"])
        def create_conversation():
            """Creates a new chat"""
            request_body = flask.request.json
            domain_name = request_body["domain_name"]
            try:
                conversation_id = self._ai_assistant.create_conversation(
                    domain_name=domain_name, use_history=True, prompt=None, llm=self._llm_config
                )
                return {"conversation_id": conversation_id}, 201
            except Exception as generic_error:
                flask.current_app.logger.error(
                    "could not chat to file",
                    extra={
                        "tags": {"data": request_body, "error": generic_error}
                    },
                    exc_info=True,
                )
                return "", 500

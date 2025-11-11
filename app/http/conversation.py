# type: ignore[no-untyped-def]
# pylint: disable=W0703, W0622, C0103
"""HTTP endpoints for conversation API"""

import flask
from flask import Blueprint, request, jsonify
from http import HTTPStatus
from melitk import logging
from app.application.conversation import Service
from app.storage import repository

logger = logging.getLogger(__name__)

class ConversationBlueprint:
    """Blueprint for conversation API endpoints"""
    
    def __init__(self, conversation_service: Service):
        self.conversation_service = conversation_service
        self.blueprint = Blueprint("conversations", __name__)
        self.register_routes()
        
    def register_routes(self):
        """Register API routes for conversations"""
        
        @self.blueprint.route("/<mandate_id>/conversations", methods=["GET"])
        def list_conversations(mandate_id):
            """List all conversations for a mandate"""
            user_id = request.headers.get('X-User-ID')
            if not user_id:
                return {
                    "error": "User authentication required. Please provide X-User-ID header."
                }, 401
            
            try:
                result = self.conversation_service.get_conversations(mandate_id, user_id)
            except repository.RepositoryError:
                return "", 500

            return result, 200
                
        @self.blueprint.route("/<mandate_id>/conversations/last", methods=["GET"])
        def get_last_conversation(mandate_id):
            """Get the last conversation for a mandate and user"""
            user_id = request.headers.get('X-User-ID')
            if not user_id:
                return {
                    "error": "User authentication required. Please provide X-User-ID header."
                }, 401
                
            try:
                last_conversation = self.conversation_service.get_last_conversation(
                    mandate_id, user_id
                )
                
                if last_conversation is None:
                    return {"error": "No conversations found"}, 404
                    
                return last_conversation, 200
            except repository.RepositoryError:
                return {"error": "Database error"}, 500
        
        @self.blueprint.route("/<mandate_id>/conversations", methods=["POST"])
        def create_conversation(mandate_id):
            """Create a new conversation for a mandate"""
            user_id = request.headers.get('X-User-ID')
            if not user_id:
                return {
                    "error": "User authentication required. Please provide X-User-ID header."
                }, 401
            
            try:
                conversation_id = self.conversation_service.create_conversation(
                    mandate_id, 
                    user_id
                )
            except repository.NotFoundError:
                return {"error": "Mandate not found"}, 404
            except repository.RepositoryError:
                return {"error": "Failed to create conversation"}, 500
            except ValueError:
                return {"error": "Invalid input"}, 500
            
            return {"id": conversation_id}, 201
        
        @self.blueprint.route("/conversations/<conversation_id>", methods=["GET"])
        def get_conversation(conversation_id):
            """Get a conversation by ID"""
            user_id = request.headers.get('X-User-ID')
            if not user_id:
                return {"error": "User authentication required. Please provide X-User-ID header."}, 401
                
            try:
                result = self.conversation_service.get_conversation(conversation_id)
            except repository.NotFoundError:
                return {"error": "Conversation not found"}, 404
            except repository.RepositoryError:
                return {"error": "Database error"}, 500
            
            return result, 200
        
        @self.blueprint.route("/conversations/<conversation_id>/messages", methods=["POST"])
        def send_message(conversation_id):
            """Send a message in a conversation"""
            user_id = request.headers.get('X-User-ID')
            if not user_id:
                return {"error": "User authentication required. Please provide X-User-ID header."}, 401
                
            data = flask.request.json
            
            if not data or "message" not in data:
                return {"error": "Message is required"}, 400

            try:
                response = self.conversation_service.send_message(
                    conversation_id, 
                    data["message"]
                )
            except repository.NotFoundError:
                return {"error": "Conversation not found"}, 404
            except repository.RepositoryError:
                return {"error": "Database error"}, 500
            except ValueError as e:
                return {"error": str(e)}, 500

            return response, 200

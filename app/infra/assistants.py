# type: ignore[no-untyped-def]
# pylint: disable=E1136
"""AI Assistant fury"""

from dataclasses import dataclass
from melitk import restclient
from melitk import logging
import flask

logger = logging.getLogger(__name__)


@dataclass
class DomainExtraData:
    """Extra data information for domain source. It contains file information uploaded to assistant domain"""

    document_id: str
    document_name: str

    @staticmethod
    def from_dict(obj: dict) -> "DomainExtraData":
        """Converts a dict to a DomainExtraData class"""

        _document_id = str(obj.get("doc_id"))
        _document_name = str(obj.get("doc_name"))

        return DomainExtraData(_document_id, _document_name)


@dataclass
class DomainSource:
    """Source information for domains"""

    extra_data: list[DomainExtraData]

    @staticmethod
    def from_dict(obj: dict) -> "DomainSource":
        """Converts a dict to a DomainSource class"""

        _extra_data = obj.get("extra_data")

        if not _extra_data:
            return DomainSource([])

        all_extra_data = []
        for extra_data in _extra_data:
            all_extra_data.append(DomainExtraData.from_dict(extra_data))

        return DomainSource(all_extra_data)


@dataclass
class Domain:
    """Contains domain information"""

    sources: list[DomainSource]

    @staticmethod
    def from_dict(obj: dict) -> "Domain":
        """Converts a dict to a Domain class"""
        _sources = obj.get("sources")
        if not _sources:
            return Domain([])

        all_sources = []
        for source in _sources:
            all_sources.append(DomainSource.from_dict(source))

        return Domain(all_sources)


class AIAssistantError(Exception):
    """Error thrown when an error with the AI Assistant exists."""


class AIAssistant:
    """Class to interact with fury AI Assistant"""

    def __init__(  # pylint: disable=R0913
        self,
        base_url: str,
        user_name: str,
        api_client: str,
        retry_delay: int,
        retry_count: int,
        read_timeout: int,
    ) -> None:
        self.base_url = base_url
        self._http_headers = {
            "x-api-client-application": api_client,
            "x-api-user": user_name,
            "Content-Type": "application/json",
        }
        self.rest_client = restclient.new_restclient(
            config={
                "RETRY_STRATEGY": restclient.SimpleRetryStrategy(
                    delay=retry_delay, retry_count=retry_count
                ),
                "RETRY_POLICY": restclient.ServerErrorPolicy(None),
                "READ_TIMEOUT": read_timeout,
            }
        )

    def chat(
        self,
        conversation_id: str,
        question: str,
        prompt=None,
        return_source_documents=False,
        req_context: flask.ctx.RequestContext = None,
    ) -> str:
        """Initiates a chat with the AI Assistant"""
        payload = {
            "question": question,
            "prompt_template": prompt,
            "return_source_documents": return_source_documents,
        }

        chat_url = f"{self.base_url}/conversations/{conversation_id}/questions"
        response = None
        try:
            if req_context:
                with req_context:
                    if flask.has_request_context():
                        logger.info("Request context exists")
                        response = self.rest_client.post(
                            chat_url, json=payload, headers=self._http_headers
                        )
                    else:
                        logger.info("Request context does not exist", extra={"tags": {"method": "chat"}})
            else:
                response = self.rest_client.post(
                    chat_url, json=payload, headers=self._http_headers
                )
        except Exception as e:
            logger.error(f"Error chatting: {e}", extra={"tags": {"method": "chat"}})
            raise

        logger.info(response.text, extra={"tags": {"method": "chat"}})
        json_response = response.json()
        if response.status_code == 404:
            detail = json_response["detail"]
            raise AIAssistantError(detail)

        if response.status_code != 200:
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

        return str(json_response["answer"])

    def create_conversation(
        self, domain_name: str, use_history: bool, prompt: str, llm: dict,
        req_context: flask.ctx.RequestContext = None
    ) -> str:
        """Creates a conversation chat with the AI Assistant"""
        payload = {
            "domain": domain_name,
            "prompt_template": prompt,
            "use_history": use_history,
            "llm": llm,
        }

        chat_url = f"{self.base_url}/conversations"
        response = None

        try:
            if req_context:
                with req_context:
                    if flask.has_request_context():
                        logger.info("Request context exists")
                        response = self.rest_client.post(
                            chat_url, json=payload, headers=self._http_headers
                        )
                    else:
                        logger.info("Request context does not exist", extra={"tags": {"method": "create_conversation"}})
            else:
                response = self.rest_client.post(
                    chat_url, json=payload, headers=self._http_headers
                )
        except Exception as e:
            logger.error(f"Error creating conversation: {e}", extra={"tags": {"method": "create_conversation"}})
            raise

        logger.info(response.text, extra={"tags": {"method": "create_conversation"}})
        json_response = response.json()
        if response.status_code == 404:
            detail = json_response["detail"]
            raise AIAssistantError(detail)

        if response.status_code != 201:
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

        return json_response["id"]

    def create_domain(self, domain_name: str) -> None:
        """Creates an AI Assistant domain"""
        chat_url = f"{self.base_url}/domains/ephemeral"
        payload = {"domain": domain_name}

        response = self.rest_client.post(
            chat_url, json=payload, headers=self._http_headers
        )
        logger.info(response.text, extra={"tags": {"method": "create_domain"}})
        if response.status_code != 200:
            json_response = response.json()
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

    def get_domain_info(
        self,
        domain_name: str,
        req_context: flask.ctx.RequestContext = None
    ) -> Domain:
        """Obtains an AI Assistant domain information"""
        chat_url = f"{self.base_url}/domains/{domain_name}"
        response = None
        try:
            if req_context:
                with req_context:
                    if flask.has_request_context():
                        logger.info("Request context exists")
                        response = self.rest_client.get(chat_url, headers=self._http_headers)
                    else:
                        logger.info("Request context does not exist", extra={"tags": {"method": "get_domain_info"}})
            else:
                response = self.rest_client.get(chat_url, headers=self._http_headers)

        except Exception as e:
            logger.error(f"Error getting domain info: {e}", extra={"tags": {"method": "get_domain_info"}})
            raise

        logger.info(response.text, extra={"tags": {"method": "get_domain_info"}})
        json_response = response.json()
        if response.status_code != 200:
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

        return Domain.from_dict(json_response)

    def delete_messages(self, conversation_id) -> None:
        """Deletes messages from a conversation"""
        messages_url = f"{self.base_url}/conversations/{conversation_id}/messages"
        response = self.rest_client.delete(messages_url, headers=self._http_headers)
        if response.status_code != 204:
            json_response = response.json()
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

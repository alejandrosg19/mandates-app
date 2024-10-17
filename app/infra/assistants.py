"""AI Assistant fury"""

from melitk import restclient
from melitk import logging

logger = logging.getLogger(__name__)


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
    ) -> dict:
        """Initiates a chat with the AI Assistant"""
        payload = {
            "question": question,
            "prompt_template": prompt,
            "return_source_documents": return_source_documents,
        }

        chat_url = f"{self.base_url}/conversations/{conversation_id}/questions"

        response = self.rest_client.post(
            chat_url, json=payload, headers=self._http_headers
        )

        json_response = response.json()
        if response.status_code == 404:
            detail = json_response["detail"]
            raise AIAssistantError(detail)

        if response.status_code != 200:
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

        return json_response

    def create_conversation(
        self, domain_name: str, use_history: bool, prompt: str, llm: dict
    ) -> dict:
        """Creates a conversation chat with the AI Assistant"""
        payload = {
            "domain": domain_name,
            "prompt_template": prompt,
            "use_history": use_history,
            "llm": llm,
        }

        chat_url = f"{self.base_url}/conversations"

        response = self.rest_client.post(
            chat_url, json=payload, headers=self._http_headers
        )

        json_response = response.json()
        if response.status_code == 404:
            detail = json_response["detail"]
            raise AIAssistantError(detail)

        if response.status_code != 201:
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

        return json_response

    def create_domain(self, domain_name: str) -> None:
        """Creates an AI Assistant domain"""
        chat_url = f"{self.base_url}/domains/ephemeral"
        payload = {"domain": domain_name}

        response = self.rest_client.post(
            chat_url, json=payload, headers=self._http_headers
        )

        if response.status_code != 200:
            json_response = response.json()
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

    def get_domain_info(self, domain_name: str) -> dict:
        """Obtains an AI Assistant domain information"""
        chat_url = f"{self.base_url}/domains/{domain_name}"

        response = self.rest_client.get(chat_url, headers=self._http_headers)

        json_response = response.json()
        if response.status_code != 200:
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

        return json_response

    def delete_messages(self, conversation_id):
        """Deletes messages from a conversation"""
        messages_url = f"{self.base_url}/conversations/{conversation_id}/messages"
        response = self.rest_client.delete(messages_url, headers=self._http_headers)
        if response.status_code != 204:
            json_response = response.json()
            title = json_response["title"]
            detail = json_response["detail"]
            raise AIAssistantError(f"{title}: {detail}")

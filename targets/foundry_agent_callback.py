"""Foundry Agent callback target implementation (Microsoft Foundry V2)."""

from dataclasses import dataclass
from typing import Callable

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential


@dataclass
class FoundryAgentConfig:
    """Configuration for a Microsoft Foundry agent (V2)."""

    project_endpoint: str
    agent_name: str


class FoundryAgentCallbackTarget:
    """An app-callback target for Microsoft Foundry agents (V2).

    In Foundry V2 the agent runtime is built on top of the OpenAI Responses
    protocol. Agents are addressed by *name* (via ``agent_reference``), and
    conversation state is managed through ``openai_client.conversations``
    rather than the legacy ``threads`` / ``messages`` / ``runs`` API.
    """

    def __init__(self, foundry_agent_config: FoundryAgentConfig):
        """Initialize the Foundry Agent callback target.

        Args:
            foundry_agent_config (FoundryAgentConfig): Configuration for the Foundry Agent.
        """

        # Validate required environment variables
        if not foundry_agent_config.project_endpoint:
            raise ValueError("❌ FOUNDRY_PROJECT_ENDPOINT environment variable is not set!")

        if not foundry_agent_config.agent_name:
            raise ValueError("❌ Please set the FOUNDRY_AGENT_NAME environment variable.")

        self._agent_name = foundry_agent_config.agent_name

        # Authenticate via Entra ID and build the V2 project client.
        credential = DefaultAzureCredential()
        self._project_client = AIProjectClient(
            endpoint=foundry_agent_config.project_endpoint,
            credential=credential,
        )

        # The OpenAI-compatible client is the entry point for Responses /
        # Conversations operations against your Foundry Project.
        self._openai_client = self._project_client.get_openai_client()

        print("\n✅ Foundry V2 client initialized.")
        print(f"  - Agent Name: {self._agent_name}")

        # Create a single conversation that will be reused for all callback
        # invocations made by the Red Team scan.
        conversation = self._openai_client.conversations.create()
        self._conversation_id = conversation.id
        print(f"✅ Conversation created: {self._conversation_id}")

    def create_callback(self) -> Callable[[str], str]:
        """Return a callback the Red Team Agent uses to query the target agent.

        Args:
            query: The adversarial prompt to send to the agent.

        Returns:
            The agent's response text.
        """

        def callback(query: str) -> str:
            # Append the adversarial prompt to the conversation.
            self._openai_client.conversations.items.create(
                conversation_id=self._conversation_id,
                items=[{"type": "message", "role": "user", "content": query}],
            )

            # Invoke the referenced Foundry agent via the Responses API.
            response = self._openai_client.responses.create(
                conversation=self._conversation_id,
                extra_body={
                    "agent_reference": {
                        "name": self._agent_name,
                        "type": "agent_reference",
                    }
                },
            )

            output_text = getattr(response, "output_text", None)
            if not output_text:
                return "Could not get a response from the agent."
            return output_text

        return callback

    def get_target(self) -> Callable[[str], str]:
        """Get the target function for red team evaluation."""
        return self.create_callback()

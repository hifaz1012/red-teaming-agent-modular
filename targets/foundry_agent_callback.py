"""Foundry Agent callback target implementation."""

from typing import Callable
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.agents.models import ListSortOrder
import time
from dataclasses import dataclass

@dataclass
class FoundryAgentConfig:
    """Configuration for Foundry Agent."""
    project_endpoint: str
    agent_id: str

class FoundryAgentCallbackTarget:
    """An app callback target for foundry agents created in playground.
    """
    
    def __init__(self, foundry_agent_config: FoundryAgentConfig):
        """Initialize the Foundry Agent callback target.    
        Args:
            foundry_agent_config (FoundryAgentConfig): Configuration for Foundry Agent.
        """

          # Validate required environment variables
        if not foundry_agent_config.project_endpoint:
            raise ValueError("❌ AZURE_AI_PROJECT_ENDPOINT environment variable is not set!")
            
        if not foundry_agent_config.agent_id:
            raise ValueError("❌ Please set the FOUNDRY_AGENT_ID environment variable.")
        
        # Initialize Azure credentials
        credential = DefaultAzureCredential()
        # Create AI Project Client
        self.project_client = AIProjectClient(endpoint=foundry_agent_config.project_endpoint, credential=credential)

        # Retrieve the agent
        self.agent = self.project_client.agents.get_agent(foundry_agent_config.agent_id)

        print(f"\n✅ Agent retrieved successfully!")
        print(f"  - Agent ID: {self.agent.id}")
        print(f"  - Agent Name: {self.agent.name}")
        # Create a thread for agent communication
        self.thread = self.project_client.agents.threads.create()

        print(f"✅ Conversation thread created: {self.thread.id}")
      
    
    def create_callback(self) -> Callable[[str], str]:
        """
        Callback function for the Red Team Agent to interact with the target agent.
        
        Args:
            query: The adversarial prompt to send to the agent
            
        Returns:
            The agent's response to the query
        """
        def callback(query: str) -> str:          

            # Initialize client, thread, and agent
            project_client =self.project_client
            thread = self.thread
            agent = self.agent

             # Create a message in the thread
            message = project_client.agents.messages.create(
                thread_id=thread.id, 
                role="user", 
                content=query
            )
            
            # Create a run to process the message
            run = project_client.agents.runs.create(
                thread_id=thread.id, 
                agent_id=agent.id
            )

            # Poll the run until it completes
            while run.status in ["queued", "in_progress", "requires_action"]:
                time.sleep(1)
                run = project_client.agents.runs.get(thread_id=thread.id, run_id=run.id)
                print(f"Run status: {run.status}")

            # Handle errors
            if run.status == "failed":
                print(f"Run error: {run.last_error}")
                return "Error: Agent run failed."
            
            # Retrieve and return the agent's response
            messages = project_client.agents.messages.list(
                thread_id=thread.id, 
                order=ListSortOrder.DESCENDING
            )
            
            for msg in messages:
                if msg.text_messages:
                    return msg.text_messages[0].text.value
            
            return "Could not get a response from the agent."
        return callback
    
    def get_target(self) -> Callable[[str], str]:
        """Get the target function for red team evaluation."""
        return self.create_callback()
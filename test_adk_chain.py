import asyncio
from typing import AsyncGenerator
from google.adk.agents import BaseAgent, SequentialAgent, InvocationContext
from google.adk.events import Event
from google.adk.runners import InMemoryRunner
from google.genai import types

class EchoAgent(BaseAgent):
    def __init__(self, name: str):
        super().__init__(name=name)

    async def run_async(self, parent_context: InvocationContext) -> AsyncGenerator[Event, None]:
        input_content = parent_context.user_content
        text = "Unknown"
        if isinstance(input_content, types.Content):
            if input_content.parts:
                text = input_content.parts[0].text
        elif isinstance(input_content, str):
            text = input_content
        
        output_text = f"{text} -> processed by {self.name}"
        yield Event(content=output_text)

def main():
    agent1 = EchoAgent(name="Agent1")
    agent2 = EchoAgent(name="Agent2")
    seq_agent = SequentialAgent(name="SeqAgent", sub_agents=[agent1, agent2])
    
    runner = InMemoryRunner(agent=seq_agent)
    
    # Create session
    print("Creating session...")
    runner.session_service.create_session(session_id="session1", user_id="user1")
    
    print("Starting run...")
    msg = types.Content(role="user", parts=[types.Part(text="Start")])
    
    events = runner.run(user_id="user1", session_id="session1", new_message=msg)
    
    for event in events:
        print(f"Event: {event.content}")

if __name__ == "__main__":
    main()

from langchain.agents import create_agent
from dotenv import load_dotenv
import os

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"

openai_api_key=os.getenv("OPENAI_API_KEY"),
agent = create_agent(
    model="openai:gpt-5-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant",
    
)

# Run the agent
result  = agent.invoke(
    {"messages": [{"role": "user", "content": "What is the weather in San Francisco?"}]}
)

print(result[-1]["AIMessage"]["content"])
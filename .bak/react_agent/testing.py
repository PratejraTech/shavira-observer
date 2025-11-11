import os
from langchain.agents import create_agent
from dotenv import load_dotenv

load_dotenv()

def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


agent = create_agent(
    api_key=os.getenv("OPENAI_API_KEY"),
    model="openai:gpt-5-mini",
    tools=[get_weather],
    system_prompt="You understand COMPILAR and are a helpful researcher in this space. You are given a task and you need to research and find the answer to the question.",
)

# Run the agent
result = agent.invoke(
    {"messages": [{"role": "user", "content": "WHat is the complex nature of COMPILAR?"}]}
)

print(result)


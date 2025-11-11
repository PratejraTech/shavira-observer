from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langsrc import console
from llm import llm

from models import MetaAgentState

class ControllerDecision(BaseModel):
    """The routing decision made by the Meta-Controller."""
    next_agent: str = Field(description="The name of the specialist agent to call next. Must be one of ['Generalist', 'Researcher', 'Coder'].")
    reasoning: str = Field(description="A brief reason for choosing the next agent.")

def meta_controller_node(state: MetaAgentState):
    """The central controller that decides which specialist to call."""
    console.print("--- 🧠 Meta-Controller Analyzing Request ---")
    
    specialists = {
        "Generalist": "Handles casual conversation, greetings, and simple questions.",
        "Researcher": "Answers questions requiring up-to-date information from the web.",
        "Coder": "Writes Python code based on a user's specification."
    }
    specialist_descriptions = "\n".join([f"- {name}: {desc}" for name, desc in specialists.items()])
    
    prompt = ChatPromptTemplate.from_template(
        f"""You are the meta-controller for a multi-agent AI system. Your job is to route the user's request to the most appropriate specialist agent.
Here are the available specialists:
{specialist_descriptions}
Analyze the following user request and choose the best specialist.
User Request: "{{user_request}}"""
    )
    
    controller_llm = llm.with_structured_output(ControllerDecision)
    chain = prompt | controller_llm
    
    decision = chain.invoke({"user_request": state['user_request']})
    console.print(f"[yellow]Routing decision:[/yellow] Send to [bold]{decision.next_agent}[/bold]. [italic]Reason: {decision.reasoning}[/italic]")
    
    return {"next_agent_to_call": decision.next_agent}
    
class MetaAgentState(TypedDict):
    user_request: str
    next_agent_to_call: Optional[str]
    generation: str

# We can reuse the specialist nodes (generalist_node, research_agent_node, etc.)
workflow = StateGraph(MetaAgentState)
workflow.add_node("meta_controller", meta_controller_node)
workflow.add_node("Generalist", generalist_node)
workflow.add_node("Researcher", research_agent_node)
workflow.add_node("Coder", coder_node)
workflow.set_entry_point("meta_controller")

def route_to_specialist(state: MetaAgentState) -> str:
    """Reads the controller's decision and returns the name of the node to route to."""
    return state["next_agent_to_call"]
workflow.add_conditional_edges("meta_controller", route_to_specialist)

# After any specialist runs, the process ends
workflow.add_edge("Generalist", END)
workflow.add_edge("Researcher", END)
workflow.add_edge("Coder", END)
meta_agent = workflow.compile()

# Test 1: Should be routed to the Generalist
meta_agent.invoke({"user_request": "Hello, how are you today?"})

# Test 2: Should be routed to the Researcher
meta_agent.invoke({"user_request": "What were NVIDIA's latest financial results?"})
# Test 3: Should be routed to the Coder
meta_agent.invoke({"user_request": "Can you write me a python function to calculate the nth fibonacci number?"})
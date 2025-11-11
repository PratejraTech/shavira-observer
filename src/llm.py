import os
from langchain_nebius import ChatNebius
from tools import tools
from langchain_openai import ChatOpenAI
from langchain_core.runnables import Runnable

from typing import Any, Dict

# Set up all possible LLMs
openai_api_key = os.getenv("OPENAI_API_KEY")
llms = {}

if openai_api_key is not None:
    llms["gpt-5"] = ChatOpenAI(api_key=openai_api_key, model="gpt-5", temperature=0)
    llms["gpt-5-mini"] = ChatOpenAI(api_key=openai_api_key, model="gpt-5-mini", temperature=0)
    print("OpenAI API Key found: OpenAI models enabled")
else:
    print("No OpenAI API Key found: Only Nebius model enabled")

llms["nebius"] = ChatNebius(model="meta-llama/Meta-Llama-3.1-8B-Instruct", temperature=0)

# Simple function to determine complexity (can be expanded as needed)
def is_complex_query(query: str) -> bool:
    # Placeholder: consider complex if >60 words or contains some key terms
    complex_terms = {'research', 'meta-analysis', 'summarize', 'compare', 'implications', 'trend', 'scenario', 'forecast'}
    word_count = len(query.split())
    if word_count > 60 or any(term in query.lower() for term in complex_terms):
        return True
    return False

# Procedural programming handlers for simple queries
class ProceduralHandler:
    """Handles simple queries without LLM calls using procedural programming."""
    
    def __init__(self):
        self.responses = {
            "greeting": {
                "patterns": ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"],
                "response": "Hello! I'm an AI assistant specialized in investment analysis and multi-agent coordination. How can I help you today?"
            },
            "capabilities": {
                "patterns": ["what can you do", "capabilities", "help", "what are you", "who are you"],
                "response": """I'm a sophisticated multi-agent system with the following capabilities:

🔍 **Investment Analysis**: Multi-agent ensemble analysis with bullish, value, and quantitative perspectives
📊 **OSINT Intelligence**: Open source intelligence gathering and people profiling  
🌐 **Network Analysis**: Relationship mapping and network graph analysis
📋 **Report Generation**: Structured reports in HTML, Markdown, and other formats
🤖 **Agent Coordination**: Real-time monitoring and workflow orchestration
📈 **Streamlit Interface**: Interactive web dashboard for agent interactions

I can help with investment research, OSINT analysis, relationship mapping, and generate comprehensive reports."""
            },
            "status": {
                "patterns": ["status", "how are you", "system status", "health check"],
                "response": "✅ System Status: All systems operational\n- Multi-agent ensemble: Ready\n- OSINT tools: Available\n- Report generation: Active\n- Streamlit interface: Online"
            },
            "investment_help": {
                "patterns": ["investment help", "investment advice", "portfolio", "stocks", "bonds"],
                "response": """For investment analysis, I can provide:

📈 **Multi-Agent Investment Analysis**: 
- Bullish Growth Analyst: Focuses on growth potential and innovation
- Value & Risk Analyst: Emphasizes fundamentals and downside protection  
- Quantitative Analyst: Provides data-driven insights and technical indicators
- Chief Investment Officer: Synthesizes all perspectives into actionable recommendations

🔧 **Usage**: Run `python src/ensemble.py` for comprehensive investment analysis with structured reports."""
            },
            "osint_help": {
                "patterns": ["osint", "intelligence", "people search", "profiling", "reconnaissance"],
                "response": """For OSINT analysis, I can provide:

🔍 **Open Source Intelligence**:
- Social Media Reconnaissance
- Professional Intelligence  
- Digital Footprint Analysis
- The Harvester integration
- Relationship network mapping
- Formal report generation

🔧 **Usage**: Run `python src/app.py --demo osint` for OSINT analysis demo."""
            }
        }
    
    def can_handle(self, query: str) -> bool:
        """Check if this query can be handled procedurally."""
        query_lower = query.lower().strip()
        
        # Don't handle complex investment analysis queries procedurally
        complex_terms = {
            'analyze', 'analysis', 'evaluate', 'evaluation', 'research', 'invest', 
            'investment', 'portfolio', 'stock', 'market', 'financial', 'risk',
            'recommendation', 'advice', 'strategy', 'performance', 'trends'
        }
        
        # If query contains complex terms, don't handle procedurally
        if any(term in query_lower for term in complex_terms):
            return False
        
        # Check for simple patterns
        for category, data in self.responses.items():
            for pattern in data["patterns"]:
                if pattern in query_lower:
                    return True
        return False
    
    def handle(self, query: str) -> str:
        """Handle the query procedurally."""
        query_lower = query.lower().strip()
        
        for category, data in self.responses.items():
            for pattern in data["patterns"]:
                if pattern in query_lower:
                    return data["response"]
        
        # Fallback for unrecognized simple queries
        return f"I understand you're asking about: '{query}'\n\nFor complex analysis, I can help with investment research, OSINT analysis, or relationship mapping. Would you like me to elaborate on any of these capabilities?"

# LLM Router class
class LLMRouter:
    def __init__(self, llms: Dict[str, Any]):
        self.llms = llms

    def route(self, query: str):
        if "gpt-5" in self.llms and is_complex_query(query):
            print("Routing to GPT-5 for complex query")
            return self.llms["gpt-5"]
        if "gpt-5-mini" in self.llms:
            print("Routing to GPT-5-mini for standard query")
            return self.llms["gpt-5-mini"]
        print("Routing to Nebius Llama model as fallback")
        return self.llms["nebius"]

# Create an instance of the LLM router
llm_router = LLMRouter(llms)

# This object behaves like a ChatOpenAI/ChatNebius, but dynamically chooses an LLM per call
class RoutedLLM(Runnable):
    def __init__(self, router: LLMRouter):
        super().__init__()
        self.router = router
        self.tools = tools
        self.schema = None
        self.procedural_handler = ProceduralHandler()

    # received input is always a dict with at least a key 'query' (could be called from state or direct)
    def invoke(self, input: Any, config=None):
        # Handle different input types
        if isinstance(input, str):
            query = input
        elif hasattr(input, 'get'):  # Dictionary-like object
            query = input.get("query", "")
        elif hasattr(input, 'messages'):  # ChatPromptValue or similar
            # Extract text from messages
            messages = input.messages if hasattr(input, 'messages') else input
            if isinstance(messages, list) and len(messages) > 0:
                query = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
            else:
                query = str(input)
        else:
            query = str(input)
        
        # Check if this can be handled procedurally (no LLM call needed)
        if self.procedural_handler.can_handle(query):
            print(f"🔧 Procedural handling: {query[:50]}...")
            from langchain_core.messages import AIMessage
            response = self.procedural_handler.handle(query)
            return AIMessage(content=response)
        
        # Route to LLM for complex queries
        print(f"🤖 LLM routing: {query[:50]}...")
        model = self.router.route(query)
        if hasattr(model, "bind_tools") and self.tools:
            # Some chains bind tools before use, others as in final output
            model = model.bind_tools(self.tools)
        
        # Handle structured output if schema is set
        if self.schema is not None:
            model = model.with_structured_output(self.schema)
        
        # Support both dict and str invocation (depending on downstream usage)
        return model.invoke(input, config)

    # To support tool-binding compatible with langchain chains
    def bind_tools(self, tools):
        new = RoutedLLM(self.router)
        new.tools = tools
        return new
    
    # Support structured output
    def with_structured_output(self, schema):
        new = RoutedLLM(self.router)
        new.tools = self.tools
        new.schema = schema
        return new

# Exported LLM instance for the codebase
llm = RoutedLLM(llm_router)
llm_with_tools = llm  # tools are bound per call as above

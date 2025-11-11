from pydantic import BaseModel, Field
from langchain import ChatPromptTemplate
from llm import llm, llm_with_tools
from langsrc import console 
from typing import List, Dict, Any 



# Pydantic models for structured extraction
class Node(BaseModel):
    id: str = Field(description="Unique name or identifier for the entity.")
    type: str = Field(description="The type of the entity (e.g., Person, Company).")


class Relationship(BaseModel):
    source: Node
    target: Node
    type: str = Field(description="The type of relationship (e.g., WORKS_FOR, ACQUIRED).")

class KnowledgeGraph(BaseModel):
    relationships: List[Relationship]

def get_graph_maker_chain():
    """Creates the agent responsible for extracting knowledge."""
    extractor_llm = llm.with_structured_output(KnowledgeGraph)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert at extracting information. Extract all entities and relationships from the provided text. The relationship type should be a verb in all caps, like 'WORKS_FOR'."),
        ("human", "Extract a knowledge graph from the following text:\n\n{text}")
    ])
    return prompt | extractor_llm

graph_maker_agent = get_graph_maker_chain()

def query_graph(question: str) -> Dict[str, Any]:
    """The full Text-to-Cypher and synthesis pipeline."""
    console.print(f"\n[bold]Question:[/bold] {question}")
    
    # 1. Generate Cypher Query using the graph schema
    cypher_chain = llm # Simplified chain
    generated_cypher = cypher_chain.invoke(f"Convert this question to a Cypher query using this schema: {graph.schema}\nQuestion: {question}").content
    console.print(f"[cyan]Generated Cypher:\n{generated_cypher}[/cyan]")
    
    # 2. Execute Cypher Query
    context = graph.query(generated_cypher) # Assuming 'graph' is our Neo4j connection
    
    # 3. Synthesize Final Answer
    synthesis_chain = llm # Simplified chain
    answer = synthesis_chain.invoke(f"Answer this question: {question}\nUsing this data: {context}").content
    
    return {"answer": answer}

unstructured_documents = [
    "AlphaCorp announced its acquisition of startup BetaSolutions.",
    "Dr. Evelyn Reed is the Chief Science Officer at AlphaCorp.",
    "Innovate Inc.'s flagship product, NeuraGen, competes with AlphaCorp's QuantumLeap AI."
]

# Now, ask the multi-hop question
query_graph("Who works for the company that acquired BetaSolutions?")
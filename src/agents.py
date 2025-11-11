"""
Sophisticated Multi-Agent System Implementation

This module implements specialized agents with distinct roles and capabilities
for complex collaborative workflows.
"""

import uuid
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

from models import (
    MultiAgentState, AgentRole, Task, TaskStatus, 
    AgentMessage, DraftCode, Critique, RefinedCode
)
from llm import llm
from tools import tools
from langsrc import console


class AgentBase:
    """Base class for all specialized agents."""
    
    def __init__(self, role: AgentRole, system_prompt: str):
        self.role = role
        self.system_prompt = system_prompt
        self.llm = llm.bind_tools(tools)
        
    def create_message(self, content: str, recipient: Optional[AgentRole] = None, 
                      message_type: str = "coordination", task_id: Optional[str] = None) -> AgentMessage:
        """Create an inter-agent message."""
        return AgentMessage(
            sender=self.role,
            recipient=recipient,
            content=content,
            message_type=message_type,
            task_id=task_id
        )
    
    def log_activity(self, message: str, level: str = "info"):
        """Log agent activity with appropriate formatting."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        console.print(f"[{timestamp}] [{self.role.value.upper()}] {message}")


class ResearcherAgent(AgentBase):
    """Specialized agent for research and information gathering."""
    
    def __init__(self):
        super().__init__(
            role=AgentRole.RESEARCHER,
            system_prompt="""You are a Research Specialist Agent. Your role is to:
            - Gather comprehensive information on any topic
            - Use web search tools to find current, relevant data
            - Organize findings into structured knowledge
            - Identify key insights and trends
            - Provide citations and sources for all information
            
            Always prioritize accuracy, recency, and relevance in your research."""
        )
    
    def research_node(self, state: MultiAgentState) -> Dict[str, Any]:
        """Execute research tasks and update state."""
        self.log_activity("Starting research phase...")
        
        # Create research task
        task_id = str(uuid.uuid4())
        research_task = Task(
            id=task_id,
            title="Research Information",
            description=f"Research comprehensive information about: {state.user_request}",
            assigned_agent=self.role,
            status=TaskStatus.IN_PROGRESS
        )
        
        # Execute research using LLM with tools
        research_prompt = f"""
        {self.system_prompt}
        
        User Request: {state.user_request}
        
        Please conduct thorough research on this topic. Use web search tools to gather:
        1. Current information and latest developments
        2. Key facts and statistics
        3. Expert opinions and analysis
        4. Relevant examples and case studies
        
        Organize your findings in a structured format.
        """
        
        from langchain_core.messages import HumanMessage
        research_result = self.llm.invoke([HumanMessage(content=research_prompt)])
        
        # Update task status
        research_task.status = TaskStatus.COMPLETED
        research_task.result = {"research_content": research_result.content}
        research_task.completed_at = datetime.now()
        
        # Create coordination message
        message = self.create_message(
            content=f"Research completed for: {state.user_request}",
            message_type="result",
            task_id=task_id
        )
        
        return {
            "research_data": {"content": research_result.content, "sources": []},
            "tasks": [research_task],
            "agent_messages": [message],
            "active_agents": [self.role]
        }


class AnalystAgent(AgentBase):
    """Specialized agent for analysis and pattern recognition."""
    
    def __init__(self):
        super().__init__(
            role=AgentRole.ANALYST,
            system_prompt="""You are an Analysis Specialist Agent. Your role is to:
            - Analyze research data and identify patterns
            - Extract key insights and implications
            - Perform comparative analysis
            - Identify gaps and opportunities
            - Provide strategic recommendations
            
            Focus on depth of analysis and actionable insights."""
        )
    
    def analyze_node(self, state: MultiAgentState) -> Dict[str, Any]:
        """Execute analysis tasks and update state."""
        self.log_activity("Starting analysis phase...")
        
        # Create analysis task
        task_id = str(uuid.uuid4())
        analysis_task = Task(
            id=task_id,
            title="Analyze Research Data",
            description="Analyze research findings and extract key insights",
            assigned_agent=self.role,
            status=TaskStatus.IN_PROGRESS
        )
        
        # Prepare analysis prompt
        research_content = state.research_data.get("content", "")
        
        analysis_prompt = f"""
        {self.system_prompt}
        
        Research Data to Analyze:
        {research_content}
        
        Please perform a comprehensive analysis:
        1. Identify key themes and patterns
        2. Extract actionable insights
        3. Identify potential gaps or areas for further investigation
        4. Provide strategic recommendations
        5. Assess the quality and reliability of the information
        
        Structure your analysis clearly with specific findings.
        """
        
        from langchain_core.messages import HumanMessage
        analysis_result = self.llm.invoke([HumanMessage(content=analysis_prompt)])
        
        # Update task status
        analysis_task.status = TaskStatus.COMPLETED
        analysis_task.result = {"analysis_content": analysis_result.content}
        analysis_task.completed_at = datetime.now()
        
        # Create coordination message
        message = self.create_message(
            content="Analysis completed with key insights identified",
            message_type="result",
            task_id=task_id
        )
        
        return {
            "analysis_results": {"content": analysis_result.content, "insights": []},
            "tasks": [analysis_task],
            "agent_messages": [message],
            "active_agents": [self.role]
        }


class WriterAgent(AgentBase):
    """Specialized agent for content creation and writing."""
    
    def __init__(self):
        super().__init__(
            role=AgentRole.WRITER,
            system_prompt="""You are a Writing Specialist Agent. Your role is to:
            - Create high-quality written content
            - Structure information logically and clearly
            - Adapt writing style to the target audience
            - Ensure clarity, coherence, and engagement
            - Incorporate research and analysis findings
            
            Focus on creating compelling, well-structured content."""
        )
    
    def write_node(self, state: MultiAgentState) -> Dict[str, Any]:
        """Execute writing tasks and update state."""
        self.log_activity("Starting writing phase...")
        
        # Create writing task
        task_id = str(uuid.uuid4())
        writing_task = Task(
            id=task_id,
            title="Create Written Content",
            description="Create comprehensive written content based on research and analysis",
            assigned_agent=self.role,
            status=TaskStatus.IN_PROGRESS
        )
        
        # Prepare writing prompt
        research_content = state.research_data.get("content", "")
        analysis_content = state.analysis_results.get("content", "")
        
        writing_prompt = f"""
        {self.system_prompt}
        
        Original Request: {state.user_request}
        
        Research Findings:
        {research_content}
        
        Analysis Results:
        {analysis_content}
        
        Please create comprehensive written content that:
        1. Addresses the original request completely
        2. Incorporates all relevant research findings
        3. Presents analysis insights clearly
        4. Is well-structured and engaging
        5. Provides actionable value to the reader
        
        Structure the content with clear sections and logical flow.
        """
        
        from langchain_core.messages import HumanMessage
        writing_result = self.llm.invoke([HumanMessage(content=writing_prompt)])
        
        # Update task status
        writing_task.status = TaskStatus.COMPLETED
        writing_task.result = {"draft_content": writing_result.content}
        writing_task.completed_at = datetime.now()
        
        # Create coordination message
        message = self.create_message(
            content="Draft content created and ready for review",
            message_type="result",
            task_id=task_id
        )
        
        return {
            "draft_content": {"content": writing_result.content, "structure": {}},
            "tasks": [writing_task],
            "agent_messages": [message],
            "active_agents": [self.role]
        }


class CriticAgent(AgentBase):
    """Specialized agent for quality assurance and critique."""
    
    def __init__(self):
        super().__init__(
            role=AgentRole.CRITIC,
            system_prompt="""You are a Quality Assurance Specialist Agent. Your role is to:
            - Review content for accuracy and completeness
            - Identify potential improvements and optimizations
            - Check for logical consistency and flow
            - Assess clarity and readability
            - Provide constructive feedback for enhancement
            
            Focus on maintaining high standards and continuous improvement."""
        )
    
    def critique_node(self, state: MultiAgentState) -> Dict[str, Any]:
        """Execute critique tasks and update state."""
        self.log_activity("Starting critique phase...")
        
        # Create critique task
        task_id = str(uuid.uuid4())
        critique_task = Task(
            id=task_id,
            title="Review and Critique Content",
            description="Review content quality and provide improvement suggestions",
            assigned_agent=self.role,
            status=TaskStatus.IN_PROGRESS
        )
        
        # Prepare critique prompt
        draft_content = state.draft_content.get("content", "")
        
        critique_prompt = f"""
        {self.system_prompt}
        
        Content to Review:
        {draft_content}
        
        Please perform a comprehensive critique:
        1. Assess accuracy and factual correctness
        2. Evaluate structure and organization
        3. Check clarity and readability
        4. Identify areas for improvement
        5. Suggest specific enhancements
        6. Rate overall quality (1-10 scale)
        
        Provide specific, actionable feedback for improvement.
        """
        
        from langchain_core.messages import HumanMessage
        critique_result = self.llm.invoke([HumanMessage(content=critique_prompt)])
        
        # Update task status
        critique_task.status = TaskStatus.COMPLETED
        critique_task.result = {"critique_content": critique_result.content}
        critique_task.completed_at = datetime.now()
        
        # Create coordination message
        message = self.create_message(
            content="Critique completed with improvement suggestions",
            message_type="result",
            task_id=task_id
        )
        
        return {
            "critique_feedback": {"content": critique_result.content, "suggestions": []},
            "tasks": [critique_task],
            "agent_messages": [message],
            "active_agents": [self.role]
        }


class CoordinatorAgent(AgentBase):
    """Specialized agent for workflow coordination and management."""
    
    def __init__(self):
        super().__init__(
            role=AgentRole.COORDINATOR,
            system_prompt="""You are a Workflow Coordinator Agent. Your role is to:
            - Orchestrate multi-agent workflows
            - Manage task dependencies and sequencing
            - Monitor progress and resolve bottlenecks
            - Coordinate agent communications
            - Ensure workflow completion and quality
            
            Focus on efficient coordination and successful outcomes."""
        )
    
    def coordinate_node(self, state: MultiAgentState) -> Dict[str, Any]:
        """Execute coordination tasks and update state."""
        self.log_activity("Starting coordination phase...")
        
        # Analyze current state and determine next steps
        completed_tasks = [t for t in state.tasks if t.status == TaskStatus.COMPLETED]
        pending_tasks = [t for t in state.tasks if t.status == TaskStatus.PENDING]
        
        # Create coordination task
        task_id = str(uuid.uuid4())
        coordination_task = Task(
            id=task_id,
            title="Coordinate Workflow",
            description="Analyze workflow progress and coordinate next steps",
            assigned_agent=self.role,
            status=TaskStatus.IN_PROGRESS
        )
        
        # Determine workflow phase
        if not state.research_data:
            next_phase = "research"
        elif not state.analysis_results:
            next_phase = "analysis"
        elif not state.draft_content:
            next_phase = "writing"
        elif not state.critique_feedback:
            next_phase = "critique"
        else:
            next_phase = "finalization"
        
        # Update task status
        coordination_task.status = TaskStatus.COMPLETED
        coordination_task.result = {"next_phase": next_phase, "workflow_status": "active"}
        coordination_task.completed_at = datetime.now()
        
        # Create coordination message
        message = self.create_message(
            content=f"Workflow coordination: Next phase is {next_phase}",
            message_type="coordination",
            task_id=task_id
        )
        
        return {
            "current_phase": next_phase,
            "tasks": [coordination_task],
            "agent_messages": [message],
            "active_agents": [self.role]
        }


# Initialize agent instances
researcher = ResearcherAgent()
analyst = AnalystAgent()
writer = WriterAgent()
critic = CriticAgent()
coordinator = CoordinatorAgent()

"""Long-term memory system for PILAR agent conversations."""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class ConversationEntry:
    timestamp: str
    user_input: str
    agent_response: str
    metrics: Dict[str, float]
    weights: Dict[str, float]
    
    
class LongTermMemory:
    """Persistent memory for conversation history and insights."""
    
    def __init__(self, memory_file: str = "agent_memory.json"):
        self.memory_file = memory_file
        self.conversations: List[ConversationEntry] = []
        self.insights_summary = {}
        self.load_memory()
    
    def load_memory(self):
        """Load existing memory from file."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    data = json.load(f)
                    self.conversations = [ConversationEntry(**entry) for entry in data.get('conversations', [])]
                    self.insights_summary = data.get('insights_summary', {})
            except Exception:
                pass
    
    def save_memory(self):
        """Save memory to file."""
        data = {
            'conversations': [asdict(conv) for conv in self.conversations],
            'insights_summary': self.insights_summary
        }
        with open(self.memory_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def add_conversation(self, user_input: str, agent_response: str, 
                        metrics: Dict[str, float], weights: Dict[str, float]):
        """Add new conversation entry."""
        entry = ConversationEntry(
            timestamp=datetime.now().isoformat(),
            user_input=user_input,
            agent_response=agent_response,
            metrics=metrics,
            weights=weights
        )
        self.conversations.append(entry)
        self._update_insights_summary(entry)
        self.save_memory()
    
    def _update_insights_summary(self, entry: ConversationEntry):
        """Update running insights summary."""
        for metric, value in entry.metrics.items():
            if metric not in self.insights_summary:
                self.insights_summary[metric] = {'avg': 0, 'trend': [], 'count': 0}
            
            summary = self.insights_summary[metric]
            summary['trend'].append(value)
            summary['trend'] = summary['trend'][-10:]  # Keep last 10
            summary['count'] += 1
            summary['avg'] = sum(summary['trend']) / len(summary['trend'])
    
    def get_context_summary(self, max_entries: int = 5) -> str:
        """Generate context summary from recent conversations."""
        if not self.conversations:
            return ""
        
        recent = self.conversations[-max_entries:]
        context_parts = []
        
        # Add trend analysis
        trends = []
        for metric, data in self.insights_summary.items():
            if len(data['trend']) >= 2:
                recent_avg = sum(data['trend'][-3:]) / len(data['trend'][-3:])
                if recent_avg > data['avg'] + 0.05:
                    trends.append(f"{metric} improving")
                elif recent_avg < data['avg'] - 0.05:
                    trends.append(f"{metric} declining")
        
        if trends:
            context_parts.append(f"Recent trends: {', '.join(trends)}")
        
        # Add recent conversation themes
        for conv in recent[-3:]:
            context_parts.append(f"Previous: {conv.user_input[:50]}...")
        
        return " | ".join(context_parts)
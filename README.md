# 🤖 Sophisticated Multi-Agent System with LangGraph

A comprehensive multi-agent system built with LangGraph that demonstrates advanced AI agent coordination, intelligent workflows, and sophisticated orchestration capabilities.

## 🚀 Features

### Advanced Multi-Agent Architecture
- **Specialized Agents**: Researcher, Analyst, Writer, Critic, and Coordinator agents with distinct roles
- **Intelligent Coordination**: Dynamic routing and conditional logic for agent interactions
- **Parallel Processing**: Support for concurrent agent execution and parallel workflows
- **Adaptive Workflows**: Intelligent workflow adaptation based on requirements and performance

### Sophisticated State Management
- **Comprehensive State Models**: Rich state management with memory and context sharing
- **Inter-Agent Communication**: Structured messaging system for agent coordination
- **Task Management**: Advanced task tracking with dependencies and priorities
- **Performance Metrics**: Real-time monitoring and analytics

### Advanced Orchestration
- **Workflow Orchestrator**: Intelligent coordination of multi-agent workflows
- **Dynamic Routing**: Conditional logic for optimal agent selection and sequencing
- **Error Handling**: Robust error handling and recovery mechanisms
- **Optimization**: Performance optimization and efficiency scoring

### Monitoring & Observability
- **Real-time Monitoring**: Comprehensive performance tracking and analytics
- **Agent Performance**: Individual agent performance metrics and optimization
- **Workflow Analytics**: Detailed workflow execution analysis
- **Export Capabilities**: Data export for further analysis and reporting

## 🏗️ Architecture

### Core Components

```
src/
├── models.py              # Advanced data models and schemas
├── agents.py              # Specialized agent implementations
├── multi_agent_graph.py   # Multi-agent graph orchestration
├── orchestrator.py        # Workflow orchestration and coordination
├── monitoring.py          # Monitoring and observability system
├── demo_app.py           # Interactive demo application
├── app.py                # Main application entry point
├── tools.py              # External tools and integrations
├── llm.py                # LLM configuration and setup
└── langsrc.py            # Shared utilities and configuration
```

### Agent Specializations

1. **Researcher Agent**: Information gathering and research
2. **Analyst Agent**: Data analysis and pattern recognition
3. **Writer Agent**: Content creation and writing
4. **Critic Agent**: Quality assurance and critique
5. **Coordinator Agent**: Workflow coordination and management

### Workflow Types

- **Sequential**: Linear workflow execution
- **Parallel**: Concurrent agent processing
- **Adaptive**: Intelligent workflow adaptation
- **Collaborative**: Multi-agent collaboration

## 🛠️ Installation

### Prerequisites
- Python 3.11+
- Required API keys (see Configuration section)

### Setup
```bash
# Clone the repository
git clone <repository-url>
cd agent-rag

# Install dependencies
pip install -e .

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Configuration

Create a `.env` file with the following variables:
```env
# LLM Provider
NEBIUS_API_KEY=your_nebius_api_key

# LangChain
LANGCHAIN_API_KEY=your_langchain_api_key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=Multi-Agent-System

# Search
TAVILY_API_KEY=your_tavily_api_key
```

## 🚀 Usage

### Command Line Interface

```bash
# Run simple demo
python main.py demo

# Run interactive demo
python main.py interactive

# Run performance tests
python main.py performance

# Show help
python main.py help
```

### Interactive Demo

The interactive demo provides a comprehensive showcase of all capabilities:

```bash
python main.py interactive
```

Features:
- Single scenario execution
- Batch workflow processing
- Custom workflow creation
- System analytics
- Performance comparison
- Real-time dashboard
- Data export
- Optimization recommendations

### Programmatic Usage

```python
from src.orchestrator import WorkflowOrchestrator
from src.models import WorkflowConfig, WorkflowType, WorkflowPriority

# Create orchestrator
orchestrator = WorkflowOrchestrator()

# Configure workflow
config = WorkflowConfig(
    workflow_type=WorkflowType.ADAPTIVE,
    priority=WorkflowPriority.HIGH,
    enable_monitoring=True,
    enable_optimization=True
)

# Create and execute workflow
workflow_id = orchestrator.create_workflow(
    "Research the latest AI developments",
    config
)

result = orchestrator.execute_workflow(workflow_id, stream=True)
```

## 📊 Monitoring & Analytics

### Real-time Dashboard
```python
from src.monitoring import RealTimeDashboard, agent_monitor

dashboard = RealTimeDashboard(agent_monitor)
dashboard.start()  # Start real-time monitoring
```

### Performance Metrics
- Workflow duration and efficiency
- Agent performance statistics
- Task completion rates
- System resource utilization
- Cost and token tracking

### Export Capabilities
```python
# Export workflow data
orchestrator.export_workflow_data("workflow_data.json")

# Export monitoring metrics
agent_monitor.export_metrics("metrics.json")
```

## 🧪 Testing

### Run Tests
```bash
# Unit tests
pytest tests/unit_tests/

# Integration tests
pytest tests/integration_tests/

# All tests with coverage
pytest --cov=src --cov-report=html
```

### Test Categories
- **Unit Tests**: Individual component testing
- **Integration Tests**: Multi-agent workflow testing
- **Performance Tests**: Workflow performance benchmarking
- **End-to-End Tests**: Complete workflow validation

## 🔧 Development

### Code Quality
```bash
# Format code
black src/

# Lint code
ruff check src/

# Type checking
mypy src/
```

### Pre-commit Hooks
```bash
# Install pre-commit hooks
pre-commit install

# Run all hooks
pre-commit run --all-files
```

## 📈 Performance Optimization

### Workflow Optimization
- Automatic performance analysis
- Optimization recommendations
- Efficiency scoring
- Resource utilization tracking

### Agent Optimization
- Individual agent performance metrics
- Task-specific optimization
- Load balancing and scaling
- Cost optimization

## 🔒 Security & Best Practices

### Security Considerations
- API key management
- Secure environment variable handling
- Input validation and sanitization
- Error handling and logging

### Best Practices
- Comprehensive error handling
- Structured logging
- Performance monitoring
- Code documentation
- Type safety

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run quality checks
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- LangGraph team for the excellent framework
- LangChain community for tools and integrations
- Rich library for beautiful terminal interfaces
- Pydantic for robust data validation

## 📞 Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Check the documentation
- Review the examples in `demo_app.py`

---

**Built with ❤️ using LangGraph, LangChain, and Python**

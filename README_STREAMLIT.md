# Streamlit Agent Network Monitor

A real-time dashboard for monitoring and controlling the multi-agent intelligence system.

## Features

### 🤖 Agent Network Monitoring
- **Real-time Agent Tracking**: Monitor agent interactions and workflow execution
- **Network Topology Visualization**: Interactive graph showing agent relationships
- **Performance Metrics**: Track success rates, execution times, and agent usage
- **Workflow History**: Complete audit trail of all agent workflows

### 📊 Dashboard Components

1. **System Overview**
   - Total workflows executed
   - Success/failure rates
   - Recent activity feed
   - Quick system health indicators

2. **Agent Network Graph**
   - Interactive network visualization
   - Shows agent coordination patterns
   - Real-time topology updates

3. **Performance Metrics**
   - Real-time performance indicators
   - Agent usage statistics
   - Execution time tracking
   - Success rate monitoring

4. **Agent Interactions**
   - Timeline of agent activities
   - Detailed interaction logs
   - Agent communication patterns

5. **Workflow History**
   - Complete workflow execution records
   - Status tracking and analysis
   - Performance trend visualization

### 🎛️ Control Panel

- **Demo Selection**: Choose from multiple agent demos:
  - Simple Multi-Agent Demo
  - OSINT Intelligence Demo
  - Network Analysis Demo
  - Advanced OSINT Demo
  - Formal Report Generation Demo

- **User Input**: Provide custom requests to the agent system
- **Real-time Execution**: Watch agents work with progress tracking
- **Data Management**: Clear data and reset system state

## Installation

1. Install dependencies:
```bash
uv add streamlit plotly networkx pandas
```

2. Run the Streamlit app:
```bash
streamlit run streamlit_app.py
```

3. Open your browser to `http://localhost:8501`

## Usage

### Running Agent Demos

1. **Select Demo Type**: Choose from the dropdown in the sidebar
2. **Enter Request**: Optionally provide a custom user request
3. **Run Demo**: Click the "🚀 Run Demo" button
4. **Monitor Progress**: Watch real-time progress and agent interactions
5. **View Results**: Check the dashboard tabs for detailed analysis

### Monitoring Agent Interactions

The dashboard provides several views:

- **Dashboard Tab**: System overview and recent activity
- **Agent Network Tab**: Visual network topology
- **Metrics Tab**: Performance statistics and agent usage
- **Interactions Tab**: Detailed agent interaction logs
- **Workflows Tab**: Complete workflow execution history

### Key Features

- **Real-time Updates**: Live monitoring of agent activities
- **Interactive Visualizations**: Click and explore agent networks
- **Performance Tracking**: Monitor system health and efficiency
- **Audit Trail**: Complete history of all agent operations
- **Auto-refresh**: Optional automatic dashboard updates

## Architecture

The Streamlit app integrates with the existing agent system:

- **Agent System**: Multi-agent workflows with specialized agents
- **OSINT Tools**: Intelligence gathering and analysis
- **Workflow Orchestrator**: Central coordination and management
- **Real-time Tracking**: Live monitoring of agent interactions

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
2. **Agent Failures**: Check the Interactions tab for error details
3. **Performance Issues**: Monitor the Metrics tab for bottlenecks
4. **Data Persistence**: Use the Clear Data button to reset state

### Debug Mode

Enable debug mode by setting environment variable:
```bash
export STREAMLIT_DEBUG=true
streamlit run streamlit_app.py
```

## Development

### Adding New Demos

1. Add new demo function to `app.py`
2. Update the demo selection in `streamlit_app.py`
3. Add tracking logic in `run_agent_demo_with_tracking()`

### Customizing Visualizations

1. Modify the Plotly charts in the respective display functions
2. Update the NetworkX graph structure for agent topology
3. Customize the metrics and performance indicators

### Extending Agent Tracking

1. Add new interaction types in `AgentInteractionTracker`
2. Update the tracking logic in demo functions
3. Extend the visualization components as needed

## Security Notes

- The app runs locally and doesn't expose data externally
- All agent interactions are logged locally
- OSINT data is processed securely within the system
- No external API calls are made without explicit user action

## Performance Considerations

- Large workflow histories may impact performance
- Use the Clear Data button to manage memory usage
- Auto-refresh can be disabled to reduce resource usage
- Monitor the Metrics tab for system performance indicators
